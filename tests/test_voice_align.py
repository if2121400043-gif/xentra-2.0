from __future__ import annotations

from xentra.schemas import ScriptDraft, ScriptScene, VoicePlan, VoiceScene
from xentra.voice_align import align_voice_plan


def _script(count: int = 15) -> ScriptDraft:
    scenes = [
        ScriptScene(
            index=index,
            narration=f"Fakta nomor {index} menjelaskan topik ini dengan lengkap.",
        )
        for index in range(1, count + 1)
    ]
    scenes[-1] = ScriptScene(
        index=count,
        narration="Bagaimana pendapatmu tentang topik ini dan cara alam bekerja?",
    )
    return ScriptDraft(
        title="Topik Uji yang Cukup Panjang",
        hook="Komodo menyimpan fakta yang jarang diketahui banyak orang.",
        scenes=scenes,
        closing_question="Apa pendapatmu tentang topik ini?",
    )


def _voice(count: int) -> VoicePlan:
    scenes = [
        VoiceScene(
            index=index,
            speech_text="kata " * 20,
            rate="-5%",
            pause_after_ms=400,
        )
        for index in range(1, count + 1)
    ]
    return VoicePlan(
        scenes=scenes,
        pronunciation={"Komodo": "ko-mo-do"},
    )


def test_align_voice_plan_drops_extra_scenes() -> None:
    script = _script(15)
    voice = _voice(17)

    aligned = align_voice_plan(script, voice)

    assert len(aligned.scenes) == 15
    assert [scene.index for scene in aligned.scenes] == list(range(1, 16))
    assert all(
        scene.speech_text == script.scenes[index].narration
        for index, scene in enumerate(aligned.scenes)
    )
    assert aligned.scenes[0].rate == "-5%"
    assert aligned.scenes[0].pause_after_ms == 400
    assert aligned.pronunciation == {"Komodo": "ko-mo-do"}


def test_align_voice_plan_fills_missing_scenes() -> None:
    script = _script(16)
    voice = _voice(15)

    aligned = align_voice_plan(script, voice)

    assert len(aligned.scenes) == 16
    missing = aligned.scenes[-1]
    assert missing.index == 16
    assert missing.speech_text == script.scenes[-1].narration
    assert missing.rate == "-5%"
    assert missing.pause_after_ms == 340


def test_align_voice_plan_uses_script_narration_verbatim() -> None:
    script = _script(15)
    voice = _voice(15)

    aligned = align_voice_plan(script, voice)

    assert all(
        scene.speech_text == script.scenes[index].narration
        for index, scene in enumerate(aligned.scenes)
    )
