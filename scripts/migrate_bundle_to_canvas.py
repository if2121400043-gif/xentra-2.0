"""Migrate an earlier 3D/canvas production bundle to the Flat 2D Editorial schema.

Usage:
    python scripts/migrate_bundle_to_canvas.py input.json output.json
"""

from __future__ import annotations

import argparse
import copy
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from xentra.normalizer import _CANVAS_DEFAULTS, normalize_bundle  # noqa: PLC2701
from xentra.schemas import (
    ContextPropKind,
    LayoutConfig,
    SceneTemplate,
    SubtitleStyle,
    Theme,
    coerce_prop_kind,
)
from xentra.utils import write_json

TONES = ["paper", "cream", "mint", "sky", "sand", "blush", "sage"]

_OBJECT_ID_TO_PROP: dict[str, str] = {
    "bitcoin": "coin_ledger",
    "coin": "coin_ledger",
    "money": "coin_ledger",
    "ledger": "document_receipt",
    "node": "network_nodes",
    "network": "network_nodes",
    "blockchain": "network_nodes",
    "mining": "server_rack",
    "rig": "server_rack",
    "computer": "server_rack",
    "wallet": "shield_lock",
    "key": "shield_lock",
    "gold": "scale_balance",
    "bank": "document_receipt",
    "chart": "chart_trend",
    "globe": "globe_earth",
    "world": "globe_earth",
    "bed": "bed_night",
    "brain": "brain_sleep",
    "moon": "bed_night",
    "train": "train_rail",
    "rail": "train_rail",
}


def _infer_prop_kind(object_id: str, label: str) -> str:
    haystack = f"{object_id} {label}".lower()
    for token, kind in _OBJECT_ID_TO_PROP.items():
        if token in haystack:
            return kind
    coerced = coerce_prop_kind(object_id)
    if coerced is not ContextPropKind.CUSTOM:
        return coerced.value
    return ContextPropKind.COIN_LEDGER.value


def _label_from_id(object_id: str) -> str:
    return " ".join(
        part.capitalize() for part in re.split(r"[_\-\s]+", object_id) if part
    )[:80]


def _translate_props(
    canvas_raw: dict[str, Any], template: SceneTemplate
) -> list[dict[str, Any]]:
    raw_items = canvas_raw.get("props") or canvas_raw.get("illustrations") or []
    result: list[dict[str, Any]] = []
    for item in raw_items:
        if not isinstance(item, dict):
            continue
        object_id = str(item.get("object_id") or "topic_prop").strip()
        label = str(item.get("label") or _label_from_id(object_id)).strip()
        prop_kind = str(item.get("prop_kind") or _infer_prop_kind(object_id, label))
        result.append(
            {
                "object_id": object_id,
                "label": label,
                "prop_kind": prop_kind,
                "mood": item.get("mood") or "normal",
                "scale": 1.0,
                "rotation": 0.0,
                "emphasis": bool(item.get("emphasis", True)),
                "layers": [],
            }
        )
    if not result:
        defaults = _CANVAS_DEFAULTS[template]
        result.append(
            {
                "object_id": "topic_prop",
                "label": "Konteks Topik",
                "prop_kind": defaults["prop_kind"],
                "mood": "normal",
                "scale": 1.0,
                "rotation": 0.0,
                "emphasis": True,
                "layers": [],
            }
        )
    return result[:2]


def migrate(raw: dict[str, Any]) -> dict[str, Any]:
    data = copy.deepcopy(raw)
    data["theme"] = Theme().model_dump(mode="json")
    data["layout"] = LayoutConfig().model_dump(mode="json")
    data["subtitle"] = SubtitleStyle().model_dump(mode="json")

    scenes = data.get("scenes") or []
    for index, scene in enumerate(scenes, start=1):
        try:
            template = SceneTemplate(str(scene.get("scene_template")))
        except ValueError:
            template = SceneTemplate.HERO_SPOTLIGHT

        defaults = _CANVAS_DEFAULTS[template]
        old_canvas = scene.get("canvas") if isinstance(scene.get("canvas"), dict) else {}

        # Group every 3-4 scenes under persistent chapter titles
        chapter_group = (index - 1) // 4 + 1
        chapter_title = (
            old_canvas.get("chapter_title")
            or old_canvas.get("chapter_label")
            or scene.get("headline")
            or f"Bagian {chapter_group:02d}"
        )

        # Alternate layout modes dynamically to reflect story flow
        if template == SceneTemplate.HOOK_KINETIC:
            layout_mode = "hero_illustration"
            motion_beat = "highlight_sweep"
            pose = "explaining"
        elif template == SceneTemplate.DISCUSSION_CTA:
            layout_mode = "interactive_cta"
            motion_beat = "enter_reveal"
            pose = "celebrating"
        elif template == SceneTemplate.SPLIT_COMPARE:
            layout_mode = "split_comparison"
            motion_beat = "step_stagger"
            pose = "none"
        elif template == SceneTemplate.PROCESS_FLOW:
            layout_mode = "progressive_diagram"
            motion_beat = "line_draw"
            pose = "explaining"
        elif template == SceneTemplate.CALLOUT_QUOTE:
            layout_mode = "character_reaction"
            motion_beat = "stamp_slam"
            pose = "surprised" if index % 2 == 0 else "pointing"
        elif template == SceneTemplate.DATA_COUNTER:
            layout_mode = "stat_spotlight"
            motion_beat = "count_up"
            pose = "pointing"
        else:
            layout_mode = "stat_spotlight" if index % 2 == 0 else "hero_illustration"
            motion_beat = "step_stagger"
            pose = "confident"

        scene["canvas"] = {
            "tone": TONES[(index - 1) % len(TONES)],
            "layout_mode": layout_mode,
            "motion_beat": old_canvas.get("motion_beat") or motion_beat,
            "chapter_kicker": old_canvas.get("chapter_kicker")
            or old_canvas.get("section_label")
            or f"BAGIAN {chapter_group:02d}",
            "chapter_title": chapter_title,
            "highlight_words": old_canvas.get("highlight_words") or [],
            "presenter_pose": pose,
            "speech_bubble": old_canvas.get("speech_bubble") or "",
            "motif": old_canvas.get("motif") or defaults["motif"],
            "source_note": old_canvas.get("source_note") or "",
            "props": _translate_props(old_canvas, template),
        }

    bundle = normalize_bundle(data)
    return bundle.model_dump(mode="json", by_alias=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    raw = json.loads(args.input.read_text(encoding="utf-8"))
    migrated = migrate(raw)
    write_json(args.output, migrated)
    print(
        f"wrote {args.output} "
        f"scenes={len(migrated['scenes'])} "
        f"frames={migrated['meta']['total_duration_in_frames']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
