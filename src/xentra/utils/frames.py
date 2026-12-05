"""Frame/time conversion and timeline fitting."""

from __future__ import annotations

from ..schemas import FPS


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def ms_to_frames(ms: float, fps: int = FPS) -> int:
    return int(round(ms * fps / 1000.0))


def frames_to_ms(frames: int, fps: int = FPS) -> int:
    return int(round(frames * 1000.0 / fps))


def seconds_to_frames(seconds: float, fps: int = FPS) -> int:
    return int(round(seconds * fps))


def frames_to_seconds(frames: int, fps: int = FPS) -> float:
    return frames / float(fps)


def distribute_evenly(total: int, count: int) -> list[int]:
    """Split ``total`` into ``count`` integers whose sum is exactly ``total``."""
    if count <= 0:
        return []
    base, remainder = divmod(total, count)
    return [base + (1 if index < remainder else 0) for index in range(count)]


def cumulative_starts(durations: list[int]) -> list[int]:
    starts: list[int] = []
    cursor = 0
    for duration in durations:
        starts.append(cursor)
        cursor += duration
    return starts


def fit_durations(
    durations: list[int],
    target_total: int,
    min_frames: int = 90,
) -> list[int]:
    """Adjust scene durations so they sum to ``target_total``.

    Extra frames are appended to the last scene (a natural outro hold).
    Surplus frames are removed from the longest scenes first.
    """
    if not durations:
        raise ValueError("durations cannot be empty")
    if target_total < min_frames * len(durations):
        raise ValueError("target_total is too small for the scene count")

    fitted = list(durations)
    total = sum(fitted)

    if total < target_total:
        fitted[-1] += target_total - total
        return fitted

    remaining = total - target_total
    order = sorted(range(len(fitted)), key=lambda index: fitted[index], reverse=True)
    for index in order:
        if remaining <= 0:
            break
        removable = fitted[index] - min_frames
        if removable <= 0:
            continue
        take = min(removable, remaining)
        fitted[index] -= take
        remaining -= take

    if remaining > 0:
        raise ValueError(
            f"cannot remove {remaining} frames without dropping below "
            f"{min_frames} frames per scene"
        )
    return fitted
