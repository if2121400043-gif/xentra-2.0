"""Inject complete defaults and repair the render contract before Remotion.

The normalizer is deliberately paranoid. Remotion is locked and must never
receive ``undefined`` for a nested property, even if an upstream role omitted a
field or a hand-edited JSON file is incomplete.
"""

from __future__ import annotations

import copy
import re
from collections.abc import Mapping
from datetime import UTC, datetime
from typing import Any

from .schemas import (
    AUDIO_FILE_RE,
    FPS,
    HEX_COLOR_ALPHA_RE,
    HEX_COLOR_RE,
    MAX_SCENES,
    MAX_TOTAL_FRAMES,
    MAX_WORDS,
    MIN_SCENES,
    MIN_TOTAL_FRAMES,
    MIN_WORDS,
    BackgroundVariant,
    ComparisonBlock,
    CtaBlock,
    DioramaCamera,
    DioramaEnvironment,
    DioramaGround,
    DioramaLighting,
    IconName,
    LayoutConfig,
    ProcessBlock,
    PrimitiveShapeDraft,
    ProductionBundle,
    QuoteBlock,
    RenderConfig,
    Scene,
    SceneTemplate,
    SfxName,
    StatBlock,
    SubtitleStyle,
    Theme,
    TransitionType,
    coerce_diorama_camera,
    coerce_diorama_environment,
    coerce_diorama_ground,
    coerce_diorama_lighting,
    coerce_diorama_prop_kind,
    template_content_issues,
    word_count,
)
from .utils.frames import distribute_evenly, fit_durations, frames_to_ms, ms_to_frames
from .utils.text import slugify, truncate_words


class NormalizationError(RuntimeError):
    """Raised when the bundle cannot be made safe for rendering."""


def _as_dict(value: Any) -> dict[str, Any]:
    if isinstance(value, Mapping):
        return dict(value)
    if hasattr(value, "model_dump"):
        return dict(value.model_dump(mode="json"))
    return {}


def _as_list(value: Any) -> list[Any]:
    return list(value) if isinstance(value, (list, tuple)) else []


def _as_str(value: Any, default: str = "") -> str:
    return value.strip() if isinstance(value, str) else default


def _as_int(value: Any, default: int) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _as_float(value: Any, default: float) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _safe_color(value: Any, default: str) -> str:
    text = _as_str(value)
    return text if re.fullmatch(HEX_COLOR_RE, text) else default


def _safe_color_alpha(value: Any, default: str) -> str:
    text = _as_str(value)
    return text if re.fullmatch(HEX_COLOR_ALPHA_RE, text) else default


def _safe_icon(value: Any) -> str:
    try:
        return IconName(_as_str(value)).value
    except ValueError:
        return IconName.LIGHTBULB.value


def _safe_background(value: Any) -> str:
    try:
        return BackgroundVariant(_as_str(value)).value
    except ValueError:
        return BackgroundVariant.AURORA.value


def _safe_transition(value: Any) -> str:
    try:
        return TransitionType(_as_str(value)).value
    except ValueError:
        return TransitionType.FADE.value


def _safe_path(value: Any, default: str) -> str:
    text = _as_str(value)
    return text if re.fullmatch(AUDIO_FILE_RE, text) else default


def _fallback_headline(narration: str, meta_title: str) -> str:
    candidate = truncate_words(narration, 7) or meta_title or "Fakta Menarik"
    return candidate[:80]


def _distribute_words(narration: str, duration_frames: int) -> list[dict[str, Any]]:
    tokens = re.findall(r"\S+", narration)
    if not tokens:
        return []
    lengths = distribute_evenly(max(1, duration_frames), len(tokens))
    cursor = 0
    output: list[dict[str, Any]] = []
    for token, length in zip(tokens, lengths, strict=True):
        start = cursor
        end = min(duration_frames - 1, start + max(1, length) - 1)
        if end < start:
            end = start
        start_ms = frames_to_ms(start)
        end_ms = max(start_ms + 1, frames_to_ms(end + 1))
        output.append(
            {
                "word": token,
                "start_ms": start_ms,
                "end_ms": end_ms,
                "start_frame": start,
                "end_frame": end,
            }
        )
        cursor += length
    return output


def _normalize_words(
    raw_words: Any,
    narration: str,
    duration_frames: int,
) -> list[dict[str, Any]]:
    if not isinstance(raw_words, list) or not raw_words:
        return _distribute_words(narration, duration_frames)

    words: list[dict[str, Any]] = []
    for item in raw_words:
        if not isinstance(item, Mapping):
            continue
        word = _as_str(item.get("word"))
        if not word:
            continue

        start_frame = _as_int(item.get("start_frame"), -1)
        end_frame = _as_int(item.get("end_frame"), -1)
        start_ms = _as_int(item.get("start_ms"), -1)
        end_ms = _as_int(item.get("end_ms"), -1)

        if start_frame < 0 and start_ms >= 0:
            start_frame = ms_to_frames(start_ms)
        if end_frame < 0 and end_ms >= 0:
            end_frame = ms_to_frames(end_ms)
        if start_ms < 0 and start_frame >= 0:
            start_ms = frames_to_ms(start_frame)
        if end_ms < 0 and end_frame >= 0:
            end_ms = frames_to_ms(end_frame + 1)

        start_frame = max(0, min(start_frame, max(0, duration_frames - 1)))
        end_frame = max(0, min(end_frame, max(0, duration_frames - 1)))
        if end_frame < start_frame:
            end_frame = start_frame
        start_ms = max(0, start_ms)
        end_ms = max(start_ms + 1, end_ms)

        words.append(
            {
                "word": word[:80],
                "start_ms": start_ms,
                "end_ms": end_ms,
                "start_frame": start_frame,
                "end_frame": end_frame,
            }
        )

    if not words:
        return _distribute_words(narration, duration_frames)

    words.sort(key=lambda word: (word["start_frame"], word["start_ms"]))
    previous_start = -1
    for word in words:
        if word["start_frame"] < previous_start:
            word["start_frame"] = previous_start
        if word["end_frame"] < word["start_frame"]:
            word["end_frame"] = word["start_frame"]
        previous_start = word["start_frame"]
    return words


def _normalize_sfx(raw_sfx: Any, duration_frames: int) -> list[dict[str, Any]]:
    cues: list[dict[str, Any]] = []
    for item in _as_list(raw_sfx)[:6]:
        if not isinstance(item, Mapping):
            continue
        try:
            name = SfxName(_as_str(item.get("name"))).value
        except ValueError:
            continue
        frame = max(0, min(_as_int(item.get("frame"), 0), max(0, duration_frames - 1)))
        volume = max(0.0, min(1.0, _as_float(item.get("volume"), 0.6)))
        cues.append({"name": name, "frame": frame, "volume": volume})
    cues.sort(key=lambda cue: cue["frame"])
    return cues


def _normalize_stat(
    raw: Any,
    template: SceneTemplate,
    headline: str,
    subheadline: str,
) -> dict[str, Any]:
    data = _as_dict(raw)
    value = _as_str(data.get("value"))[:40]
    label = _as_str(data.get("label"))[:120]
    caption = _as_str(data.get("caption"))[:200]

    bars: list[dict[str, Any]] = []
    for item in _as_list(data.get("bars"))[:5]:
        if not isinstance(item, Mapping):
            continue
        bars.append(
            {
                "label": _as_str(item.get("label"))[:60],
                "value": max(0.0, min(100.0, _as_float(item.get("value"), 0.0))),
                "display_value": _as_str(item.get("display_value"))[:20],
            }
        )

    if template == SceneTemplate.DATA_COUNTER:
        value = value or "73%"
        label = label or (subheadline or "Angka mengejutkan")[:120]
        if not bars:
            bars = [{"label": label[:60], "value": 73.0, "display_value": value}]
    elif not value and not label and not bars:
        return StatBlock().model_dump(mode="json")

    return {"value": value, "label": label, "caption": caption, "bars": bars}


def _normalize_comparison(
    raw: Any,
    template: SceneTemplate,
    headline: str,
    subheadline: str,
) -> dict[str, Any]:
    data = _as_dict(raw)
    left = _as_dict(data.get("left"))
    right = _as_dict(data.get("right"))

    def side(source: Mapping[str, Any]) -> dict[str, Any]:
        return {
            "label": _as_str(source.get("label"))[:40],
            "title": _as_str(source.get("title"))[:80],
            "points": [
                _as_str(point)[:120]
                for point in _as_list(source.get("points"))[:4]
                if _as_str(point)
            ],
        }

    normalized_left = side(left)
    normalized_right = side(right)
    verdict = _as_str(data.get("verdict"))[:160]

    if template == SceneTemplate.SPLIT_COMPARE:
        if not normalized_left["title"]:
            normalized_left["title"] = "Yang sering dipercaya"
        if not normalized_left["label"]:
            normalized_left["label"] = "MITOS"
        if len(normalized_left["points"]) < 2:
            normalized_left["points"] = ["Terlihat masuk akal", "Tidak didukung data"]
        if not normalized_right["title"]:
            normalized_right["title"] = "Yang sebenarnya"
        if not normalized_right["label"]:
            normalized_right["label"] = "FAKTA"
        if len(normalized_right["points"]) < 2:
            normalized_right["points"] = ["Didukung penelitian", "Bisa dijelaskan"]
        verdict = verdict or "Faktanya sering berbeda."
    elif not any(
        [
            normalized_left["title"],
            normalized_right["title"],
            normalized_left["points"],
            normalized_right["points"],
        ]
    ):
        return ComparisonBlock().model_dump(mode="json")

    return {
        "left": normalized_left,
        "right": normalized_right,
        "verdict": verdict,
    }


def _normalize_process(
    raw: Any,
    template: SceneTemplate,
    headline: str,
    subheadline: str,
) -> dict[str, Any]:
    data = _as_dict(raw)
    steps: list[dict[str, Any]] = []
    for item in _as_list(data.get("steps"))[:4]:
        if not isinstance(item, Mapping):
            continue
        steps.append(
            {
                "title": _as_str(item.get("title"))[:60],
                "description": _as_str(item.get("description"))[:180],
                "icon": _safe_icon(item.get("icon")),
            }
        )

    if template == SceneTemplate.PROCESS_FLOW and len(steps) < 2:
        steps = [
            {
                "title": "Langkah pertama",
                "description": headline[:180],
                "icon": IconName.LIGHTBULB.value,
            },
            {
                "title": "Langkah kedua",
                "description": (subheadline or "Hasilnya terasa.")[:180],
                "icon": IconName.CHECK_CIRCLE.value,
            },
        ]
    elif not steps:
        return ProcessBlock().model_dump(mode="json")

    return {"steps": steps}


def _normalize_quote(
    raw: Any,
    template: SceneTemplate,
    headline: str,
) -> dict[str, Any]:
    data = _as_dict(raw)
    text = _as_str(data.get("text"))[:300]
    attribution = _as_str(data.get("attribution"))[:120]
    stamp = _as_str(data.get("stamp"))[:24] or "FAKTA"

    if template == SceneTemplate.CALLOUT_QUOTE and not text:
        text = headline[:300]
        attribution = attribution or "Xentra"
    elif not text:
        return QuoteBlock().model_dump(mode="json")

    return {"text": text, "attribution": attribution, "stamp": stamp}


def _normalize_cta(raw: Any, template: SceneTemplate) -> dict[str, Any]:
    data = _as_dict(raw)
    question = _as_str(data.get("question"))[:200]
    prompt = _as_str(data.get("prompt"))[:160]
    keywords = [
        _as_str(keyword)[:30]
        for keyword in _as_list(data.get("keywords"))[:6]
        if _as_str(keyword)
    ]

    if template == SceneTemplate.DISCUSSION_CTA:
        question = question or "Menurutmu, apa yang paling mengejutkan?"
        prompt = prompt or "Tulis pendapatmu di komentar."
        if not keywords:
            keywords = ["fakta", "edukasi"]
    elif not question and not prompt and not keywords:
        return CtaBlock().model_dump(mode="json")

    return {"question": question, "prompt": prompt, "keywords": keywords}


_DIORAMA_DEFAULTS: dict[SceneTemplate, dict[str, Any]] = {
    SceneTemplate.HOOK_KINETIC: {
        "environment": "room",
        "camera": "push_in",
        "lighting": "studio",
        "ground": "concrete",
        "props": [
            {"kind": "number_card", "x": 0.0, "y": 0.0, "z": 0.3, "scale": 1.2, "emphasis": True},
            {"kind": "arrow", "x": 1.7, "y": 0.0, "z": 0.8, "scale": 1.0, "rotation_y": -35.0},
        ],
    },
    SceneTemplate.HERO_SPOTLIGHT: {
        "environment": "room",
        "camera": "orbit",
        "lighting": "studio",
        "ground": "concrete",
        "props": [
            {"kind": "number_card", "x": 0.0, "y": 0.0, "z": 0.3, "scale": 1.3, "emphasis": True},
            {"kind": "arrow", "x": 1.9, "y": 0.0, "z": 0.9, "scale": 1.0},
        ],
    },
    SceneTemplate.DATA_COUNTER: {
        "environment": "room",
        "camera": "push_in",
        "lighting": "studio",
        "ground": "concrete",
        "props": [
            {"kind": "number_card", "x": 0.0, "y": 0.0, "z": 0.3, "scale": 1.2, "emphasis": True},
            {"kind": "arrow", "x": 1.8, "y": 0.0, "z": 0.9, "scale": 0.9},
        ],
    },
    SceneTemplate.SPLIT_COMPARE: {
        "environment": "room",
        "camera": "static",
        "lighting": "studio",
        "ground": "concrete",
        "props": [
            {"kind": "sign", "x": -1.9, "y": 0.0, "z": 0.6, "scale": 1.1, "emphasis": True},
            {"kind": "number_card", "x": 1.9, "y": 0.0, "z": 0.4, "scale": 1.1},
            {"kind": "arrow", "x": 0.0, "y": 0.0, "z": 1.9, "scale": 0.8, "rotation_y": 90.0},
        ],
    },
    SceneTemplate.PROCESS_FLOW: {
        "environment": "abstract",
        "camera": "pan_right",
        "lighting": "studio",
        "ground": "none",
        "props": [
            {"kind": "number_card", "x": -1.7, "y": 0.0, "z": 0.2, "scale": 1.1, "emphasis": True},
            {"kind": "arrow", "x": 1.3, "y": 0.0, "z": 0.6, "scale": 1.1, "rotation_y": 90.0},
            {"kind": "sign", "x": 2.5, "y": 0.0, "z": -1.3, "scale": 0.8},
        ],
    },
    SceneTemplate.CALLOUT_QUOTE: {
        "environment": "abstract",
        "camera": "rise",
        "lighting": "studio",
        "ground": "none",
        "props": [
            {"kind": "number_card", "x": -1.5, "y": 0.0, "z": 0.2, "scale": 1.1, "emphasis": True},
            {"kind": "arrow", "x": 1.3, "y": 0.0, "z": 0.6, "scale": 1.0},
            {"kind": "sign", "x": 0.0, "y": 0.0, "z": -1.7, "scale": 0.9},
        ],
    },
    SceneTemplate.DISCUSSION_CTA: {
        "environment": "abstract",
        "camera": "static",
        "lighting": "studio",
        "ground": "none",
        "props": [
            {"kind": "number_card", "x": 0.0, "y": 0.0, "z": 0.4, "scale": 1.2, "emphasis": True},
            {"kind": "arrow", "x": 1.9, "y": 0.0, "z": -0.6, "scale": 1.0},
            {"kind": "sign", "x": -1.9, "y": 0.0, "z": -0.8, "scale": 0.9},
        ],
    },
}

_DIORAMA_FOG_DEFAULT = {
    DioramaLighting.DAY: 0.24,
    DioramaLighting.SUNSET: 0.34,
    DioramaLighting.UNDERWATER: 0.62,
    DioramaLighting.STUDIO: 0.20,
    DioramaLighting.NIGHT: 0.46,
}

_DIORAMA_SKY_DEFAULT = {
    DioramaLighting.DAY: "#9FD3D8",
    DioramaLighting.SUNSET: "#F2C879",
    DioramaLighting.UNDERWATER: "#0E3A4A",
    DioramaLighting.STUDIO: "#1B2B36",
    DioramaLighting.NIGHT: "#0A1420",
}

_DIORAMA_GROUND_DEFAULT = {
    DioramaGround.GRASS: "#6E8B5A",
    DioramaGround.SAND: "#D5CEC3",
    DioramaGround.SEABED: "#3E5C5E",
    DioramaGround.CONCRETE: "#3A4650",
    DioramaGround.WATER: "#2E7D8C",
    DioramaGround.NONE: "#0E2230",
    DioramaGround.SNOW: "#E8EEF2",
    DioramaGround.DIRT: "#6B543C",
    DioramaGround.ROCK: "#5C6168",
    DioramaGround.WOOD: "#6B4A2F",
}


def _normalize_primitive(item: Any) -> dict[str, Any] | None:
    if not isinstance(item, Mapping):
        return None
    try:
        shape = PrimitiveShapeDraft.model_validate(item)
    except ValueError:  # pragma: no cover - defensive fallback
        return None
    return shape.model_dump(mode="json")


def _normalize_diorama_prop(item: Any) -> dict[str, Any] | None:
    if isinstance(item, str):
        item = {"kind": item}
    if not isinstance(item, Mapping):
        return None

    kind = coerce_diorama_prop_kind(item.get("kind")).value
    object_id = re.sub(
        r"[^a-z0-9]+", "_", _as_str(item.get("object_id")).lower()
    ).strip("_")[:40]

    primitives: list[dict[str, Any]] = []
    if kind == "custom":
        for raw in _as_list(item.get("primitives"))[:24]:
            primitive = _normalize_primitive(raw)
            if primitive is not None:
                primitives.append(primitive)
        if not object_id or not primitives:
            return None

    return {
        "kind": kind,
        "object_id": object_id,
        "x": max(-7.0, min(7.0, _as_float(item.get("x"), 0.0))),
        "y": max(0.0, min(4.0, _as_float(item.get("y"), 0.0))),
        "z": max(-6.0, min(6.0, _as_float(item.get("z"), 0.0))),
        "scale": max(0.3, min(3.0, _as_float(item.get("scale"), 1.0))),
        "rotation_y": max(
            -180.0, min(180.0, _as_float(item.get("rotation_y"), 0.0))
        ),
        "emphasis": bool(item.get("emphasis", False)),
        "primitives": primitives,
    }


def _normalize_diorama(
    raw: Any,
    template: SceneTemplate,
    accent: str,
) -> dict[str, Any]:
    data = _as_dict(raw)
    defaults = _DIORAMA_DEFAULTS[template]

    environment = coerce_diorama_environment(
        data.get("environment") or defaults["environment"]
    )
    camera = coerce_diorama_camera(data.get("camera") or defaults["camera"])
    lighting = coerce_diorama_lighting(
        data.get("lighting") or defaults["lighting"]
    )
    ground = coerce_diorama_ground(data.get("ground") or defaults["ground"])

    props: list[dict[str, Any]] = []
    raw_props = _as_list(data.get("props")) or defaults["props"]
    for item in raw_props[:6]:
        prop = _normalize_diorama_prop(item)
        if prop is not None:
            props.append(prop)
    if not props:
        props = [
            {
                "kind": "rock",
                "x": 0.0,
                "y": 0.0,
                "z": 0.0,
                "scale": 1.0,
                "rotation_y": 0.0,
                "emphasis": False,
            }
        ]

    return {
        "environment": environment.value,
        "camera": camera.value,
        "lighting": lighting.value,
        "ground": ground.value,
        "fog": max(
            0.0,
            min(
                1.0,
                _as_float(data.get("fog"), _DIORAMA_FOG_DEFAULT[lighting]),
            ),
        ),
        "sky_color": _safe_color(
            data.get("sky_color"), _DIORAMA_SKY_DEFAULT[lighting]
        ),
        "ground_color": _safe_color(
            data.get("ground_color"), _DIORAMA_GROUND_DEFAULT[ground]
        ),
        "accent_color": _safe_color(data.get("accent_color"), accent),
        "props": props,
    }


def _normalize_scene(
    raw: Any,
    index: int,
    *,
    default_accent: str,
    meta_title: str,
) -> dict[str, Any]:
    data = _as_dict(raw)
    template_text = _as_str(data.get("scene_template"))
    if not template_text:
        raise NormalizationError(f"scene {index} is missing scene_template")
    try:
        template = SceneTemplate(template_text)
    except ValueError as exc:
        raise NormalizationError(
            f"scene {index} has unknown scene_template {template_text!r}"
        ) from exc

    narration = _as_str(data.get("narration"))
    if not narration:
        raise NormalizationError(f"scene {index} is missing narration")

    headline = _as_str(data.get("headline"))[:80]
    if not headline:
        headline = _fallback_headline(narration, meta_title)
    subheadline = _as_str(data.get("subheadline"))[:120]
    duration = max(90, _as_int(data.get("duration_in_frames"), 300))

    scene_id = _as_str(data.get("id")) or f"scene_{index:02d}"
    if not re.fullmatch(r"scene_[0-9]{2}", scene_id):
        scene_id = f"scene_{index:02d}"

    bullets = [
        _as_str(item)[:120]
        for item in _as_list(data.get("bullets"))[:3]
        if _as_str(item)
    ]

    scene_dict: dict[str, Any] = {
        "id": scene_id,
        "index": index,
        "scene_template": template.value,
        "start_frame": 0,
        "duration_in_frames": duration,
        "narration": narration,
        "headline": headline,
        "subheadline": subheadline,
        "icon": _safe_icon(data.get("icon")),
        "accent_color": _safe_color(data.get("accent_color"), default_accent),
        "background_variant": _safe_background(data.get("background_variant")),
        "transition_in": _safe_transition(data.get("transition_in")),
        "transition_out": _safe_transition(data.get("transition_out")),
        "bullets": bullets,
        "stat": _normalize_stat(data.get("stat"), template, headline, subheadline),
        "comparison": _normalize_comparison(
            data.get("comparison"), template, headline, subheadline
        ),
        "process": _normalize_process(
            data.get("process"), template, headline, subheadline
        ),
        "quote": _normalize_quote(data.get("quote"), template, headline),
        "cta": _normalize_cta(data.get("cta"), template),
        "diorama": _normalize_diorama(
            data.get("diorama"),
            template,
            _safe_color(data.get("accent_color"), default_accent),
        ),
        "sfx": _normalize_sfx(data.get("sfx"), duration),
        "words": _normalize_words(data.get("words"), narration, duration),
    }

    try:
        scene = Scene.model_validate(scene_dict)
    except Exception as exc:
        raise NormalizationError(
            f"scene {index} could not be normalized: {exc}"
        ) from exc
    return scene.model_dump(mode="json")


def _normalize_theme(raw: Any) -> dict[str, Any]:
    defaults = Theme().model_dump(mode="json")
    data = _as_dict(raw)
    for key, default in defaults.items():
        if key == "font_family":
            defaults[key] = _as_str(data.get(key), str(default))[:80]
        else:
            defaults[key] = _safe_color(data.get(key), str(default))
    return defaults


def _normalize_layout(raw: Any) -> dict[str, Any]:
    defaults = LayoutConfig().model_dump(mode="json")
    data = _as_dict(raw)
    for key in ("safe_area_top", "safe_area_bottom", "side_padding"):
        defaults[key] = max(0, min(600, _as_int(data.get(key), int(defaults[key]))))
    return defaults


def _normalize_subtitle(raw: Any) -> dict[str, Any]:
    defaults = SubtitleStyle().model_dump(mode="json")
    data = _as_dict(raw)
    style = _as_str(data.get("style"), str(defaults["style"])).lower()
    defaults["style"] = style if style in {"clean", "panel"} else "clean"
    for key in ("active_color", "inactive_color", "stroke_color"):
        defaults[key] = _safe_color(data.get(key), str(defaults[key]))
    defaults["panel_color"] = _safe_color_alpha(
        data.get("panel_color"), str(defaults["panel_color"])
    )
    defaults["font_size"] = max(32, min(80, _as_int(data.get("font_size"), 64)))
    defaults["max_words_per_line"] = max(
        2, min(6, _as_int(data.get("max_words_per_line"), 4))
    )
    defaults["bottom_offset"] = max(
        100, min(600, _as_int(data.get("bottom_offset"), 430))
    )
    return defaults


def _normalize_audio(raw: Any, total_frames: int) -> dict[str, Any]:
    data = _as_dict(raw)
    voiceover_src = _safe_path(data.get("voiceover_src"), "audio/voiceover.wav")
    bgm_src = _safe_path(data.get("bgm_src"), "bgm/curious.wav")
    bgm_volume = max(0.0, min(0.5, _as_float(data.get("bgm_volume"), 0.18)))
    ducked = max(0.0, min(bgm_volume, _as_float(data.get("bgm_ducked_volume"), 0.06)))
    return {
        "voiceover_src": voiceover_src,
        "voiceover_volume": max(
            0.0, min(1.0, _as_float(data.get("voiceover_volume"), 1.0))
        ),
        "bgm_src": bgm_src,
        "bgm_volume": bgm_volume,
        "bgm_ducked_volume": ducked,
        "duck_fade_frames": max(
            0, min(60, _as_int(data.get("duck_fade_frames"), 18))
        ),
        "duration_ms": int(round(total_frames * 1000 / FPS)),
    }


def _normalize_platform(
    raw: Any,
    *,
    fallback_title: str,
    fallback_caption: str,
) -> dict[str, Any]:
    data = _as_dict(raw)
    title = _as_str(data.get("title"))[:100]
    if len(title) < 5:
        title = fallback_title[:100]
    caption = _as_str(data.get("caption"))[:2200]
    if len(caption) < 10:
        caption = fallback_caption[:2200]

    hashtags: list[str] = []
    for value in _as_list(data.get("hashtags")):
        tag = _as_str(value)
        if not tag:
            continue
        if not tag.startswith("#"):
            tag = "#" + tag
        tag = re.sub(r"\s+", "", tag)
        if len(tag) > 1 and tag not in hashtags:
            hashtags.append(tag[:60])

    for fallback in ("#fakta", "#edukasi", "#xentra"):
        if len(hashtags) >= 3:
            break
        if fallback not in hashtags:
            hashtags.append(fallback)

    return {
        "title": title,
        "caption": caption,
        "hashtags": hashtags[:15],
    }


def _normalize_social(raw: Any, meta_title: str) -> dict[str, Any]:
    data = _as_dict(raw)
    fallback_title = meta_title if len(meta_title) >= 5 else "Fakta Menarik"
    fallback_caption = (
        f"{meta_title}. Simak sampai habis dan tulis pendapatmu di komentar."
    )
    return {
        "youtube_shorts": _normalize_platform(
            data.get("youtube_shorts"),
            fallback_title=fallback_title,
            fallback_caption=fallback_caption,
        ),
        "tiktok": _normalize_platform(
            data.get("tiktok"),
            fallback_title=fallback_title,
            fallback_caption=fallback_caption,
        ),
        "instagram_reels": _normalize_platform(
            data.get("instagram_reels"),
            fallback_title=fallback_title,
            fallback_caption=fallback_caption,
        ),
        "thumbnail_text": (
            _as_str(data.get("thumbnail_text"))[:40]
            or truncate_words(meta_title, 6)[:40]
            or "Fakta Menarik"
        ),
        "pinned_comment": (
            _as_str(data.get("pinned_comment"))[:300]
            or "Menurutmu, apa fakta yang paling mengejutkan? Tulis di komentar!"
        ),
    }


def normalize_bundle(raw: Mapping[str, Any]) -> ProductionBundle:
    """Return a render-safe bundle or raise ``NormalizationError``."""
    data = copy.deepcopy(dict(raw))

    raw_scenes = _as_list(data.get("scenes"))
    if not MIN_SCENES <= len(raw_scenes) <= MAX_SCENES:
        raise NormalizationError(
            f"expected {MIN_SCENES}-{MAX_SCENES} scenes, got {len(raw_scenes)}"
        )

    meta_input = _as_dict(data.get("meta"))
    theme = _normalize_theme(data.get("theme"))
    meta_title = _as_str(meta_input.get("title")) or _as_str(
        meta_input.get("topic")
    ) or "Fakta Menarik"

    scenes = [
        _normalize_scene(
            scene,
            index,
            default_accent=theme["accent"],
            meta_title=meta_title,
        )
        for index, scene in enumerate(raw_scenes, start=1)
    ]

    durations = [scene["duration_in_frames"] for scene in scenes]
    total = sum(durations)
    if total < MIN_TOTAL_FRAMES:
        durations[-1] += MIN_TOTAL_FRAMES - total
    elif total > MAX_TOTAL_FRAMES:
        try:
            durations = fit_durations(durations, MAX_TOTAL_FRAMES)
        except ValueError as exc:
            raise NormalizationError(str(exc)) from exc

    cursor = 0
    for scene, duration in zip(scenes, durations, strict=True):
        if duration != scene["duration_in_frames"]:
            scene["duration_in_frames"] = duration
            scene["words"] = _normalize_words(
                scene["words"], scene["narration"], duration
            )
            scene["sfx"] = _normalize_sfx(scene["sfx"], duration)
        scene["start_frame"] = cursor
        cursor += duration

    total_frames = cursor
    total_words = sum(word_count(scene["narration"]) for scene in scenes)
    if not MIN_WORDS <= total_words <= MAX_WORDS:
        raise NormalizationError(
            f"narration has {total_words} words; expected {MIN_WORDS}-{MAX_WORDS}"
        )

    topic = _as_str(meta_input.get("topic")) or meta_title
    title = _as_str(meta_input.get("title")) or topic
    slug = _as_str(meta_input.get("slug")) or slugify(title)
    meta = {
        "topic": topic,
        "title": title,
        "slug": slug,
        "total_duration_in_frames": total_frames,
        "total_duration_seconds": round(total_frames / FPS, 3),
        "scene_count": len(scenes),
        "word_count": total_words,
        "generated_at": meta_input.get("generated_at")
        or datetime.now(UTC),
    }

    render_defaults = RenderConfig().model_dump(mode="json")
    render_defaults.update(
        {
            "fps": 60,
            "width": 1080,
            "height": 1920,
            "codec": "h264",
            "crf": max(0, min(51, _as_int(_as_dict(data.get("render")).get("crf"), 18))),
            "composition_id": _as_str(
                _as_dict(data.get("render")).get("composition_id"),
                str(render_defaults["composition_id"]),
            )[:60],
        }
    )

    data["meta"] = meta
    data["render"] = render_defaults
    data["theme"] = theme
    data["layout"] = _normalize_layout(data.get("layout"))
    data["subtitle"] = _normalize_subtitle(data.get("subtitle"))
    data["scenes"] = scenes
    data["audio"] = _normalize_audio(data.get("audio"), total_frames)
    data["social"] = _normalize_social(data.get("social"), title)

    try:
        return ProductionBundle.model_validate(data)
    except Exception as exc:
        raise NormalizationError(f"final bundle validation failed: {exc}") from exc


def normalization_issues(bundle: ProductionBundle) -> list[str]:
    """Collect non-fatal content issues for the QA role."""
    issues: list[str] = []
    for scene in bundle.scenes:
        issues.extend(template_content_issues(scene))
        if not scene.words:
            issues.append(f"{scene.id}: no word timestamps")

    present = {scene.scene_template for scene in bundle.scenes}
    missing = [template.value for template in SceneTemplate if template not in present]
    if missing:
        issues.append("missing scene templates: " + ", ".join(missing))
    if bundle.scenes[0].scene_template != SceneTemplate.HOOK_KINETIC:
        issues.append("first scene is not hook_kinetic")
    if bundle.scenes[-1].scene_template != SceneTemplate.DISCUSSION_CTA:
        issues.append("last scene is not discussion_cta")
    return issues
