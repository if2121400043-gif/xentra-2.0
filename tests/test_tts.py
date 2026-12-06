from __future__ import annotations

from pathlib import Path

import pytest

from xentra.config import Settings
from xentra.schemas import (
    FPS,
    MAX_TOTAL_FRAMES,
    MAX_VOICEOVER_FRAMES,
    SCENE_GAP_MS,
    SCENE_TAIL_FRAMES,
    ScriptDraft,
    VoicePlan,
    VoiceScene,
)
from xentra.tts_azure import (
    AzureSpeechSynthesizer,
    SpeechResult,
    TTSDurationError,
    _boundaries_to_words,
    _Boundary,
    build_ssml,
    estimate_plan_duration_ms,
    synthesize_with_revision,
)
from xentra.utils.text import normalize_tts_text


def test_normalize_tts_text_removes_artificial_hyphens() -> None:
    assert (
        normalize_tts_text("k-a-t-a me-nga-lami anak-anak ke-2")
        == "kata mengalami anakanak ke 2."
    )


def test_build_ssml_uses_native_indonesian_voice() -> None:
    ssml = build_ssml(
        "Tidur cukup membuat otak bekerja lebih baik & stabil.",
        emphasis_words=["otak"],
        pause_after_ms=300,
    )
    assert 'xml:lang="id-ID"' in ssml
    assert '<voice name="id-ID-ArdiNeural">' in ssml
    assert "&amp;" in ssml
    assert '<emphasis level="moderate">otak</emphasis>' in ssml
    assert '<break time="300ms"/>' in ssml
    assert "me-nga" not in ssml


def test_boundaries_become_scene_relative_frames() -> None:
    words = _boundaries_to_words(
        [
            _Boundary(word="Tidur", offset_ms=0),
            _Boundary(word="cukup", offset_ms=400),
            _Boundary(word="penting", offset_ms=800),
        ],
        audio_duration_ms=1600,
        pause_after_ms=280,
    )
    assert len(words) == 3
    assert words[0].start_frame == 0
    assert words[1].start_frame == round(400 * FPS / 1000)
    assert words[2].start_frame == round(800 * FPS / 1000)
    assert all(word.end_frame > word.start_frame for word in words)
    assert words[-1].end_frame <= round(1600 * FPS / 1000)


def test_boundaries_merge_standalone_punctuation() -> None:
    words = _boundaries_to_words(
        [
            _Boundary(word="rel", offset_ms=0),
            _Boundary(word=".", offset_ms=350),
            _Boundary(word="dingin", offset_ms=500),
            _Boundary(word=",", offset_ms=820),
            _Boundary(word="ini", offset_ms=920),
        ],
        audio_duration_ms=1500,
        pause_after_ms=280,
    )
    assert [w.word for w in words] == ["rel.", "dingin,", "ini"]


def test_estimate_plan_duration_is_deterministic() -> None:
    plan = VoicePlan(
        scenes=[
            VoiceScene(
                index=index,
                speech_text=(
                    "Tidur yang cukup membantu otak menyimpan ingatan dan "
                    "menjaga suasana hati tetap stabil setiap hari."
                ),
                pause_after_ms=280,
            )
            for index in range(1, 16)
        ]
    )
    duration = estimate_plan_duration_ms(plan)
    assert duration > 60_000
    assert estimate_plan_duration_ms(plan) == duration


def test_scene_gap_matches_the_visual_tail() -> None:
    assert round(SCENE_TAIL_FRAMES * 1000 / FPS) == SCENE_GAP_MS


def test_voiceover_ceiling_leaves_the_final_tail_intact() -> None:
    assert MAX_VOICEOVER_FRAMES == MAX_TOTAL_FRAMES - SCENE_TAIL_FRAMES


class _FakeSynthesizer(AzureSpeechSynthesizer):
    def __init__(self, durations_ms: list[int]) -> None:
        self._durations = durations_ms
        self.calls = 0

    def synthesize_plan(self, plan: VoicePlan, run_dir: Path) -> SpeechResult:
        duration = self._durations[self.calls]
        self.calls += 1
        return SpeechResult(
            scenes=[],
            wav_path=run_dir / "voiceover.wav",
            mp3_path=None,
            duration_ms=duration,
        )


def _fake_settings(tmp_path: Path) -> Settings:
    return Settings.load(project_root=tmp_path)


def test_revision_loop_returns_a_take_inside_the_window(tmp_path: Path) -> None:
    settings = _fake_settings(tmp_path)
    engine = _FakeSynthesizer([100_000, 115_000])
    script = ScriptDraft.model_construct()
    voice = VoicePlan.model_construct()

    _, _, speech = synthesize_with_revision(
        settings,
        script,
        voice,
        tmp_path,
        revision_fn=lambda duration, attempt: (script, voice),
        synthesizer=engine,
    )

    assert engine.calls == 2
    assert speech.duration_ms == 115_000


def test_revision_loop_accepts_a_near_miss(tmp_path: Path) -> None:
    settings = _fake_settings(tmp_path)
    engine = _FakeSynthesizer([108_000, 100_000])
    script = ScriptDraft.model_construct()
    voice = VoicePlan.model_construct()

    _, _, speech = synthesize_with_revision(
        settings,
        script,
        voice,
        tmp_path,
        revision_fn=lambda duration, attempt: (script, voice),
        synthesizer=engine,
        max_revisions=1,
    )

    assert speech.duration_ms == 108_000


def test_revision_loop_revises_past_the_hard_max(tmp_path: Path) -> None:
    settings = _fake_settings(tmp_path)
    engine = _FakeSynthesizer([120_500, 119_500])
    script = ScriptDraft.model_construct()
    voice = VoicePlan.model_construct()

    _, _, speech = synthesize_with_revision(
        settings,
        script,
        voice,
        tmp_path,
        revision_fn=lambda duration, attempt: (script, voice),
        synthesizer=engine,
        max_revisions=1,
        hard_max_seconds=MAX_VOICEOVER_FRAMES / FPS,
    )

    assert engine.calls == 2
    assert speech.duration_ms == 119_500


def test_revision_loop_rejects_a_take_beyond_the_hard_max(tmp_path: Path) -> None:
    settings = _fake_settings(tmp_path)
    engine = _FakeSynthesizer([120_500])
    script = ScriptDraft.model_construct()
    voice = VoicePlan.model_construct()

    with pytest.raises(TTSDurationError):
        synthesize_with_revision(
            settings,
            script,
            voice,
            tmp_path,
            revision_fn=lambda duration, attempt: (script, voice),
            synthesizer=engine,
            max_revisions=0,
            hard_max_seconds=MAX_VOICEOVER_FRAMES / FPS,
        )


def test_revision_loop_rejects_a_take_far_outside_the_window(tmp_path: Path) -> None:
    settings = _fake_settings(tmp_path)
    engine = _FakeSynthesizer([90_000, 95_000])
    script = ScriptDraft.model_construct()
    voice = VoicePlan.model_construct()

    with pytest.raises(TTSDurationError):
        synthesize_with_revision(
            settings,
            script,
            voice,
            tmp_path,
            revision_fn=lambda duration, attempt: (script, voice),
            synthesizer=engine,
            max_revisions=1,
        )
