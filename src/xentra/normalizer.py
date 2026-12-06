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
    ActionSceneKind,
    CharacterPose,
    ColumnTone,
    ComparisonBlock,
    ContextPropKind,
    ContextPropMood,
    CtaBlock,
    FormulaBlock,
    IconColumnsBlock,
    IconName,
    InfographicCardKind,
    LayoutConfig,
    MindMapBlock,
    MotionBeat,
    NumberGridBlock,
    ProcessBlock,
    ProductionBundle,
    QuoteBlock,
    ReceiptBlock,
    RenderConfig,
    Scene,
    SceneLayoutKind,
    SceneTemplate,
    SfxName,
    SocialPostBlock,
    StatBlock,
    SubtitleStyle,
    Theme,
    TimelineBlock,
    TransitionType,
    VectorLayerDraft,
    coerce_action_scene,
    coerce_canvas_tone,
    coerce_card_kind,
    coerce_column_tone,
    coerce_layout_mode,
    coerce_motif,
    coerce_motion_beat,
    coerce_presenter_pose,
    coerce_prop_kind,
    coerce_prop_mood,
    template_content_issues,
    word_count,
)
from .utils.frames import distribute_evenly, fit_durations, frames_to_ms, ms_to_frames
from .utils.text import slugify, truncate_words

_TRAILING_PUNCT_RE = re.compile(r"^[.,!?;:…\)\]}”’\"']+$")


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


def _safe_tone(value: Any) -> str:
    return coerce_canvas_tone(value).value


def _safe_motif(value: Any) -> str:
    return coerce_motif(value).value


def _safe_presenter_pose(value: Any) -> str:
    return coerce_presenter_pose(value).value


def _safe_action_scene(value: Any) -> str:
    return coerce_action_scene(value).value


def _safe_layout_mode(value: Any) -> str:
    return coerce_layout_mode(value).value


def _safe_motion_beat(value: Any) -> str:
    return coerce_motion_beat(value).value


def _safe_card_kind(value: Any) -> str:
    return coerce_card_kind(value).value


def _safe_prop_mood(value: Any) -> str:
    return coerce_prop_mood(value).value


def _safe_prop_kind(value: Any) -> str:
    return coerce_prop_kind(value).value


def _safe_column_tone(value: Any) -> str:
    return coerce_column_tone(value).value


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

        if words and _TRAILING_PUNCT_RE.match(word):
            prev = words[-1]
            prev["word"] = f"{prev['word']}{word}"[:80]
            prev["end_ms"] = max(prev["end_ms"], end_ms)
            prev["end_frame"] = max(prev["end_frame"], end_frame)
            continue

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
    tone = _safe_column_tone(data.get("tone") or ColumnTone.NEUTRAL.value)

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
        label = label or (subheadline or headline or "Data Utama")[:120]
        if not bars:
            bars = [{"label": label[:60], "value": 73.0, "display_value": value}]
    elif not value and not label and not bars:
        return StatBlock().model_dump(mode="json")

    return {
        "value": value,
        "label": label,
        "caption": caption,
        "tone": tone,
        "bars": bars,
    }


def _normalize_comparison(
    raw: Any,
    template: SceneTemplate,
    headline: str,
    subheadline: str,
) -> dict[str, Any]:
    data = _as_dict(raw)
    left = _as_dict(data.get("left"))
    right = _as_dict(data.get("right"))

    def side(source: Mapping[str, Any], default_tone: str) -> dict[str, Any]:
        return {
            "label": _as_str(source.get("label"))[:40],
            "title": _as_str(source.get("title"))[:80],
            "tone": _safe_column_tone(source.get("tone") or default_tone),
            "points": [
                _as_str(point)[:120]
                for point in _as_list(source.get("points"))[:4]
                if _as_str(point)
            ],
        }

    normalized_left = side(left, ColumnTone.NEGATIVE.value)
    normalized_right = side(right, ColumnTone.POSITIVE.value)
    verdict = _as_str(data.get("verdict"))[:160]

    if template == SceneTemplate.SPLIT_COMPARE:
        if not normalized_left["title"]:
            normalized_left["title"] = "Kondisi Awal"
        if not normalized_left["label"]:
            normalized_left["label"] = normalized_left["title"][:20].upper()
        if len(normalized_left["points"]) < 2:
            normalized_left["points"] = ["Pola lama tanpa penyesuaian", "Risiko tidak terkontrol"]
        if not normalized_right["title"]:
            normalized_right["title"] = "Kondisi Optimal"
        if not normalized_right["label"]:
            normalized_right["label"] = normalized_right["title"][:20].upper()
        if len(normalized_right["points"]) < 2:
            normalized_right["points"] = ["Didukung mekanisme terukur", "Hasil lebih stabil"]
        verdict = verdict or (subheadline or headline)[:160]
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
                "title": "Tahap pertama",
                "description": headline[:180],
                "icon": IconName.LIGHTBULB.value,
            },
            {
                "title": "Tahap kedua",
                "description": (subheadline or "Mekanisme bekerja efektif.")[:180],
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
    stamp = _as_str(data.get("stamp"))[:24] or "CATATAN"

    if template == SceneTemplate.CALLOUT_QUOTE and not text:
        text = headline[:300]
        attribution = attribution or "Xentra"
    elif not text:
        return QuoteBlock().model_dump(mode="json")

    return {"text": text, "attribution": attribution, "stamp": stamp}


def _normalize_cta(
    raw: Any,
    template: SceneTemplate,
    bullets: list[str],
) -> dict[str, Any]:
    data = _as_dict(raw)
    question = _as_str(data.get("question"))[:200]
    prompt = _as_str(data.get("prompt"))[:160]
    keywords = [
        _as_str(keyword)[:30]
        for keyword in _as_list(data.get("keywords"))[:6]
        if _as_str(keyword)
    ]

    options: list[dict[str, Any]] = []
    keys = ("A", "B", "C")
    for idx, item in enumerate(_as_list(data.get("options"))[:3]):
        if isinstance(item, Mapping):
            text = _as_str(item.get("text"))[:64]
            if not text:
                continue
            key = _as_str(item.get("key")).upper()
            options.append(
                {
                    "key": key if key in keys else keys[idx],
                    "text": text,
                    "highlight": bool(item.get("highlight", idx == 0)),
                }
            )
        elif isinstance(item, str) and item.strip():
            options.append(
                {
                    "key": keys[idx],
                    "text": item.strip()[:64],
                    "highlight": idx == 0,
                }
            )

    if template == SceneTemplate.DISCUSSION_CTA:
        question = question or "Menurutmu, bagian mana yang paling menentukan?"
        prompt = prompt or "Tulis pilihan dan pendapatmu di kolom komentar."
        if not keywords:
            keywords = bullets[:3] or ["A", "B", "C"]
        if not options and keywords:
            for idx, kw in enumerate(keywords[:3]):
                options.append(
                    {
                        "key": keys[idx],
                        "text": kw[:64],
                        "highlight": idx == 0,
                    }
                )
    elif not question and not prompt and not keywords and not options:
        return CtaBlock().model_dump(mode="json")

    return {
        "question": question,
        "prompt": prompt,
        "options": options,
        "keywords": keywords,
    }


_DEFAULT_CARD_BY_TEMPLATE: dict[SceneTemplate, InfographicCardKind] = {
    SceneTemplate.HOOK_KINETIC: InfographicCardKind.STAT_CALLOUT,
    SceneTemplate.HERO_SPOTLIGHT: InfographicCardKind.ICON_COLUMNS,
    SceneTemplate.DATA_COUNTER: InfographicCardKind.STAT_CALLOUT,
    SceneTemplate.SPLIT_COMPARE: InfographicCardKind.TWO_COLUMN_COMPARE,
    SceneTemplate.PROCESS_FLOW: InfographicCardKind.FORMULA_FLOW,
    SceneTemplate.CALLOUT_QUOTE: InfographicCardKind.RECEIPT_STAMP,
    SceneTemplate.DISCUSSION_CTA: InfographicCardKind.QUIZ_CTA,
}


def _normalize_infographic(
    raw: Any,
    template: SceneTemplate,
    *,
    headline: str,
    subheadline: str,
    bullets: list[str],
    stat: dict[str, Any],
    process: dict[str, Any],
    quote: dict[str, Any],
) -> dict[str, Any]:
    data = _as_dict(raw)
    default_card = _DEFAULT_CARD_BY_TEMPLATE[template].value
    card_kind = _safe_card_kind(data.get("card_kind") or default_card)

    progressive_items = [
        _as_str(item)[:80]
        for item in _as_list(data.get("progressive_items"))[:8]
        if _as_str(item)
    ]

    # Receipt block
    raw_receipt = _as_dict(data.get("receipt"))
    receipt_rows: list[dict[str, Any]] = []
    for item in _as_list(raw_receipt.get("rows"))[:5]:
        if isinstance(item, Mapping):
            label = _as_str(item.get("label"))[:64]
            if label:
                receipt_rows.append(
                    {
                        "label": label,
                        "value": _as_str(item.get("value"))[:32],
                        "highlight": bool(item.get("highlight", False)),
                    }
                )
    if not receipt_rows and card_kind == InfographicCardKind.RECEIPT_STAMP.value:
        source_lines = bullets or [quote.get("text") or headline]
        receipt_rows = [
            {
                "label": line[:64],
                "value": f"#{idx}",
                "highlight": idx == len(source_lines),
            }
            for idx, line in enumerate(source_lines[:4], start=1)
            if line
        ]

    receipt = {
        "title": (_as_str(raw_receipt.get("title")) or headline)[:48],
        "rows": receipt_rows,
        "total_label": _as_str(raw_receipt.get("total_label"))[:32]
        or ("Ringkasan" if receipt_rows else ""),
        "total_value": _as_str(raw_receipt.get("total_value"))[:32]
        or (quote.get("attribution")[:32] if receipt_rows else ""),
        "stamp_text": (
            _as_str(raw_receipt.get("stamp_text"))
            or _as_str(quote.get("stamp"))
            or "TERCATAT"
        )[:24],
        "stamp_tone": _safe_column_tone(
            raw_receipt.get("stamp_tone") or ColumnTone.NEGATIVE.value
        ),
    }
    if card_kind != InfographicCardKind.RECEIPT_STAMP.value and not receipt_rows:
        receipt = ReceiptBlock().model_dump(mode="json")

    # Number grid block
    raw_grid = _as_dict(data.get("number_grid"))
    if raw_grid or card_kind == InfographicCardKind.NUMBER_GRID.value:
        total = max(4, min(35, _as_int(raw_grid.get("total"), 28)))
        filled = max(0, min(total, _as_int(raw_grid.get("filled"), max(1, total - 4))))
        columns = max(3, min(7, _as_int(raw_grid.get("columns"), 7)))
        number_grid = {
            "title": (_as_str(raw_grid.get("title")) or headline)[:48],
            "total": total,
            "filled": filled,
            "columns": columns,
            "unit_label": (
                _as_str(raw_grid.get("unit_label"))
                or stat.get("label")
                or subheadline
            )[:32],
        }
    else:
        number_grid = NumberGridBlock().model_dump(mode="json")

    # Formula flow block
    raw_formula = _as_dict(data.get("formula"))
    formula_steps: list[dict[str, Any]] = []
    for idx, item in enumerate(_as_list(raw_formula.get("steps"))[:3], start=1):
        if isinstance(item, Mapping):
            label = _as_str(item.get("label"))[:48]
            if label:
                formula_steps.append(
                    {
                        "step_number": max(1, min(4, _as_int(item.get("step_number"), idx))),
                        "label": label,
                        "badge_text": _as_str(item.get("badge_text"))[:24],
                        "icon": _safe_icon(item.get("icon")),
                        "tone": _safe_column_tone(
                            item.get("tone") or ColumnTone.POSITIVE.value
                        ),
                    }
                )
    if not formula_steps and card_kind == InfographicCardKind.FORMULA_FLOW.value:
        for idx, step in enumerate(process.get("steps", [])[:3], start=1):
            formula_steps.append(
                {
                    "step_number": idx,
                    "label": _as_str(step.get("title"))[:48] or f"Langkah {idx}",
                    "badge_text": _as_str(step.get("description"))[:24],
                    "icon": _safe_icon(step.get("icon")),
                    "tone": ColumnTone.POSITIVE.value,
                }
            )
    if formula_steps:
        formula = {
            "steps": formula_steps,
            "result_label": (_as_str(raw_formula.get("result_label")) or "Hasil")[:40],
            "result_value": (
                _as_str(raw_formula.get("result_value"))
                or subheadline
                or headline
            )[:60],
            "result_tone": _safe_column_tone(
                raw_formula.get("result_tone") or ColumnTone.POSITIVE.value
            ),
        }
    else:
        formula = FormulaBlock().model_dump(mode="json")

    # Icon columns block
    raw_cols = _as_dict(data.get("icon_columns"))
    columns_list: list[dict[str, Any]] = []
    for item in _as_list(raw_cols.get("columns"))[:3]:
        if isinstance(item, Mapping):
            title = _as_str(item.get("title"))[:48]
            if title:
                columns_list.append(
                    {
                        "title": title,
                        "subtitle": _as_str(item.get("subtitle"))[:96],
                        "icon": _safe_icon(item.get("icon")),
                        "tone": _safe_column_tone(
                            item.get("tone") or ColumnTone.NEUTRAL.value
                        ),
                    }
                )
    if not columns_list and card_kind == InfographicCardKind.ICON_COLUMNS.value:
        source_bullets = bullets[:3] if bullets else [subheadline or headline]
        default_tones = [
            ColumnTone.NEUTRAL.value,
            ColumnTone.POSITIVE.value,
            ColumnTone.WARNING.value,
        ]
        default_icons = [
            IconName.LIGHTBULB.value,
            IconName.CHECK_CIRCLE.value,
            IconName.SPARKLES.value,
        ]
        for idx, text in enumerate(source_bullets):
            if text:
                columns_list.append(
                    {
                        "title": truncate_words(text, 4)[:48],
                        "subtitle": text[:96],
                        "icon": default_icons[idx % len(default_icons)],
                        "tone": default_tones[idx % len(default_tones)],
                    }
                )
    icon_columns = (
        {"columns": columns_list}
        if columns_list
        else IconColumnsBlock().model_dump(mode="json")
    )

    # Social / viral post block
    raw_social = _as_dict(data.get("social_post"))
    social_body = (
        _as_str(raw_social.get("body"))
        or _as_str(quote.get("text"))
        or subheadline
        or headline
    )[:160]
    if raw_social or card_kind == InfographicCardKind.SOCIAL_POST.value:
        social_post = {
            "handle": (_as_str(raw_social.get("handle")) or "@info_publik")[:40],
            "tag": (_as_str(raw_social.get("tag")) or "KABAR")[:24],
            "body": social_body,
            "footnote": (_as_str(raw_social.get("footnote")) or subheadline)[:80],
            "stamp_text": (
                _as_str(raw_social.get("stamp_text"))
                or _as_str(quote.get("stamp"))
                or "CEK FAKTA"
            )[:24],
            "stamp_tone": _safe_column_tone(
                raw_social.get("stamp_tone") or ColumnTone.NEGATIVE.value
            ),
        }
    else:
        social_post = SocialPostBlock().model_dump(mode="json")

    # Mind-map / relationship diagram block
    raw_mind_map = _as_dict(data.get("mind_map"))
    mm_branches: list[dict[str, Any]] = []
    for item in _as_list(raw_mind_map.get("branches"))[:4]:
        if isinstance(item, Mapping):
            label = _as_str(item.get("label"))[:36]
            if label:
                mm_branches.append(
                    {
                        "label": label,
                        "detail": _as_str(item.get("detail"))[:64],
                        "icon": _safe_icon(item.get("icon")),
                        "tone": _safe_column_tone(
                            item.get("tone") or ColumnTone.NEUTRAL.value
                        ),
                    }
                )
    if not mm_branches and card_kind == InfographicCardKind.MIND_MAP.value:
        fallback_items = bullets[:4] or progressive_items[:4] or [subheadline or headline]
        tones = [
            ColumnTone.NEUTRAL.value,
            ColumnTone.POSITIVE.value,
            ColumnTone.WARNING.value,
            ColumnTone.NEGATIVE.value,
        ]
        icons = [
            IconName.BRAIN.value,
            IconName.LIGHTBULB.value,
            IconName.ACTIVITY.value,
            IconName.CHECK_CIRCLE.value,
        ]
        for idx, text in enumerate(fallback_items):
            if text:
                mm_branches.append(
                    {
                        "label": truncate_words(text, 4)[:36],
                        "detail": text[:64],
                        "icon": icons[idx % len(icons)],
                        "tone": tones[idx % len(tones)],
                    }
                )
    mind_map = (
        {
            "center_label": (_as_str(raw_mind_map.get("center_label")) or headline)[:40],
            "branches": mm_branches,
        }
        if mm_branches
        else MindMapBlock().model_dump(mode="json")
    )

    # Vertical timeline flow block
    raw_timeline = _as_dict(data.get("timeline"))
    tl_events: list[dict[str, Any]] = []
    for idx, item in enumerate(_as_list(raw_timeline.get("events"))[:4], start=1):
        if isinstance(item, Mapping):
            title = _as_str(item.get("title"))[:48]
            if title:
                tl_events.append(
                    {
                        "time_label": (_as_str(item.get("time_label")) or f"Tahap {idx}")[:24],
                        "title": title,
                        "detail": _as_str(item.get("detail"))[:72],
                        "tone": _safe_column_tone(
                            item.get("tone") or ColumnTone.NEUTRAL.value
                        ),
                    }
                )
    if not tl_events and card_kind == InfographicCardKind.TIMELINE_FLOW.value:
        step_items = process.get("steps", [])[:4]
        if step_items:
            for idx, step in enumerate(step_items, start=1):
                tl_events.append(
                    {
                        "time_label": f"Tahap {idx}",
                        "title": _as_str(step.get("title"))[:48] or f"Langkah {idx}",
                        "detail": _as_str(step.get("description"))[:72],
                        "tone": ColumnTone.POSITIVE.value
                        if idx == len(step_items)
                        else ColumnTone.NEUTRAL.value,
                    }
                )
        else:
            for idx, text in enumerate(
                (bullets[:4] or [headline]), start=1
            ):
                if text:
                    tl_events.append(
                        {
                            "time_label": f"Fase {idx}",
                            "title": truncate_words(text, 5)[:48],
                            "detail": text[:72],
                            "tone": ColumnTone.NEUTRAL.value,
                        }
                    )
    timeline = (
        {"events": tl_events}
        if tl_events
        else TimelineBlock().model_dump(mode="json")
    )

    return {
        "card_kind": card_kind,
        "progressive_items": progressive_items,
        "receipt": receipt,
        "number_grid": number_grid,
        "formula": formula,
        "icon_columns": icon_columns,
        "social_post": social_post,
        "mind_map": mind_map,
        "timeline": timeline,
    }


_CANVAS_DEFAULTS: dict[SceneTemplate, dict[str, Any]] = {
    SceneTemplate.HOOK_KINETIC: {
        "tone": "paper",
        "layout_mode": SceneLayoutKind.HERO_ILLUSTRATION.value,
        "motion_beat": MotionBeat.HIGHLIGHT_SWEEP.value,
        "motif": "burst",
        "presenter_pose": CharacterPose.EXPLAINING.value,
        "prop_kind": ContextPropKind.LIGHTBULB_IDEA.value,
    },
    SceneTemplate.HERO_SPOTLIGHT: {
        "tone": "cream",
        "layout_mode": SceneLayoutKind.HERO_ILLUSTRATION.value,
        "motion_beat": MotionBeat.ENTER_REVEAL.value,
        "motif": "rings",
        "presenter_pose": CharacterPose.CONFIDENT.value,
        "prop_kind": ContextPropKind.COMPASS_MAP.value,
    },
    SceneTemplate.DATA_COUNTER: {
        "tone": "sky",
        "layout_mode": SceneLayoutKind.STAT_SPOTLIGHT.value,
        "motion_beat": MotionBeat.COUNT_UP.value,
        "motif": "grid",
        "presenter_pose": CharacterPose.POINTING.value,
        "prop_kind": ContextPropKind.CHART_TREND.value,
    },
    SceneTemplate.SPLIT_COMPARE: {
        "tone": "paper",
        "layout_mode": SceneLayoutKind.SPLIT_COMPARISON.value,
        "motion_beat": MotionBeat.STEP_STAGGER.value,
        "motif": "dots",
        "presenter_pose": CharacterPose.NONE.value,
        "prop_kind": ContextPropKind.SCALE_BALANCE.value,
    },
    SceneTemplate.PROCESS_FLOW: {
        "tone": "sand",
        "layout_mode": SceneLayoutKind.PROGRESSIVE_DIAGRAM.value,
        "motion_beat": MotionBeat.LINE_DRAW.value,
        "motif": "waves",
        "presenter_pose": CharacterPose.EXPLAINING.value,
        "prop_kind": ContextPropKind.FACTORY_GEAR.value,
    },
    SceneTemplate.CALLOUT_QUOTE: {
        "tone": "blush",
        "layout_mode": SceneLayoutKind.CHARACTER_REACTION.value,
        "motion_beat": MotionBeat.STAMP_SLAM.value,
        "motif": "burst",
        "presenter_pose": CharacterPose.SURPRISED.value,
        "prop_kind": ContextPropKind.DOCUMENT_RECEIPT.value,
    },
    SceneTemplate.DISCUSSION_CTA: {
        "tone": "mint",
        "layout_mode": SceneLayoutKind.INTERACTIVE_CTA.value,
        "motion_beat": MotionBeat.STEP_STAGGER.value,
        "motif": "rings",
        "presenter_pose": CharacterPose.CELEBRATING.value,
        "prop_kind": ContextPropKind.MEGAPHONE_VOICE.value,
    },
}


def _normalize_vector_layer(item: Any) -> dict[str, Any] | None:
    if not isinstance(item, Mapping):
        return None
    try:
        layer = VectorLayerDraft.model_validate(item)
    except ValueError:
        return None
    return layer.model_dump(mode="json")


def _normalize_context_prop(
    item: Any,
    default_mood: str,
) -> dict[str, Any] | None:
    if isinstance(item, str):
        item = {"object_id": item}
    if not isinstance(item, Mapping):
        return None

    object_id = re.sub(
        r"[^a-z0-9]+", "_", _as_str(item.get("object_id")).lower()
    ).strip("_")[:40]
    if not object_id:
        return None

    prop_kind = _safe_prop_kind(item.get("prop_kind") or ContextPropKind.CUSTOM.value)
    layers: list[dict[str, Any]] = []
    for raw in _as_list(item.get("layers"))[:18]:
        layer = _normalize_vector_layer(raw)
        if layer is not None:
            layers.append(layer)

    if prop_kind == ContextPropKind.CUSTOM.value and not layers:
        # Infer a semantic built-in prop kind from object_id if layers omitted
        inferred = coerce_prop_kind(object_id)
        if inferred is not ContextPropKind.CUSTOM:
            prop_kind = inferred.value
        else:
            prop_kind = ContextPropKind.LIGHTBULB_IDEA.value

    return {
        "object_id": object_id,
        "label": _as_str(item.get("label"))[:80],
        "prop_kind": prop_kind,
        "mood": _safe_prop_mood(item.get("mood") or default_mood),
        "scale": max(0.5, min(1.6, _as_float(item.get("scale"), 1.0))),
        "rotation": max(-20.0, min(20.0, _as_float(item.get("rotation"), 0.0))),
        "emphasis": bool(item.get("emphasis", False)),
        "layers": layers,
    }


def _fallback_prop(prop_kind: str, mood: str) -> dict[str, Any]:
    return {
        "object_id": "topic_prop",
        "label": "Konteks Topik",
        "prop_kind": prop_kind,
        "mood": mood,
        "scale": 1.0,
        "rotation": 0.0,
        "emphasis": True,
        "layers": [],
    }


_ACTION_KEYWORDS: tuple[tuple[tuple[str, ...], str], ...] = (
    (("bersalaman", "salaman", "jabat tangan", "jabatan tangan", "handshake"), ActionSceneKind.HANDSHAKE.value),
    (("menyapa", "sapaan", "tersenyum", "senyuman", "halo", "lambaikan"), ActionSceneKind.GREETING_WAVE.value),
    (("dokter", "rumah sakit", "pasien", "nicu", "periksa", "klinik", "medis"), ActionSceneKind.DOCTOR_CHECKUP.value),
    (("kasir", "bayar", "tagihan", "membayar", "pembayaran", "transaksi"), ActionSceneKind.CASHIER_PAYMENT.value),
    (("tidur", "begadang", "kasur", "terlelap", "insomnia"), ActionSceneKind.SLEEP_BED.value),
    (("meja kerja", "kantor", "rekan kerja", "laptop", "produktif"), ActionSceneKind.WORKING_DESK.value),
    (("diskusi", "rapat", "kolaborasi", "bersama tim"), ActionSceneKind.TEAM_DISCUSSION.value),
    (("ponsel", "layar", "medsos", "scroll", "notifikasi", "hp"), ActionSceneKind.PHONE_SCROLLING.value),
    (("kopi", "kafein", "makan", "minum", "nongkrong"), ActionSceneKind.EATING_COFFEE.value),
    (("olahraga", "lari", "jogging", "kebugaran"), ActionSceneKind.EXERCISING.value),
    (("membantu", "tolong", "bantuan", "menolong"), ActionSceneKind.HELPING_HAND.value),
    (("mendengar", "empati", "curhat", "peduli"), ActionSceneKind.LISTENING_EMPATHY.value),
    (("belajar", "membaca", "buku", "studi", "riset"), ActionSceneKind.READING_STUDY.value),
    (("berjalan", "langkah", "pejalan", "komuter"), ActionSceneKind.WALKING_TOGETHER.value),
    (("debat", "konflik", "selisih", "protes", "tegang"), ActionSceneKind.CONFLICT_DEBATE.value),
    (("bingung", "pertanyaan", "tanya", "penasaran", "kenapa"), ActionSceneKind.THINKING_QUESTION.value),
)


def _infer_action_scene(text: str) -> str:
    lowered = text.lower()
    for tokens, action in _ACTION_KEYWORDS:
        if any(token in lowered for token in tokens):
            return action
    return ActionSceneKind.NONE.value


def _normalize_canvas(
    raw: Any,
    template: SceneTemplate,
    headline: str,
    narration: str = "",
) -> dict[str, Any]:
    data = _as_dict(raw)
    defaults = _CANVAS_DEFAULTS[template]

    default_mood = _safe_prop_mood(data.get("prop_mood") or ContextPropMood.NORMAL.value)
    raw_props = data.get("props") if "props" in data else data.get("illustrations")
    props: list[dict[str, Any]] = []
    for item in _as_list(raw_props)[:2]:
        prop = _normalize_context_prop(item, default_mood)
        if prop is not None:
            props.append(prop)
    if not props:
        props = [_fallback_prop(defaults["prop_kind"], default_mood)]

    highlights: list[str] = []
    for item in _as_list(data.get("highlight_words")):
        text = _as_str(item)
        if text and text.casefold() not in {word.casefold() for word in highlights}:
            highlights.append(text[:24])
        if len(highlights) >= 4:
            break

    chapter_kicker = (
        _as_str(data.get("chapter_kicker"))
        or _as_str(data.get("section_label"))
    )[:32]
    chapter_title = (
        _as_str(data.get("chapter_title"))
        or _as_str(data.get("chapter_label"))
        or headline
    )[:60]

    pose_raw = data.get("presenter_pose") or data.get("guide_pose") or defaults["presenter_pose"]
    raw_action = _as_str(data.get("action_scene"))
    action_scene = (
        _safe_action_scene(raw_action)
        if raw_action
        else _infer_action_scene(f"{headline} {narration}")
    )

    return {
        "tone": _safe_tone(data.get("tone") or defaults["tone"]),
        "layout_mode": _safe_layout_mode(
            data.get("layout_mode") or defaults["layout_mode"]
        ),
        "motion_beat": _safe_motion_beat(
            data.get("motion_beat") or defaults["motion_beat"]
        ),
        "chapter_kicker": chapter_kicker,
        "chapter_title": chapter_title,
        "highlight_words": highlights,
        "presenter_pose": _safe_presenter_pose(pose_raw),
        "action_scene": action_scene,
        "speech_bubble": _as_str(data.get("speech_bubble"))[:42],
        "motif": _safe_motif(data.get("motif") or defaults["motif"]),
        "source_note": _as_str(data.get("source_note"))[:120],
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
    duration = max(45, _as_int(data.get("duration_in_frames"), 180))

    scene_id = _as_str(data.get("id")) or f"scene_{index:02d}"
    if not re.fullmatch(r"scene_[0-9]{2}", scene_id):
        scene_id = f"scene_{index:02d}"

    bullets = [
        _as_str(item)[:120]
        for item in _as_list(data.get("bullets"))[:4]
        if _as_str(item)
    ]

    stat = _normalize_stat(data.get("stat"), template, headline, subheadline)
    comparison = _normalize_comparison(
        data.get("comparison"), template, headline, subheadline
    )
    process = _normalize_process(
        data.get("process"), template, headline, subheadline
    )
    quote = _normalize_quote(data.get("quote"), template, headline)
    cta = _normalize_cta(data.get("cta"), template, bullets)
    infographic = _normalize_infographic(
        data.get("infographic"),
        template,
        headline=headline,
        subheadline=subheadline,
        bullets=bullets,
        stat=stat,
        process=process,
        quote=quote,
    )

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
        "transition_in": _safe_transition(data.get("transition_in")),
        "transition_out": _safe_transition(data.get("transition_out")),
        "bullets": bullets,
        "stat": stat,
        "comparison": comparison,
        "process": process,
        "quote": quote,
        "cta": cta,
        "infographic": infographic,
        "canvas": _normalize_canvas(
            data.get("canvas"), template, headline, narration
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
    defaults["style"] = style if style in {"clean", "panel"} else "panel"
    for key in ("active_color", "inactive_color", "stroke_color"):
        defaults[key] = _safe_color(data.get(key), str(defaults[key]))
    defaults["panel_color"] = _safe_color_alpha(
        data.get("panel_color"), str(defaults["panel_color"])
    )
    defaults["font_size"] = max(
        28, min(80, _as_int(data.get("font_size"), int(defaults["font_size"])))
    )
    defaults["max_words_per_line"] = max(
        2,
        min(
            8,
            _as_int(
                data.get("max_words_per_line"),
                int(defaults["max_words_per_line"]),
            ),
        ),
    )
    defaults["bottom_offset"] = max(
        40,
        min(
            600,
            _as_int(data.get("bottom_offset"), int(defaults["bottom_offset"])),
        ),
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
            "fps": FPS,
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
