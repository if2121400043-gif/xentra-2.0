"""Align Ayu's voice plan with the fact-checked script.

Ayu is a director, not a second scriptwriter. The script owns the narration and
the word count; the voice plan only supplies prosody. Models occasionally split
or merge scenes, which breaks the bundle's one-to-one scene contract after TTS
has already been paid for. Aligning here is deterministic and keeps the spoken
words identical to the karaoke/subtitle source.
"""

from __future__ import annotations

import logging

from .schemas import ScriptDraft, VoicePlan, VoiceScene

logger = logging.getLogger(__name__)


def align_voice_plan(script: ScriptDraft, voice: VoicePlan) -> VoicePlan:
    """Return one voice scene per script scene, preserving prosody by index."""
    directions = {scene.index: scene for scene in voice.scenes}
    scenes: list[VoiceScene] = []
    for script_scene in script.scenes:
        direction = directions.get(script_scene.index)
        if direction is None:
            scenes.append(
                VoiceScene(
                    index=script_scene.index,
                    speech_text=script_scene.narration,
                )
            )
            continue
        scenes.append(
            direction.model_copy(
                update={
                    "index": script_scene.index,
                    "speech_text": script_scene.narration,
                }
            )
        )

    if len(voice.scenes) != len(scenes):
        logger.warning(
            "Voice plan had %s scenes; aligned to the script's %s",
            len(voice.scenes),
            len(scenes),
        )
    return voice.model_copy(update={"scenes": scenes})
