"""WAV/MP3 helpers for per-scene narration and the final voiceover."""

from __future__ import annotations

import shutil
import subprocess
import wave
from dataclasses import dataclass
from pathlib import Path


class AudioError(RuntimeError):
    """Raised when audio cannot be read, concatenated, or encoded."""


@dataclass(frozen=True, slots=True)
class WaveInfo:
    channels: int
    sample_width: int
    frame_rate: int
    frame_count: int
    duration_ms: int


def wav_info(path: Path | str) -> WaveInfo:
    try:
        with wave.open(str(path), "rb") as handle:
            frame_rate = handle.getframerate()
            frame_count = handle.getnframes()
            return WaveInfo(
                channels=handle.getnchannels(),
                sample_width=handle.getsampwidth(),
                frame_rate=frame_rate,
                frame_count=frame_count,
                duration_ms=int(round(frame_count * 1000 / frame_rate)),
            )
    except (OSError, wave.Error) as exc:
        raise AudioError(f"cannot read WAV file {path}: {exc}") from exc


def wav_duration_ms(path: Path | str) -> int:
    return wav_info(path).duration_ms


def mp3_duration_ms(path: Path | str) -> int:
    try:
        from mutagen.mp3 import MP3
    except ImportError as exc:
        raise AudioError("mutagen is required to read MP3 duration") from exc
    try:
        return int(round(MP3(str(path)).info.length * 1000))
    except Exception as exc:  # mutagen raises several unrelated errors
        raise AudioError(f"cannot read MP3 file {path}: {exc}") from exc


def audio_duration_ms(path: Path | str) -> int:
    suffix = Path(path).suffix.lower()
    if suffix == ".wav":
        return wav_duration_ms(path)
    if suffix == ".mp3":
        return mp3_duration_ms(path)
    raise AudioError(f"unsupported audio extension: {suffix}")


def write_silence_wav(
    path: Path | str,
    duration_ms: int,
    *,
    sample_rate: int = 24_000,
    channels: int = 1,
    sample_width: int = 2,
) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    frame_count = int(round(sample_rate * duration_ms / 1000))
    silence = b"\x00" * (frame_count * channels * sample_width)
    with wave.open(str(target), "wb") as handle:
        handle.setnchannels(channels)
        handle.setsampwidth(sample_width)
        handle.setframerate(sample_rate)
        handle.writeframes(silence)
    return target


def concat_wavs(
    paths: list[Path | str],
    output: Path | str,
    *,
    gap_ms: int = 0,
) -> Path:
    if not paths:
        raise AudioError("cannot concatenate an empty WAV list")

    target = Path(output)
    target.parent.mkdir(parents=True, exist_ok=True)

    first = wav_info(paths[0])
    for path in paths[1:]:
        info = wav_info(path)
        if (
            info.channels,
            info.sample_width,
            info.frame_rate,
        ) != (
            first.channels,
            first.sample_width,
            first.frame_rate,
        ):
            raise AudioError(
                "all WAV files must share channels, sample width, and frame rate"
            )

    gap_frames = int(round(first.frame_rate * gap_ms / 1000))
    silence = b"\x00" * (gap_frames * first.channels * first.sample_width)

    with wave.open(str(target), "wb") as out:
        out.setnchannels(first.channels)
        out.setsampwidth(first.sample_width)
        out.setframerate(first.frame_rate)
        for index, path in enumerate(paths):
            if index and silence:
                out.writeframes(silence)
            with wave.open(str(path), "rb") as source:
                out.writeframes(source.readframes(source.getnframes()))
    return target


def ensure_ffmpeg(ffmpeg_bin: str = "ffmpeg") -> None:
    if shutil.which(ffmpeg_bin) is None:
        raise AudioError(
            f"{ffmpeg_bin!r} was not found on PATH. Install ffmpeg or set FFMPEG_BIN."
        )


def convert_to_mp3(
    wav_path: Path | str,
    mp3_path: Path | str,
    *,
    ffmpeg_bin: str = "ffmpeg",
    bitrate: str = "192k",
) -> Path:
    ensure_ffmpeg(ffmpeg_bin)
    target = Path(mp3_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    command = [
        ffmpeg_bin,
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        str(wav_path),
        "-codec:a",
        "libmp3lame",
        "-b:a",
        bitrate,
        str(target),
    ]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise AudioError(
            "ffmpeg failed to encode MP3:\n"
            f"stdout: {result.stdout.strip()}\n"
            f"stderr: {result.stderr.strip()}"
        )
    return target
