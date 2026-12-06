"""Deterministic duration fitting by adjusting SSML rate and pauses.

Rewriting the script to chase a TTS duration is slow and tends to oscillate:
one revision overshoots, the next undershoots. The voice plan is a much better
control surface because rate and pauses change duration without touching facts.
"""

from __future__ import annotations

from typing import cast

from .schemas import SCENE_GAP_MS, SpeechRate, VoicePlan, VoiceScene

_RATE_MIN = -25
_RATE_MAX = 25
_MIN_PAUSE_MS = 120
_MAX_PAUSE_MS = 800


def _parse_rate(rate: str) -> float:
    return 1.0 + int(rate.rstrip("%")) / 100.0


def _format_rate(multiplier: float) -> SpeechRate:
    pct = round((multiplier - 1.0) * 100 / 5) * 5
    pct = max(_RATE_MIN, min(_RATE_MAX, pct))
    sign = "+" if pct >= 0 else ""
    return cast(SpeechRate, f"{sign}{pct}%")


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def fit_voice_plan_duration(
    plan: VoicePlan,
    duration_seconds: float,
    *,
    target_seconds: float,
    min_rate_multiplier: float = 0.75,
    max_rate_multiplier: float = 1.25,
) -> VoicePlan | None:
    """Return a plan whose rate/pauses should land near ``target_seconds``.

    ``None`` means the plan is already close enough or cannot be adjusted
    further, so the caller should fall back to a script revision.
    """
    scenes = list(plan.scenes)
    if not scenes:
        return None

    gap_seconds = SCENE_GAP_MS * (len(scenes) - 1) / 1000.0
    pause_seconds = sum(scene.pause_after_ms for scene in scenes) / 1000.0
    speech_seconds = duration_seconds - gap_seconds - pause_seconds
    target_speech = target_seconds - gap_seconds - pause_seconds
    if speech_seconds <= 0 or target_speech <= 0:
        return None

    rate_ratio = speech_seconds / target_speech
    if 0.97 <= rate_ratio <= 1.03:
        return None

    weights = [max(1, len(scene.speech_text.split())) for scene in scenes]
    total_weight = sum(weights)
    old_weighted = (
        sum(
            _parse_rate(scene.rate) * weight
            for scene, weight in zip(scenes, weights, strict=True)
        )
        / total_weight
    )

    new_rates: list[SpeechRate] = []
    new_multipliers: list[float] = []
    for scene in scenes:
        multiplier = _clamp(
            _parse_rate(scene.rate) * rate_ratio,
            min_rate_multiplier,
            max_rate_multiplier,
        )
        rate = _format_rate(multiplier)
        new_rates.append(rate)
        new_multipliers.append(_parse_rate(rate))

    new_weighted = (
        sum(
            multiplier * weight
            for multiplier, weight in zip(new_multipliers, weights, strict=True)
        )
        / total_weight
    )
    actual_ratio = new_weighted / old_weighted if old_weighted else 1.0
    new_speech_seconds = speech_seconds / actual_ratio
    desired_pause_seconds = target_seconds - gap_seconds - new_speech_seconds
    pause_factor = (
        desired_pause_seconds / pause_seconds if pause_seconds > 0 else 1.0
    )

    new_scenes: list[VoiceScene] = []
    for scene, rate in zip(scenes, new_rates, strict=True):
        pause = int(round(scene.pause_after_ms * pause_factor))
        pause = max(_MIN_PAUSE_MS, min(_MAX_PAUSE_MS, pause))
        new_scenes.append(
            scene.model_copy(update={"rate": rate, "pause_after_ms": pause})
        )

    adjusted = plan.model_copy(update={"scenes": new_scenes})
    if adjusted == plan:
        return None
    return adjusted
