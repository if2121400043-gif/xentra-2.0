"""Deterministic assembly of role outputs + TTS timing into one bundle."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .normalizer import normalize_bundle
from .schemas import (
    FPS,
    MAX_TOTAL_FRAMES,
    MAX_WORDS,
    MIN_TOTAL_FRAMES,
    MIN_WORDS,
    SCENE_TAIL_FRAMES,
    ContentBrief,
    DioramaGround,
    DioramaLighting,
    DioramaPropKind,
    ProductionBundle,
    ResearchDossier,
    SceneVisual,
    ScriptDraft,
    SocialMetadata,
    SoundDesignPlan,
    Storyboard,
    VisualDesignPlan,
    VoicePlan,
    word_count,
)
from .tts_azure import SpeechResult
from .utils.frames import ms_to_frames
from .utils.text import slugify


class BundleBuildError(RuntimeError):
    """Raised when role outputs cannot be merged into a valid timeline."""


@dataclass(frozen=True, slots=True)
class BundleInputs:
    topic: str
    brief: ContentBrief
    research: ResearchDossier
    script: ScriptDraft
    storyboard: Storyboard
    visual: VisualDesignPlan
    sound: SoundDesignPlan
    voice: VoicePlan
    speech: SpeechResult
    social: SocialMetadata
    cartoon_enabled: bool = False


def _validate_counts(inputs: BundleInputs) -> None:
    expected = len(inputs.storyboard.scenes)
    checks = {
        "visual": len(inputs.visual.scenes),
        "voice": len(inputs.voice.scenes),
        "speech": len(inputs.speech.scenes),
    }
    for name, actual in checks.items():
        if actual != expected:
            raise BundleBuildError(
                f"{name} has {actual} scenes, storyboard has {expected}"
            )

    if [scene.index for scene in inputs.storyboard.scenes] != list(
        range(1, expected + 1)
    ):
        raise BundleBuildError("storyboard scene indices are not contiguous")
    if [scene.index for scene in inputs.visual.scenes] != list(
        range(1, expected + 1)
    ):
        raise BundleBuildError("visual scene indices are not contiguous")
    if [scene.index for scene in inputs.voice.scenes] != list(
        range(1, expected + 1)
    ):
        raise BundleBuildError("voice scene indices are not contiguous")


def _fit_scene_durations(
    audio_frames: list[int],
    *,
    tail_frames: int = SCENE_TAIL_FRAMES,
    min_frames: int = 90,
) -> list[int]:
    if not audio_frames:
        raise BundleBuildError("no scene audio frames were provided")
    durations = [max(min_frames, frames + tail_frames) for frames in audio_frames]
    total = sum(durations)

    if total < MIN_TOTAL_FRAMES:
        durations[-1] += MIN_TOTAL_FRAMES - total
        return durations

    if total <= MAX_TOTAL_FRAMES:
        return durations

    surplus = total - MAX_TOTAL_FRAMES

    # The final scene's tail is silence after the last word. Trim it first so
    # no narration word moves relative to its visual scene.
    last_floor = max(min_frames, audio_frames[-1])
    take = min(durations[-1] - last_floor, surplus)
    durations[-1] -= take
    surplus -= take

    if surplus > 0:
        order = sorted(
            range(len(durations)),
            key=lambda index: durations[index] - max(min_frames, audio_frames[index]),
            reverse=True,
        )
        for index in order:
            available = durations[index] - max(min_frames, audio_frames[index])
            if available <= 0:
                continue
            take = min(available, surplus)
            durations[index] -= take
            surplus -= take
            if surplus <= 0:
                break

    if surplus > 0:
        raise BundleBuildError(
            "narration audio is longer than 120 seconds; cannot fit without "
            f"cutting speech ({surplus} frames over)"
        )
    return durations


def _mix_hex(start: str, end: str, amount: float) -> str:
    """Blend two validated hex colors without pulling in a color library."""
    span = max(0.0, min(1.0, amount))

    def channels(value: str) -> tuple[int, int, int]:
        raw = value.lstrip("#")
        return tuple(int(raw[index : index + 2], 16) for index in (0, 2, 4))

    left = channels(start)
    right = channels(end)
    return "#" + "".join(
        f"{round(a + (b - a) * span):02X}"
        for a, b in zip(left, right, strict=True)
    )


def _diorama_colors(
    palette: Any,
    lighting: DioramaLighting,
    ground: DioramaGround,
) -> tuple[str, str]:
    if lighting == DioramaLighting.DAY:
        sky = _mix_hex(palette.secondary, palette.background, 0.28)
    elif lighting == DioramaLighting.SUNSET:
        sky = _mix_hex(palette.accent, palette.gradient_start, 0.42)
    elif lighting == DioramaLighting.UNDERWATER:
        sky = _mix_hex(palette.background, palette.primary, 0.34)
    elif lighting == DioramaLighting.NIGHT:
        sky = _mix_hex(palette.background, "#020617", 0.42)
    else:
        sky = _mix_hex(palette.surface, palette.background, 0.45)

    if ground == DioramaGround.SAND:
        ground_color = "#D5CEC3"
    elif ground == DioramaGround.GRASS:
        ground_color = _mix_hex(palette.secondary, palette.success, 0.55)
    elif ground == DioramaGround.SEABED:
        ground_color = _mix_hex(palette.primary, palette.background, 0.5)
    elif ground == DioramaGround.WATER:
        ground_color = _mix_hex(palette.secondary, palette.primary, 0.45)
    elif ground == DioramaGround.CONCRETE:
        ground_color = _mix_hex(palette.surface, palette.background, 0.3)
    elif ground == DioramaGround.SNOW:
        ground_color = _mix_hex("#E8EEF2", palette.secondary, 0.12)
    elif ground == DioramaGround.DIRT:
        ground_color = _mix_hex("#6B543C", palette.surface, 0.35)
    elif ground == DioramaGround.ROCK:
        ground_color = _mix_hex("#5C6168", palette.surface, 0.3)
    elif ground == DioramaGround.WOOD:
        ground_color = _mix_hex("#6B4A2F", palette.surface, 0.25)
    else:
        ground_color = palette.background
    return sky, ground_color


def _resolve_props(
    visual: SceneVisual,
    topic_objects: dict[str, Any],
) -> list[dict[str, Any]]:
    props: list[dict[str, Any]] = []
    for prop in visual.diorama_props:
        data = prop.model_dump(mode="json")
        if prop.kind == DioramaPropKind.CUSTOM:
            source = topic_objects.get(prop.object_id)
            if source is None:
                raise BundleBuildError(
                    f"scene {visual.index} references unknown topic object "
                    f"{prop.object_id!r}"
                )
            data["primitives"] = [
                primitive.model_dump(mode="json")
                for primitive in source.primitives
            ]
        else:
            data["primitives"] = []
        props.append(data)
    return props


def _diorama_block(
    visual: SceneVisual,
    palette: Any,
    topic_objects: dict[str, Any],
) -> dict[str, Any]:
    sky, ground_color = _diorama_colors(
        palette, visual.diorama_lighting, visual.diorama_ground
    )
    return {
        "environment": visual.diorama_environment.value,
        "camera": visual.diorama_camera.value,
        "lighting": visual.diorama_lighting.value,
        "ground": visual.diorama_ground.value,
        "fog": max(0.0, min(1.0, visual.diorama_fog)),
        "sky_color": sky,
        "ground_color": ground_color,
        "accent_color": visual.accent_color,
        "props": _resolve_props(visual, topic_objects),
    }


def _scene_sfx(
    sound: SoundDesignPlan,
    scene_index: int,
    duration_frames: int,
) -> list[dict[str, Any]]:
    cues: list[dict[str, Any]] = []
    for cue in sound.sfx_cues:
        if cue.scene_index != scene_index:
            continue
        frame = min(
            max(0, round(cue.at_seconds * FPS)),
            max(0, duration_frames - 1),
        )
        cues.append(
            {
                "name": cue.sfx.value,
                "frame": frame,
                "volume": cue.volume,
            }
        )

    if not cues:
        cues.append({"name": "whoosh", "frame": 0, "volume": 0.4})
    cues.sort(key=lambda cue: cue["frame"])
    return cues[:6]


def build_bundle(inputs: BundleInputs) -> ProductionBundle:
    _validate_counts(inputs)
    cartoon_by_index = {scene.index: scene for scene in inputs.visual.cartoon_scenes}
    if inputs.cartoon_enabled:
        if inputs.visual.character_profile is None:
            raise BundleBuildError("cartoon mode requires Nadia character_profile")
        expected_indices = set(range(1, len(inputs.storyboard.scenes) + 1))
        if set(cartoon_by_index) != expected_indices:
            raise BundleBuildError(
                "cartoon mode requires one cartoon scene visual per storyboard scene"
            )

    visual_by_index = {scene.index: scene for scene in inputs.visual.scenes}
    voice_by_index = {scene.index: scene for scene in inputs.voice.scenes}
    speech_by_index = inputs.speech.by_index()
    palette = inputs.visual.palette
    topic_objects = {
        item.id: item for item in inputs.visual.topic_objects
    }

    audio_frames = [
        ms_to_frames(speech_by_index[scene.index].duration_ms)
        for scene in inputs.storyboard.scenes
    ]
    durations = _fit_scene_durations(audio_frames)

    scenes: list[dict[str, Any]] = []
    cursor = 0
    for story, duration in zip(inputs.storyboard.scenes, durations, strict=True):
        visual = visual_by_index[story.index]
        voice = voice_by_index[story.index]
        speech = speech_by_index[story.index]

        words = [
            word.model_dump(mode="json")
            for word in speech.words
        ]

        scenes.append(
            {
                "id": f"scene_{story.index:02d}",
                "index": story.index,
                "scene_template": story.scene_template.value,
                "start_frame": cursor,
                "duration_in_frames": duration,
                "narration": voice.speech_text,
                "headline": story.headline,
                "subheadline": story.subheadline,
                "icon": visual.icon.value,
                "accent_color": visual.accent_color,
                "background_variant": visual.background_variant.value,
                "transition_in": story.transition_in.value,
                "transition_out": story.transition_out.value,
                "bullets": story.bullets,
                "stat": {
                    "value": story.stat_value,
                    "label": story.stat_label,
                    "caption": story.stat_caption,
                    "bars": [
                        bar.model_dump(mode="json") for bar in story.stat_bars
                    ],
                },
                "comparison": {
                    "left": {
                        "label": story.compare_left_label,
                        "title": story.compare_left_title,
                        "points": story.compare_left_points,
                    },
                    "right": {
                        "label": story.compare_right_label,
                        "title": story.compare_right_title,
                        "points": story.compare_right_points,
                    },
                    "verdict": story.compare_verdict,
                },
                "process": {
                    "steps": [
                        step.model_dump(mode="json")
                        for step in story.process_steps
                    ]
                },
                "quote": {
                    "text": story.quote_text,
                    "attribution": story.quote_attribution,
                    "stamp": story.quote_stamp,
                },
                "cta": {
                    "question": story.cta_question,
                    "prompt": story.cta_prompt,
                    "keywords": story.cta_keywords,
                },
                "diorama": _diorama_block(visual, palette, topic_objects),
                **(
                    {
                        "cartoon_visual": cartoon_by_index[story.index].model_dump(
                            mode="json"
                        )
                    }
                    if inputs.cartoon_enabled
                    else {}
                ),
                "sfx": _scene_sfx(inputs.sound, story.index, duration),
                "words": words,
            }
        )
        cursor += duration

    total_frames = cursor
    total_words = sum(word_count(scene["narration"]) for scene in scenes)
    if not MIN_WORDS <= total_words <= MAX_WORDS:
        raise BundleBuildError(
            f"narration has {total_words} words; expected {MIN_WORDS}-{MAX_WORDS}"
        )

    voiceover_src = (
        "audio/voiceover.mp3" if inputs.speech.mp3_path else "audio/voiceover.wav"
    )

    raw: dict[str, Any] = {
        "meta": {
            "topic": inputs.topic or inputs.brief.topic,
            "title": inputs.script.title,
            "slug": slugify(inputs.script.title),
            "total_duration_in_frames": total_frames,
            "total_duration_seconds": round(total_frames / FPS, 3),
            "scene_count": len(scenes),
            "word_count": total_words,
        },
        "render": {
            "composition_id": "XentraShort",
            "fps": 60,
            "width": 1080,
            "height": 1920,
            "codec": "h264",
            "crf": 18,
        },
        "theme": {
            "background": palette.background,
            "surface": palette.surface,
            "primary": palette.primary,
            "secondary": palette.secondary,
            "accent": palette.accent,
            "text": palette.text,
            "muted": palette.muted,
            "success": palette.success,
            "gradient_start": palette.gradient_start,
            "gradient_end": palette.gradient_end,
        },
        "layout": {
            "safe_area_top": 170,
            "safe_area_bottom": 300,
            "side_padding": 64,
        },
        "subtitle": {
            "style": "clean",
            "active_color": "#F5B942",
            "inactive_color": "#FFFFFF",
            "stroke_color": "#0A0A0A",
            "panel_color": "#02061700",
            "font_size": 64,
            "max_words_per_line": 4,
            "bottom_offset": 430,
        },
        "scenes": scenes,
        "visual_mode": "cartoon_2d" if inputs.cartoon_enabled else "legacy_diorama",
        **(
            {
                "cartoon_character": inputs.visual.character_profile.model_dump(
                    mode="json"
                )
            }
            if inputs.cartoon_enabled and inputs.visual.character_profile
            else {}
        ),
        "audio": {
            "voiceover_src": voiceover_src,
            "voiceover_volume": 1.0,
            "bgm_src": f"bgm/{inputs.sound.bgm_track}",
            "bgm_volume": inputs.sound.bgm_volume,
            "bgm_ducked_volume": inputs.sound.ducked_volume,
            "duck_fade_frames": 18,
            "duration_ms": int(round(total_frames * 1000 / FPS)),
        },
        "social": inputs.social.model_dump(mode="json"),
    }

    return normalize_bundle(raw)
