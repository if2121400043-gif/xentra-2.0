from __future__ import annotations

import pytest

from xentra.bundle_builder import (
    BundleBuildError,
    _fit_scene_durations,
    _resolve_props,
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
            "primitives": [
                {
                    "shape": "capsule",
                    "position": [0, 0.6, 0],
                    "scale": [0.9, 0.6, 2.2],
                    "color": "#6B5A45",
                },
                {
                    "shape": "cone",
                    "position": [0, 0.9, 1.3],
                    "scale": [0.5, 0.5, 0.7],
                    "color": "brown",
                },
            ],
        }
    )


def test_resolve_props_embeds_topic_object_primitives() -> None:
    visual = SceneVisual(
        index=2,
        diorama_props=[
            {
                "kind": "custom",
                "object_id": "komodo",
                "x": 0.4,
                "emphasis": True,
            },
            {"kind": "rock", "x": -2.0},
        ],
    )

    props = _resolve_props(visual, {"komodo": _komodo()})

    assert props[0]["kind"] == "custom"
    assert props[0]["object_id"] == "komodo"
    assert len(props[0]["primitives"]) == 2
    assert props[0]["primitives"][0]["shape"] == "capsule"
    assert props[1]["primitives"] == []


def test_resolve_props_rejects_missing_topic_object() -> None:
    visual = SceneVisual(
        index=2,
        diorama_props=[
            {"kind": "custom", "object_id": "missing_object"},
        ],
    )

    with pytest.raises(BundleBuildError, match="unknown topic object"):
        _resolve_props(visual, {"komodo": _komodo()})
