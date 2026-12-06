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
    scene["canvas"]["tone"] = "not-a-tone"
    scene["canvas"]["motif"] = "not-a-motif"
    scene["canvas"]["presenter_pose"] = "not-a-pose"
    scene["canvas"]["layout_mode"] = "not-a-layout"
    scene["accent_color"] = "orange"
    scene["duration_in_frames"] = 10

    bundle = normalize_bundle(raw)
    repaired = bundle.scenes[1]
    assert repaired.icon.value == "Lightbulb"
    assert repaired.canvas.tone.value == "paper"
    assert repaired.canvas.motif.value == "dots"
    assert repaired.canvas.presenter_pose.value == "neutral"
    assert repaired.canvas.layout_mode.value == "progressive_diagram"
    assert repaired.accent_color.startswith("#")
    assert repaired.duration_in_frames >= 45


def test_normalizer_stretches_short_timeline(dummy_bundle_raw: dict) -> None:
    raw = copy.deepcopy(dummy_bundle_raw)
    for scene in raw["scenes"]:
        scene["duration_in_frames"] = 60

    bundle = normalize_bundle(raw)
    assert bundle.meta.total_duration_in_frames == 3300
    assert bundle.scenes[-1].duration_in_frames > 60
    assert bundle.scenes[-1].words[-1].end_frame <= bundle.scenes[-1].duration_in_frames


def test_normalizer_shrinks_long_timeline(dummy_bundle_raw: dict) -> None:
    raw = copy.deepcopy(dummy_bundle_raw)
    for scene in raw["scenes"]:
        scene["duration_in_frames"] = 400

    bundle = normalize_bundle(raw)
    assert bundle.meta.total_duration_in_frames == 3600
    assert all(scene.duration_in_frames >= 45 for scene in bundle.scenes)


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


def test_normalizer_preserves_topic_prop_layers(
    dummy_bundle_raw: dict,
) -> None:
    raw = copy.deepcopy(dummy_bundle_raw)
    scene = raw["scenes"][3]
    scene["canvas"]["props"] = [
        {
            "object_id": "komodo",
            "label": "Komodo",
            "prop_kind": "custom",
            "mood": "alert",
            "scale": 1.2,
            "rotation": -15,
            "emphasis": True,
            "layers": [
                {
                    "kind": "ellipse",
                    "cx": 120,
                    "cy": 120,
                    "rx": 60,
                    "ry": 30,
                    "fill": "#6B5A45",
                }
            ],
        },
        {
            "object_id": "broken",
            "layers": [],
        },
    ]

    bundle = normalize_bundle(raw)
    props = bundle.scenes[3].canvas.props
    assert len(props) == 2
    assert props[0].object_id == "komodo"
    assert props[0].mood.value == "alert"
    assert props[0].rotation == -15
    assert len(props[0].layers) == 1
    assert props[0].layers[0].kind == "ellipse"


def test_normalizer_injects_fallback_prop(
    dummy_bundle_raw: dict,
) -> None:
    raw = copy.deepcopy(dummy_bundle_raw)
    raw["scenes"][2].pop("canvas", None)

    bundle = normalize_bundle(raw)
    props = bundle.scenes[2].canvas.props
    assert len(props) == 1
    assert props[0].object_id == "topic_prop"
    assert props[0].prop_kind.value == "chart_trend"


def test_normalizer_merges_punctuation_tokens_in_words(
    dummy_bundle_raw: dict,
) -> None:
    raw = copy.deepcopy(dummy_bundle_raw)
    raw["scenes"][0]["words"] = [
        {"word": "rel", "start_ms": 0, "end_ms": 300, "start_frame": 0, "end_frame": 18},
        {"word": ".", "start_ms": 310, "end_ms": 360, "start_frame": 19, "end_frame": 22},
        {"word": "dingin", "start_ms": 400, "end_ms": 700, "start_frame": 24, "end_frame": 42},
        {"word": ",", "start_ms": 710, "end_ms": 750, "start_frame": 43, "end_frame": 45},
    ]

    bundle = normalize_bundle(raw)
    words = [w.word for w in bundle.scenes[0].words]
    assert words == ["rel.", "dingin,"]


def test_normalizer_comparison_has_no_hardcoded_mitos_fakta(
    dummy_bundle_raw: dict,
) -> None:
    raw = copy.deepcopy(dummy_bundle_raw)
    raw["scenes"][3]["comparison"] = {
        "left": {"label": "", "title": "", "points": []},
        "right": {"label": "", "title": "", "points": []},
        "verdict": "",
    }
    bundle = normalize_bundle(raw)
    comp = bundle.scenes[3].comparison
    assert comp.left.label != "MITOS"
    assert comp.right.label != "FAKTA"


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


def test_normalizer_infers_action_scene_from_narration_when_omitted(
    dummy_bundle_raw: dict,
) -> None:
    raw = copy.deepcopy(dummy_bundle_raw)
    scene = raw["scenes"][1]
    scene["headline"] = "Dua rekan bersalaman"
    scene["narration"] = "Saat dua rekan kerja bersalaman di pagi hari, suasana langsung cair."
    scene["canvas"].pop("action_scene", None)

    bundle = normalize_bundle(raw)
    assert bundle.scenes[1].canvas.action_scene.value == "handshake"
