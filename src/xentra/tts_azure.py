"""Azure AI Speech integration: Indonesian SSML, word boundaries, revisions."""

from __future__ import annotations

import html
import logging
import re
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from .config import Settings
from .schemas import (
    FPS,
    SCENE_GAP_MS,
    VOICE_NAME,
    ScriptDraft,
    VoicePlan,
    VoiceScene,
    WordTimestamp,
)
from .utils import (
    AudioError,
    concat_wavs,
    convert_to_mp3,
    normalize_tts_text,
    wav_duration_ms,
)
from .utils.frames import ms_to_frames

logger = logging.getLogger(__name__)

# Azure's SDK exposes enum members, not the CLI-style format strings.
_OUTPUT_FORMAT_MAP = {
    "riff-24khz-16bit-mono-pcm": "Riff24Khz16BitMonoPcm",
    "riff-16khz-16bit-mono-pcm": "Riff16Khz16BitMonoPcm",
    "audio-24khz-96kbitrate-mono-mp3": "Audio24Khz96KBitRateMonoMp3",
    "audio-24khz-48kbitrate-mono-mp3": "Audio24Khz48KBitRateMonoMp3",
    "audio-16khz-32kbitrate-mono-mp3": "Audio16Khz32KBitRateMonoMp3",
}


class TTSError(RuntimeError):
    """Raised when Azure Speech fails."""


class TTSDurationError(TTSError):
    """Raised when narration cannot be brought into the 110-120s window."""


@dataclass(frozen=True, slots=True)
class SceneSpeech:
    index: int
    wav_path: Path
    duration_ms: int
    words: list[WordTimestamp]
    ssml: str


@dataclass(frozen=True, slots=True)
class SpeechResult:
    scenes: list[SceneSpeech]
    wav_path: Path
    mp3_path: Path | None
    duration_ms: int

    def by_index(self) -> dict[int, SceneSpeech]:
        return {scene.index: scene for scene in self.scenes}


RevisionFn = Callable[[float, int], tuple[ScriptDraft, VoicePlan]]


@dataclass(frozen=True, slots=True)
class _Boundary:
    word: str
    offset_ms: int


def _apply_emphasis(escaped_text: str, emphasis_words: list[str]) -> str:
    targets = {word.strip().lower() for word in emphasis_words if word.strip()}
    if not targets:
        return escaped_text

    parts = re.split(r"(\s+)", escaped_text)
    output: list[str] = []
    for part in parts:
        core = re.sub(r"^[^\wÀ-ÿ]+|[^\wÀ-ÿ]+$", "", part).lower()
        if core and core in targets:
            output.append(f'<emphasis level="moderate">{part}</emphasis>')
        else:
            output.append(part)
    return "".join(output)


def build_ssml(
    text: str,
    *,
    voice: str = VOICE_NAME,
    rate: str = "+0%",
    pitch: str = "+0Hz",
    emphasis_words: list[str] | None = None,
    pause_after_ms: int = 280,
) -> str:
    """Build safe, native Indonesian SSML.

    The model never writes SSML. It only writes plain text, which is escaped
    here before emphasis is applied.
    """
    clean = normalize_tts_text(text)
    escaped = html.escape(clean, quote=False)
    body = _apply_emphasis(escaped, emphasis_words or [])
    return (
        '<speak version="1.0" '
        'xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="id-ID">'
        f'<voice name="{html.escape(voice, quote=True)}">'
        f'<prosody rate="{rate}" pitch="{pitch}">{body}</prosody>'
        f'<break time="{max(0, pause_after_ms)}ms"/>'
        "</voice></speak>"
    )


_TRAILING_PUNCT_RE = re.compile(r"^[.,!?;:…\)\]}”’\"']+$")


def _boundaries_to_words(
    boundaries: list[_Boundary],
    audio_duration_ms: int,
    pause_after_ms: int,
) -> list[WordTimestamp]:
    """Convert Azure word-boundary events into 60 FPS scene-relative words.

    Standalone trailing punctuation tokens (e.g. ``","`` or ``"."`` emitted by
    Azure Speech) are merged directly onto the preceding word so karaoke pills
    never render ``"rel ."`` or ``"dingin , ini"``.
    """
    if not boundaries:
        return []

    speech_end_ms = max(0, audio_duration_ms - pause_after_ms)
    ordered = sorted(boundaries, key=lambda item: item.offset_ms)
    words: list[WordTimestamp] = []

    for index, boundary in enumerate(ordered):
        start_ms = max(0, boundary.offset_ms)
        if index + 1 < len(ordered):
            next_start = max(start_ms + 1, ordered[index + 1].offset_ms)
        else:
            next_start = max(start_ms + 1, speech_end_ms)

        estimated = start_ms + max(80, len(boundary.word) * 55)
        end_ms = min(next_start, estimated)
        if end_ms <= start_ms:
            end_ms = min(max(start_ms + 80, start_ms + 1), max(start_ms + 1, speech_end_ms))

        start_frame = ms_to_frames(start_ms, FPS)
        end_frame = max(start_frame + 1, ms_to_frames(end_ms, FPS))

        if words and _TRAILING_PUNCT_RE.match(boundary.word):
            prev = words[-1]
            merged_end_ms = max(prev.end_ms, end_ms)
            merged_end_frame = max(prev.end_frame, end_frame)
            words[-1] = WordTimestamp(
                word=f"{prev.word}{boundary.word}"[:80],
                start_ms=prev.start_ms,
                end_ms=merged_end_ms,
                start_frame=prev.start_frame,
                end_frame=merged_end_frame,
            )
            continue

        words.append(
            WordTimestamp(
                word=boundary.word,
                start_ms=start_ms,
                end_ms=end_ms,
                start_frame=start_frame,
                end_frame=end_frame,
            )
        )
    return words


class AzureSpeechSynthesizer:
    def __init__(self, settings: Settings, *, sleep: Callable[[float], None] = time.sleep):
        self.settings = settings
        self._sleep = sleep

    def _sdk(self):
        try:
            import azure.cognitiveservices.speech as speechsdk
        except ImportError as exc:
            raise TTSError(
                "azure-cognitiveservices-speech is required for TTS"
            ) from exc
        return speechsdk

    def synthesize_scene(self, scene: VoiceScene, output_wav: Path) -> SceneSpeech:
        speechsdk = self._sdk()
        if not self.settings.azure_speech_key:
            raise TTSError("AZURE_SPEECH_KEY is required")

        output_wav.parent.mkdir(parents=True, exist_ok=True)
        speech_config = speechsdk.SpeechConfig(
            subscription=self.settings.azure_speech_key,
            region=self.settings.azure_speech_region,
        )
        speech_config.speech_synthesis_voice_name = self.settings.azure_speech_voice
        format_name = _OUTPUT_FORMAT_MAP.get(
            self.settings.azure_speech_output_format.strip().lower(),
            "Riff24Khz16BitMonoPcm",
        )
        speech_config.set_speech_synthesis_output_format(
            getattr(speechsdk.SpeechSynthesisOutputFormat, format_name)
        )
        audio_config = speechsdk.audio.AudioOutputConfig(filename=str(output_wav))
        synthesizer = speechsdk.SpeechSynthesizer(
            speech_config=speech_config,
            audio_config=audio_config,
        )

        boundaries: list[_Boundary] = []

        def on_word_boundary(event: object) -> None:
            word = str(getattr(event, "text", "") or "").strip()
            offset = int(getattr(event, "audio_offset", 0) or 0)
            if word:
                boundaries.append(_Boundary(word=word, offset_ms=offset // 10_000))

        synthesizer.synthesis_word_boundary.connect(on_word_boundary)
        ssml = build_ssml(
            scene.speech_text,
            voice=self.settings.azure_speech_voice,
            rate=scene.rate,
            pitch=scene.pitch,
            emphasis_words=scene.emphasis_words,
            pause_after_ms=scene.pause_after_ms,
        )

        try:
            result = synthesizer.speak_ssml_async(ssml).get()
        except Exception as exc:
            raise TTSError(f"Azure Speech request failed for scene {scene.index}: {exc}") from exc

        if result.reason != speechsdk.ResultReason.SynthesizingAudioCompleted:
            details = getattr(result, "cancellation_details", None)
            reason = getattr(details, "reason", "unknown")
            error = getattr(details, "error_details", "")
            raise TTSError(
                f"Azure Speech failed for scene {scene.index}: {reason} {error}"
            )

        duration_ms = wav_duration_ms(output_wav)
        words = _boundaries_to_words(boundaries, duration_ms, scene.pause_after_ms)
        return SceneSpeech(
            index=scene.index,
            wav_path=output_wav,
            duration_ms=duration_ms,
            words=words,
            ssml=ssml,
        )

    def synthesize_scene_with_retry(
        self,
        scene: VoiceScene,
        output_wav: Path,
        *,
        attempts: int = 2,
    ) -> SceneSpeech:
        last_error: Exception | None = None
        for attempt in range(1, attempts + 1):
            try:
                return self.synthesize_scene(scene, output_wav)
            except TTSError as exc:
                last_error = exc
                if attempt >= attempts:
                    break
                wait = float(2**attempt)
                logger.warning(
                    "Azure Speech scene %s failed on attempt %s/%s: %s; retrying in %.0fs",
                    scene.index,
                    attempt,
                    attempts,
                    exc,
                    wait,
                )
                self._sleep(wait)
        raise TTSError(f"Azure Speech failed after {attempts} attempts: {last_error}")

    def synthesize_plan(self, plan: VoicePlan, run_dir: Path) -> SpeechResult:
        audio_dir = run_dir / "audio"
        audio_dir.mkdir(parents=True, exist_ok=True)

        scene_results: list[SceneSpeech] = []
        for scene in plan.scenes:
            output = audio_dir / f"scene_{scene.index:02d}.wav"
            scene_results.append(self.synthesize_scene_with_retry(scene, output))

        voiceover_wav = audio_dir / "voiceover.wav"
        concat_wavs(
            [scene.wav_path for scene in scene_results],
            voiceover_wav,
            gap_ms=SCENE_GAP_MS,
        )
        duration_ms = wav_duration_ms(voiceover_wav)

        mp3_path: Path | None = None
        try:
            mp3_path = convert_to_mp3(
                voiceover_wav,
                audio_dir / "voiceover.mp3",
                ffmpeg_bin=self.settings.ffmpeg_bin,
            )
        except AudioError as exc:
            logger.warning("MP3 conversion skipped: %s", exc)

        return SpeechResult(
            scenes=scene_results,
            wav_path=voiceover_wav,
            mp3_path=mp3_path,
            duration_ms=duration_ms,
        )


def estimate_plan_duration_ms(plan: VoicePlan, words_per_second: float = 2.6) -> int:
    """Deterministic estimate used by tests and dry runs."""
    total_ms = 0.0
    for scene in plan.scenes:
        words = len(scene.speech_text.split())
        total_ms += (words / words_per_second) * 1000.0
        total_ms += scene.pause_after_ms
    return int(round(total_ms))


def synthesize_with_revision(
    settings: Settings,
    script: ScriptDraft,
    voice_plan: VoicePlan,
    run_dir: Path,
    *,
    revision_fn: RevisionFn | None = None,
    max_revisions: int = 3,
    target_min_seconds: int = 110,
    target_max_seconds: int = 120,
    hard_max_seconds: float | None = None,
    synthesizer: AzureSpeechSynthesizer | None = None,
) -> tuple[ScriptDraft, VoicePlan, SpeechResult]:
    """Synthesize, then revise narration up to ``max_revisions`` times.

    Returns the best attempt. A best attempt within 3 seconds of the target
    window is accepted so the bundle builder can absorb the difference with
    visual padding. ``hard_max_seconds`` is an absolute ceiling that the
    near-miss tolerance may not cross; the pipeline sets it to the longest
    voiceover that still leaves room for the final scene tail.
    """
    engine = synthesizer or AzureSpeechSynthesizer(settings)
    current_script = script
    current_voice = voice_plan
    best: tuple[float, ScriptDraft, VoicePlan, SpeechResult] | None = None
    center = (target_min_seconds + target_max_seconds) / 2.0
    upper_target = target_max_seconds
    if hard_max_seconds is not None:
        upper_target = min(upper_target, hard_max_seconds)

    for attempt in range(max_revisions + 1):
        speech = engine.synthesize_plan(current_voice, run_dir / f"attempt_{attempt + 1}")
        duration = speech.duration_ms / 1000.0
        logger.info(
            "TTS attempt %s: %.2fs (target %s-%ss)",
            attempt + 1,
            duration,
            target_min_seconds,
            upper_target,
        )

        if target_min_seconds <= duration <= upper_target:
            return current_script, current_voice, speech

        if best is None or abs(duration - center) < abs(best[0] - center):
            best = (duration, current_script, current_voice, speech)

        if attempt >= max_revisions or revision_fn is None:
            break

        current_script, current_voice = revision_fn(duration, attempt + 1)

    if best is None:
        raise TTSDurationError("no TTS attempt was produced")

    duration, best_script, best_voice, best_speech = best
    upper_near_miss = target_max_seconds + 3
    if hard_max_seconds is not None:
        upper_near_miss = min(upper_near_miss, hard_max_seconds)
    if target_min_seconds - 3 <= duration <= upper_near_miss:
        logger.warning(
            "Using best TTS attempt at %.2fs; normalizer will absorb the difference",
            duration,
        )
        return best_script, best_voice, best_speech

    raise TTSDurationError(
        f"narration stayed outside {target_min_seconds}-{upper_target:.1f}s "
        f"after {max_revisions} revisions; best was {duration:.2f}s"
    )
