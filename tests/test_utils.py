from __future__ import annotations

from pathlib import Path

from xentra.utils.audio import concat_wavs, wav_duration_ms, write_silence_wav
from xentra.utils.frames import (
    distribute_evenly,
    fit_durations,
    frames_to_ms,
    ms_to_frames,
)


def test_frame_conversions_round_trip() -> None:
    assert ms_to_frames(1000) == 30
    assert frames_to_ms(30) == 1000
    assert ms_to_frames(33) == 1


def test_distribute_evenly_preserves_total() -> None:
    parts = distribute_evenly(100, 7)
    assert sum(parts) == 100
    assert max(parts) - min(parts) <= 1


def test_fit_durations_keeps_target() -> None:
    fitted = fit_durations([206] * 15 + [210], 3300)
    assert sum(fitted) == 3300
    assert fitted == [206] * 15 + [210]


def test_concat_wavs_adds_gap(tmp_path: Path) -> None:
    first = write_silence_wav(tmp_path / "first.wav", 1000)
    second = write_silence_wav(tmp_path / "second.wav", 1000)
    output = concat_wavs([first, second], tmp_path / "joined.wav", gap_ms=80)
    assert wav_duration_ms(output) == 2080
