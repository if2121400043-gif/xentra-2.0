"""Merge already-synthesized speech to the storyboard's scene count.

Dimas sometimes condenses a 17-scene script into 15 storyboard scenes. The audio
is already valid and paid for; merging adjacent speech metadata keeps the same
audio and total duration while restoring the bundle's one-to-one scene contract.
No re-synthesis is needed.
"""

from __future__ import annotations

import logging

from pydantic import ValidationError

from .schemas import SCENE_GAP_MS, VoicePlan, VoiceScene, WordTimestamp
from .tts_azure import SceneSpeech, SpeechResult
from .utils.frames import ms_to_frames

logger = logging.getLogger(__name__)


class SpeechAlignError(RuntimeError):
    """Raised when the storyboard cannot be matched to the synthesized speech."""


def _group_indices(source_count: int, target_count: int) -> list[list[int]]:
    if target_count > source_count:
        raise SpeechAlignError(
            f"storyboard has {target_count} scenes but narration has only "
            f"{source_count}; cannot split already-synthesized audio"
        )

    extras = source_count - target_count
    groups: list[list[int]] = [[0]]
    index = 1
    while index < source_count:
        remaining = source_count - index
        groups_left = target_count - len(groups)
        if extras > 0 and remaining > groups_left:
            groups.append([index, index + 1])
            index += 2
            extras -= 1
        else:
            groups.append([index])
            index += 1

    if len(groups) != target_count:
        raise SpeechAlignError(
            f"could not group {source_count} scenes into {target_count}"
        )
    return groups


def _merge_voice(voice: VoicePlan, groups: list[list[int]]) -> VoicePlan:
    scenes: list[VoiceScene] = []
    for new_index, group in enumerate(groups, start=1):
        members = [voice.scenes[index] for index in group]
        emphasis: list[str] = []
        for member in members:
            for word in member.emphasis_words:
                if word not in emphasis:
                    emphasis.append(word)
        try:
            merged = VoiceScene(
                index=new_index,
                speech_text=" ".join(member.speech_text for member in members),
                emphasis_words=emphasis[:6],
                pause_after_ms=members[-1].pause_after_ms,
                rate=members[0].rate,
                pitch=members[0].pitch,
            )
        except ValidationError as exc:
            raise SpeechAlignError(
                f"merged voice scene {new_index} is invalid: {exc}"
            ) from exc
        scenes.append(merged)
    return VoicePlan(
        voice=voice.voice,
        scenes=scenes,
        pronunciation=voice.pronunciation,
    )


def _merge_speech(speech: SpeechResult, groups: list[list[int]]) -> SpeechResult:
    scenes: list[SceneSpeech] = []
    for new_index, group in enumerate(groups, start=1):
        members = [speech.scenes[index] for index in group]
        offset_ms = 0
        words: list[WordTimestamp] = []
        for member in members:
            offset_frames = ms_to_frames(offset_ms)
            words.extend(
                WordTimestamp(
                    word=word.word,
                    start_ms=word.start_ms + offset_ms,
                    end_ms=word.end_ms + offset_ms,
                    start_frame=word.start_frame + offset_frames,
                    end_frame=word.end_frame + offset_frames,
                )
                for word in member.words
            )
            offset_ms += member.duration_ms + SCENE_GAP_MS

        duration_ms = (
            sum(member.duration_ms for member in members)
            + SCENE_GAP_MS * (len(members) - 1)
        )
        # Rounding offsets and durations independently can leave the last word
        # one frame past the scene end. Extend by the minimum needed.
        while words and ms_to_frames(duration_ms) < words[-1].end_frame:
            duration_ms += 1

        scenes.append(
            SceneSpeech(
                index=new_index,
                wav_path=members[0].wav_path,
                duration_ms=duration_ms,
                words=words,
                ssml=members[0].ssml,
            )
        )

    return SpeechResult(
        scenes=scenes,
        wav_path=speech.wav_path,
        mp3_path=speech.mp3_path,
        duration_ms=speech.duration_ms,
    )


def align_speech_to_storyboard(
    voice: VoicePlan,
    speech: SpeechResult,
    target_count: int,
) -> tuple[VoicePlan, SpeechResult]:
    """Return voice/speech with exactly ``target_count`` scenes."""
    if len(voice.scenes) != len(speech.scenes):
        raise SpeechAlignError(
            f"voice has {len(voice.scenes)} scenes but speech has "
            f"{len(speech.scenes)}"
        )
    if len(voice.scenes) == target_count:
        return voice, speech

    groups = _group_indices(len(voice.scenes), target_count)
    logger.warning(
        "Storyboard has %s scenes; merging %s synthesized scenes into %s",
        target_count,
        len(voice.scenes),
        target_count,
    )
    return _merge_voice(voice, groups), _merge_speech(speech, groups)
