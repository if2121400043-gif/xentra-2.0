from __future__ import annotations

from pathlib import Path

from xentra.schemas import ScriptDraft, ScriptScene, VoicePlan, VoiceScene
from xentra.tts_azure import SpeechResult, synthesize_with_revision
from xentra.voice_fit import fit_voice_plan_duration

# Matches the first Komodo attempt: 300 words at 0% plus pauses and gaps.
_WORD_SECONDS = 128.87 / 300


def _plan(rate: str = "+0%", pause: int = 280) -> VoicePlan:
    scenes = [
        VoiceScene(
            index=index,
            speech_text=" ".join(["kata"] * 20),
            rate=rate,  # type: ignore[arg-type]
            pause_after_ms=pause,
        )
        for index in range(1, 16)
    ]
    return VoicePlan(scenes=scenes)


def _script() -> ScriptDraft:
    scenes = [
        ScriptScene(
            index=index,
            narration="Komodo punya fakta menarik yang jarang diketahui orang.",
        )
        for index in range(1, 16)
    ]
    scenes[-1] = ScriptScene(
        index=15,
        narration="Apa pendapatmu tentang komodo dan cara alam bekerja?",
    )
    return ScriptDraft(
        title="Fakta Komodo",
        hook="Komodo menyimpan fakta yang jarang diketahui.",
        scenes=scenes,
        closing_question="Apa pendapatmu tentang komodo?",
    )


class _FakeSynthesizer:
    """Deterministic stand-in that honours SSML rate and pause changes."""

    def __init__(self) -> None:
        self.calls: list[VoicePlan] = []

    def synthesize_plan(self, plan: VoicePlan, run_dir: Path) -> SpeechResult:
        self.calls.append(plan)
        total = 0.0
        for scene in plan.scenes:
            multiplier = 1 + int(scene.rate.rstrip("%")) / 100
            total += len(scene.speech_text.split()) * _WORD_SECONDS / multiplier
            total += scene.pause_after_ms / 1000
        total += 0.2 * (len(plan.scenes) - 1)
        return SpeechResult(
            scenes=[],
            wav_path=run_dir / "voiceover.wav",
            mp3_path=None,
            duration_ms=int(round(total * 1000)),
        )


def test_revision_loop_uses_rate_fit_before_rewriting(tmp_path: Path) -> None:
    plan = _plan()
    synthesizer = _FakeSynthesizer()
    revision_calls = 0

    def revise(duration: float, attempt: int) -> tuple[ScriptDraft, VoicePlan]:
        nonlocal revision_calls
        revision_calls += 1
        adjusted = fit_voice_plan_duration(
            plan, duration_seconds=duration, target_seconds=114.9
        )
        assert adjusted is not None
        return _script(), adjusted

    script, voice, speech = synthesize_with_revision(
        None,  # type: ignore[arg-type]
        _script(),
        plan,
        tmp_path,
        revision_fn=revise,
        max_revisions=3,
        target_min_seconds=110,
        target_max_seconds=120,
        hard_max_seconds=119.8,
        synthesizer=synthesizer,
    )

    assert 110.0 <= speech.duration_ms / 1000 <= 119.8
    assert revision_calls == 1
    assert len(synthesizer.calls) == 2
    assert all(scene.rate == "+20%" for scene in voice.scenes)


def test_fit_voice_plan_speeds_up_long_narration() -> None:
    plan = _plan()

    adjusted = fit_voice_plan_duration(
        plan, duration_seconds=135.87, target_seconds=114.9
    )

    assert adjusted is not None
    assert all(scene.rate == "+20%" for scene in adjusted.scenes)
    assert all(290 <= scene.pause_after_ms <= 320 for scene in adjusted.scenes)


def test_fit_voice_plan_slows_down_short_narration() -> None:
    plan = _plan()

    adjusted = fit_voice_plan_duration(
        plan, duration_seconds=103.84, target_seconds=114.9
    )

    assert adjusted is not None
    assert all(scene.rate == "-10%" for scene in adjusted.scenes)
    assert all(290 <= scene.pause_after_ms <= 320 for scene in adjusted.scenes)


def test_fit_voice_plan_keeps_near_target_unchanged() -> None:
    plan = _plan()

    assert (
        fit_voice_plan_duration(plan, duration_seconds=114.9, target_seconds=114.9)
        is None
    )


def test_fit_voice_plan_clamps_extreme_duration() -> None:
    plan = _plan()

    adjusted = fit_voice_plan_duration(
        plan, duration_seconds=200.0, target_seconds=114.9
    )

    assert adjusted is not None
    assert all(scene.rate == "+25%" for scene in adjusted.scenes)
    assert all(scene.pause_after_ms == 120 for scene in adjusted.scenes)


def test_fit_voice_plan_preserves_scene_text() -> None:
    plan = _plan()
    adjusted = fit_voice_plan_duration(
        plan, duration_seconds=135.87, target_seconds=114.9
    )

    assert adjusted is not None
    assert [scene.speech_text for scene in adjusted.scenes] == [
        scene.speech_text for scene in plan.scenes
    ]
    assert adjusted.pronunciation == plan.pronunciation


def test_fit_voice_plan_respects_calm_max_rate_cap() -> None:
    plan = _plan(rate="-5%", pause=340)

    adjusted = fit_voice_plan_duration(
        plan,
        duration_seconds=135.0,
        target_seconds=115.0,
        min_rate_multiplier=0.85,
        max_rate_multiplier=1.05,
    )

    assert adjusted is not None
    assert all(scene.rate == "+5%" for scene in adjusted.scenes)
