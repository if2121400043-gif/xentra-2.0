from __future__ import annotations

import copy

import pytest

from xentra.normalizer import (
    NormalizationError,
    normalization_issues,
    normalize_bundle,
)
from xentra.schemas import SceneTemplate


def test_normalizer_injects_missing_nested_blocks(
    dummy_bundle_raw: dict,
) -> None:
    raw = copy.deepcopy(dummy_bundle_raw)
    scene = raw["scenes"][0]
    for key in ("stat", "comparison", "process", "quote", "cta", "sfx", "words"):
        scene.pop(key, None)

    bundle = normalize_bundle(raw)
    first = bundle.scenes[0]
    assert first.stat.value == ""
    assert first.comparison.left.title == ""
    assert first.process.steps == []
    assert first.quote.text == ""
    assert first.cta.question == ""
    assert first.sfx == []
    assert first.words
    assert first.words[0].start_frame == 0


def test_normalizer_repairs_invalid_visual_values(dummy_bundle_raw: dict) -> None:
    raw = copy.deepcopy(dummy_bundle_raw)
    scene = raw["scenes"][1]
    scene["icon"] = "NotARealIcon"
    scene["background_variant"] = "not-a-background"
    scene["accent_color"] = "orange"
    scene["duration_in_frames"] = 10

    bundle = normalize_bundle(raw)
    repaired = bundle.scenes[1]
    assert repaired.icon.value == "Lightbulb"
    assert repaired.background_variant.value == "aurora"
    assert repaired.accent_color.startswith("#")
    assert repaired.duration_in_frames >= 90


def test_normalizer_stretches_short_timeline(dummy_bundle_raw: dict) -> None:
    raw = copy.deepcopy(dummy_bundle_raw)
    for scene in raw["scenes"]:
        scene["duration_in_frames"] = 100

    bundle = normalize_bundle(raw)
    assert bundle.meta.total_duration_in_frames == 6600
    assert bundle.scenes[-1].duration_in_frames > 100
    assert bundle.scenes[-1].words[-1].end_frame <= bundle.scenes[-1].duration_in_frames


def test_normalizer_shrinks_long_timeline(dummy_bundle_raw: dict) -> None:
    raw = copy.deepcopy(dummy_bundle_raw)
    for scene in raw["scenes"]:
        scene["duration_in_frames"] = 800

    bundle = normalize_bundle(raw)
    assert bundle.meta.total_duration_in_frames == 7200
    assert all(scene.duration_in_frames >= 90 for scene in bundle.scenes)


def test_normalizer_clamps_word_timestamps(dummy_bundle_raw: dict) -> None:
    raw = copy.deepcopy(dummy_bundle_raw)
    scene = raw["scenes"][0]
    scene["words"] = [
        {
            "word": "Tidur",
            "start_ms": 0,
            "end_ms": 500,
            "start_frame": 0,
            "end_frame": 5000,
        }
    ]

    bundle = normalize_bundle(raw)
    first = bundle.scenes[0]
    assert first.words[0].end_frame <= first.duration_in_frames


def test_normalizer_preserves_custom_topic_object(
    dummy_bundle_raw: dict,
) -> None:
    raw = copy.deepcopy(dummy_bundle_raw)
    scene = raw["scenes"][3]
    scene["diorama"]["props"] = [
        {
            "kind": "custom",
            "object_id": "komodo",
            "x": 0.0,
            "y": 0.0,
            "z": 0.4,
            "scale": 1.2,
            "rotation_y": -20,
            "emphasis": True,
            "primitives": [
                {
                    "shape": "capsule",
                    "position": [0, 0.6, 0],
                    "scale": [0.9, 0.6, 2.2],
                    "rotation": [0, 0, 0],
                    "color": "#6B5A45",
                    "emissive": 0,
                }
            ],
        },
        {
            "kind": "custom",
            "object_id": "broken",
            "primitives": [],
        },
    ]

    bundle = normalize_bundle(raw)
    props = bundle.scenes[3].diorama.props
    assert len(props) == 1
    assert props[0].kind.value == "custom"
    assert props[0].object_id == "komodo"
    assert props[0].rotation_y == -20
    assert len(props[0].primitives) == 1
    assert props[0].primitives[0].shape.value == "capsule"


def test_normalizer_rejects_wrong_scene_count(dummy_bundle_raw: dict) -> None:
    raw = copy.deepcopy(dummy_bundle_raw)
    raw["scenes"] = raw["scenes"][:5]
    with pytest.raises(NormalizationError, match="scenes"):
        normalize_bundle(raw)


def test_normalization_issues_are_empty_for_dummy(
    dummy_bundle,
) -> None:
    assert normalization_issues(dummy_bundle) == []


def test_normalizer_audio_defaults_point_to_existing_assets(
    dummy_bundle_raw: dict,
) -> None:
    raw = copy.deepcopy(dummy_bundle_raw)
    raw.pop("audio", None)

    bundle = normalize_bundle(raw)
    assert bundle.audio.voiceover_src == "audio/voiceover.wav"
    assert bundle.audio.bgm_src == "bgm/curious.wav"


def test_first_and_last_template_are_preserved(dummy_bundle) -> None:
    assert dummy_bundle.scenes[0].scene_template == SceneTemplate.HOOK_KINETIC
    assert dummy_bundle.scenes[-1].scene_template == SceneTemplate.DISCUSSION_CTA
