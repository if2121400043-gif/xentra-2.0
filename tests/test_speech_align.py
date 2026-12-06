from __future__ import annotations

from pathlib import Path

import pytest

from xentra.schemas import (
    FPS,
    SCENE_GAP_MS,
    SCENE_TAIL_FRAMES,
    VoicePlan,
    VoiceScene,
    WordTimestamp,
)
from xentra.speech_align import (
    SpeechAlignError,
    align_speech_to_storyboard,
)
from xentra.tts_azure import SceneSpeech, SpeechResult


def _voice(count: int = 17) -> VoicePlan:
    scenes = [
        VoiceScene(
            index=index,
            speech_text=f"kata{index} " * 5,
            rate="+5%",
            pause_after_ms=300,
        )
        for index in range(1, count + 1)
    ]
    return VoicePlan(scenes=scenes, pronunciation={"Komodo": "ko-mo-do"})


def _speech(count: int = 17) -> SpeechResult:
    scenes = [
        SceneSpeech(
            index=index,
            wav_path=Path(f"scene_{index}.wav"),
            duration_ms=1000 + index * 10,
            words=[
                WordTimestamp(
                    word=f"kata{index}",
                    start_ms=100,
                    end_ms=400,
                    start_frame=round(100 * FPS / 1000),
                    end_frame=round(400 * FPS / 1000),
                )
            ],
            ssml="<speak/>",
        )
        for index in range(1, count + 1)
    ]
    duration_ms = sum(scene.duration_ms for scene in scenes) + SCENE_GAP_MS * (
        count - 1
    )
    return SpeechResult(
        scenes=scenes,
        wav_path=Path("voiceover.wav"),
        mp3_path=None,
        duration_ms=duration_ms,
    )


def test_align_speech_merges_extra_scenes() -> None:
    voice = _voice(17)
    speech = _speech(17)

    merged_voice, merged_speech = align_speech_to_storyboard(voice, speech, 15)

    assert len(merged_voice.scenes) == 15
    assert [scene.index for scene in merged_voice.scenes] == list(range(1, 16))
    assert merged_voice.scenes[1].speech_text == (
        voice.scenes[1].speech_text + " " + voice.scenes[2].speech_text
    )
    assert merged_voice.scenes[1].rate == voice.scenes[1].rate
    assert merged_voice.scenes[1].pause_after_ms == voice.scenes[2].pause_after_ms
    assert merged_voice.pronunciation == voice.pronunciation

    assert len(merged_speech.scenes) == 15
    assert [scene.index for scene in merged_speech.scenes] == list(range(1, 16))
    assert merged_speech.scenes[1].duration_ms == (
        speech.scenes[1].duration_ms
        + SCENE_GAP_MS
        + speech.scenes[2].duration_ms
    )
    shifted = merged_speech.scenes[1].words[1]
    assert shifted.start_ms == (
        speech.scenes[2].words[0].start_ms
        + speech.scenes[1].duration_ms
        + SCENE_GAP_MS
    )
    assert shifted.start_frame == (
        speech.scenes[2].words[0].start_frame
        + round((speech.scenes[1].duration_ms + SCENE_GAP_MS) * FPS / 1000)
    )

    merged_total = sum(scene.duration_ms for scene in merged_speech.scenes)
    merged_total += SCENE_GAP_MS * (len(merged_speech.scenes) - 1)
    assert merged_total == speech.duration_ms
    for scene in merged_speech.scenes:
        assert all(
            word.end_frame <= round(scene.duration_ms * FPS / 1000)
            for word in scene.words
        )

    original_frames = sum(
        round(scene.duration_ms * FPS / 1000) + SCENE_TAIL_FRAMES
        for scene in speech.scenes
    )
    merged_frames = sum(
        round(scene.duration_ms * FPS / 1000) + SCENE_TAIL_FRAMES
        for scene in merged_speech.scenes
    )
    assert abs(original_frames - merged_frames) <= 2


def test_align_speech_is_a_noop_when_counts_match() -> None:
    voice = _voice(15)
    speech = _speech(15)

    merged_voice, merged_speech = align_speech_to_storyboard(voice, speech, 15)

    assert merged_voice is voice
    assert merged_speech is speech


def test_align_speech_rejects_more_storyboard_scenes_than_audio() -> None:
    with pytest.raises(SpeechAlignError):
        align_speech_to_storyboard(_voice(15), _speech(15), 17)


def test_align_speech_rejects_voice_speech_mismatch() -> None:
    with pytest.raises(SpeechAlignError):
        align_speech_to_storyboard(_voice(17), _speech(16), 15)
