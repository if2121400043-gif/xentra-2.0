from __future__ import annotations

import pytest

from xentra.bundle_builder import BundleBuildError, _fit_scene_durations
from xentra.schemas import MAX_TOTAL_FRAMES, MIN_TOTAL_FRAMES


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
