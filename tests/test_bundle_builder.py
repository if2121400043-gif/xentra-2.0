from __future__ import annotations

import pytest

from xentra.bundle_builder import (
    BundleBuildError,
    _fit_scene_durations,
    _resolve_illustrations,
)
from xentra.schemas import (
    MAX_TOTAL_FRAMES,
    MIN_TOTAL_FRAMES,
    SceneVisual,
    TopicObject,
)


def test_fit_scene_durations_pads_to_minimum() -> None:
    durations = _fit_scene_durations([400] * 16)
    assert sum(durations) == MIN_TOTAL_FRAMES
    assert durations[-1] > 412


def test_fit_scene_durations_trims_to_maximum() -> None:
    durations = _fit_scene_durations([448] * 16)
    assert sum(durations) == MAX_TOTAL_FRAMES
    assert all(duration >= 448 for duration in durations)


def test_fit_scene_durations_trims_last_tail_first() -> None:
    audio = [438] * 15 + [444]
    durations = _fit_scene_durations(audio)
    assert sum(durations) == MAX_TOTAL_FRAMES
    assert durations == [450] * 16


def test_fit_scene_durations_rejects_audio_longer_than_limit() -> None:
    with pytest.raises(BundleBuildError, match="longer than 120"):
        _fit_scene_durations([700] * 16)


def test_fit_scene_durations_keeps_valid_total() -> None:
    audio = [412] * 15 + [420]
    durations = _fit_scene_durations(audio)
    assert sum(durations) == 6792
    assert durations == [424] * 15 + [432]


def test_fit_scene_durations_rejects_empty() -> None:
    with pytest.raises(BundleBuildError):
        _fit_scene_durations([])


def _komodo() -> TopicObject:
    return TopicObject.model_validate(
        {
            "id": "komodo",
            "label": "Komodo",
            "prop_kind": "custom",
            "layers": [
                {
                    "kind": "ellipse",
                    "cx": 120,
                    "cy": 130,
                    "rx": 65,
                    "ry": 32,
                    "fill": "#6B5A45",
                },
                {
                    "kind": "polygon",
                    "points": "175,115 215,125 180,145",
                    "fill": "brown",
                },
            ],
        }
    )


def test_resolve_illustrations_embeds_topic_object_layers() -> None:
    visual = SceneVisual(
        index=2,
        illustration_props=[
            {
                "object_id": "komodo",
                "mood": "alert",
                "scale": 1.1,
                "rotation": -5.0,
                "emphasis": True,
            },
        ],
    )

    props = _resolve_illustrations(visual, {"komodo": _komodo()})

    assert props[0]["object_id"] == "komodo"
    assert props[0]["label"] == "Komodo"
    assert props[0]["mood"] == "alert"
    assert props[0]["prop_kind"] == "custom"
    assert len(props[0]["layers"]) == 2
    assert props[0]["layers"][0]["kind"] == "ellipse"


def test_resolve_illustrations_rejects_missing_topic_object() -> None:
    visual = SceneVisual(
        index=2,
        illustration_props=[{"object_id": "missing_object"}],
    )

    with pytest.raises(BundleBuildError, match="unknown topic object"):
        _resolve_illustrations(visual, {"komodo": _komodo()})
