"""Keep every scene visual tied to the narration it illustrates.

The visual designer is allowed to make the frame beautiful, but not to invent a
different scene. This module provides a deterministic check that the model's
own visual contract points back to the exact narration it is supposed to show.
"""

from __future__ import annotations

import re
from typing import Any

from .schemas import ScriptDraft, TopicObject, VisualDesignPlan

# Function words are deliberately excluded so the overlap check compares the
# concrete subject/action, not "yang", "dan", or "di".
_STOPWORDS = frozenset(
    {
        "ada",
        "adalah",
        "agar",
        "akan",
        "aku",
        "anda",
        "antara",
        "apa",
        "apakah",
        "atau",
        "bagaimana",
        "bahkan",
        "banyak",
        "bagai",
        "bagi",
        "bahwa",
        "baru",
        "begitu",
        "belum",
        "bisa",
        "bukan",
        "dalam",
        "dan",
        "dapat",
        "dari",
        "daripada",
        "dengan",
        "di",
        "dia",
        "dimana",
        "ini",
        "itu",
        "jadi",
        "jika",
        "juga",
        "kalau",
        "kamu",
        "karena",
        "ke",
        "kembali",
        "kemudian",
        "kepada",
        "ketika",
        "kini",
        "kita",
        "lagi",
        "lalu",
        "lebih",
        "maka",
        "masih",
        "mau",
        "mereka",
        "mungkin",
        "nya",
        "oleh",
        "pada",
        "para",
        "paling",
        "pernah",
        "pun",
        "saat",
        "saja",
        "sangat",
        "saya",
        "sebagai",
        "sebuah",
        "sedang",
        "seekor",
        "seorang",
        "seperti",
        "setelah",
        "sebelum",
        "si",
        "siapa",
        "sudah",
        "supaya",
        "tak",
        "tapi",
        "telah",
        "tentang",
        "terhadap",
        "tidak",
        "untuk",
        "yang",
    }
)


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def _content_tokens(text: str) -> set[str]:
    return {
        token
        for token in _tokens(text)
        if len(token) >= 3 and token not in _STOPWORDS
    }


def _topic_object_tokens(topic: TopicObject) -> set[str]:
    return _content_tokens(f"{topic.label} {topic.description}")


def _topic_vocabulary(visual: VisualDesignPlan) -> set[str]:
    content: set[str] = set()
    for topic in visual.topic_objects:
        content |= _topic_object_tokens(topic)
    return content


def _contains_sequence(haystack: list[str], needle: list[str]) -> bool:
    if not needle:
        return False
    width = len(needle)
    return any(
        haystack[index : index + width] == needle
        for index in range(len(haystack) - width + 1)
    )


_TOKEN_PATTERN = re.compile(r"[A-Za-z0-9]+")
_TRAILING_BAD = frozenset(
    {
        "agar",
        "akan",
        "atau",
        "bagi",
        "bahwa",
        "bisa",
        "dalam",
        "dan",
        "dari",
        "dengan",
        "di",
        "hingga",
        "ini",
        "itu",
        "jika",
        "juga",
        "kalau",
        "karena",
        "ke",
        "ketika",
        "lalu",
        "lebih",
        "melalui",
        "mulai",
        "oleh",
        "pada",
        "saat",
        "sampai",
        "sebagai",
        "sehingga",
        "sejak",
        "selama",
        "seperti",
        "sudah",
        "supaya",
        "tapi",
        "telah",
        "terus",
        "tetapi",
        "tidak",
        "untuk",
        "yang",
    }
)


def _focus_required_count(focus_content: set[str]) -> int:
    """Short anchors need one matching word; richer anchors need two."""

    return 1 if len(focus_content) <= 5 else 2


def _anchor_gate_state(
    anchor: str,
    literal: str,
    topic_vocabulary: set[str],
) -> tuple[int, int, set[str], set[str]]:
    anchor_content = _content_tokens(anchor)
    literal_content = _content_tokens(literal)
    focus_content = (anchor_content - topic_vocabulary) or anchor_content
    required = _focus_required_count(focus_content)
    shared = len(focus_content & literal_content)
    return required, shared, focus_content, literal_content


def _best_anchor(
    narration: str,
    reference: str,
    used: set[str],
    topic_content: set[str],
) -> str:
    """Return the most specific verbatim 3-16 word slice of ``narration``.

    This is a safety net for anchors that were paraphrased or omitted. It only
    changes the quote, never the visual description, so the model still has to
    describe props and action that match the narration.
    """

    matches = list(_TOKEN_PATTERN.finditer(narration))
    if not matches:
        return ""
    tokens = [match.group(0).lower() for match in matches]
    reference_content = _content_tokens(reference)
    best: tuple[tuple[int, int, int, int, int, int], int, int] | None = None

    for width in range(3, min(16, len(tokens)) + 1):
        for start in range(len(tokens) - width + 1):
            window = tokens[start : start + width]
            key = " ".join(window)
            if key in used:
                continue
            end = start + width - 1
            content = {
                token
                for token in window
                if len(token) >= 3 and token not in _STOPWORDS
            }
            focus = (content - topic_content) or content
            required = _focus_required_count(focus)
            shared = len(focus & reference_content)
            missing = max(0, required - shared)
            score = (
                1 if shared >= required else 0,
                -missing,
                1 if tokens[end] not in _TRAILING_BAD else 0,
                -abs(width - 9),
                len(focus),
                shared,
                -start,
            )
            if best is None or score > best[0]:
                best = (score, start, start + width)
    if best is None:
        return ""
    _, start, end = best
    return narration[matches[start].start() : matches[end - 1].end()]


def repair_context_anchors(visual: VisualDesignPlan, script: ScriptDraft) -> VisualDesignPlan:
    """Replace missing, paraphrased, or duplicate anchors with verbatim slices."""

    script_by_index = {scene.index: scene for scene in script.scenes}
    topic_vocabulary = _topic_vocabulary(visual)
    used: set[str] = set()
    repaired_scenes = []

    for scene in visual.scenes:
        script_scene = script_by_index.get(scene.index)
        anchor_tokens = _tokens(scene.context_anchor)
        narration_tokens = _tokens(script_scene.narration) if script_scene else []
        key = " ".join(anchor_tokens)
        anchor_is_valid = (
            script_scene is not None
            and 3 <= len(anchor_tokens) <= 16
            and _contains_sequence(narration_tokens, anchor_tokens)
            and key not in used
        )
        if anchor_is_valid:
            required, shared, _, _ = _anchor_gate_state(
                scene.context_anchor,
                scene.literal_visual,
                topic_vocabulary,
            )
            # Keep a valid anchor that already satisfies the visual gate. Only
            # look for a different quote when the literal cannot reuse it.
            needs_replacement = shared < required
        else:
            needs_replacement = True

        if needs_replacement and script_scene is not None:
            replacement = _best_anchor(
                script_scene.narration,
                scene.literal_visual or scene.context_anchor,
                used,
                topic_vocabulary,
            )
            if replacement:
                current_missing = max(0, required - shared) if anchor_is_valid else 99
                if anchor_is_valid:
                    rep_required, rep_shared, _, _ = _anchor_gate_state(
                        replacement,
                        scene.literal_visual,
                        topic_vocabulary,
                    )
                    rep_missing = max(0, rep_required - rep_shared)
                    improves = (
                        rep_missing < current_missing
                        or (
                            rep_missing == current_missing
                            and rep_shared > shared
                        )
                    )
                else:
                    improves = True
                if improves:
                    scene = scene.model_copy(update={"context_anchor": replacement})
                    anchor_tokens = _tokens(replacement)
                    key = " ".join(anchor_tokens)
        if key:
            used.add(key)
        repaired_scenes.append(scene)

    return visual.model_copy(update={"scenes": repaired_scenes})


def repair_visual_grounding(
    visual: VisualDesignPlan, script: ScriptDraft
) -> VisualDesignPlan:
    """Deterministically attach missing verbatim focus/prop cues on valid scenes.

    Avoids spending redundant full-plan LLM repair calls when Nadia already
    wrote a substantive visual description (>=5 words) that simply paraphrased
    a keyword or omitted a topic-prop label.
    """

    topic_by_id = {obj.id: obj for obj in visual.topic_objects}
    topic_vocabulary = _topic_vocabulary(visual)
    script_by_index = {scene.index: scene for scene in script.scenes}
    updated_scenes = []

    for scene in visual.scenes:
        if scene.index not in script_by_index:
            updated_scenes.append(scene)
            continue

        literal_tokens = _tokens(scene.literal_visual)
        anchor_tokens = _tokens(scene.context_anchor)
        # Only patch scenes that already have a real description and valid anchor
        if len(literal_tokens) < 5 or literal_tokens == anchor_tokens:
            updated_scenes.append(scene)
            continue

        required, shared, focus_content, literal_content = _anchor_gate_state(
            scene.context_anchor,
            scene.literal_visual,
            topic_vocabulary,
        )
        additions: list[str] = []

        missing_focus = max(0, required - shared)
        if missing_focus > 0 and focus_content:
            candidates = sorted(focus_content - literal_content)
            additions.extend(candidates[:missing_focus])

        custom_ids = [prop.object_id for prop in scene.illustration_props]
        topic_content: set[str] = set()
        prop_labels: list[str] = []
        for object_id in custom_ids:
            topic = topic_by_id.get(object_id)
            if topic is not None:
                topic_content |= _topic_object_tokens(topic)
                if topic.label:
                    prop_labels.append(topic.label)

        if (
            topic_content
            and literal_content
            and not (topic_content & literal_content)
            and prop_labels
        ):
            additions.append(prop_labels[0])

        if additions:
            suffix = ", ".join(additions)
            base = scene.literal_visual.rstrip().rstrip(".")
            merged = f"{base} ({suffix})."
            if len(merged) > 300:
                merged = f"{base[: max(20, 296 - len(suffix))].rstrip()} ({suffix})."
            scene = scene.model_copy(update={"literal_visual": merged[:300]})

        updated_scenes.append(scene)

    return visual.model_copy(update={"scenes": updated_scenes})


def _topic_tokens(
    topic_objects: dict[str, TopicObject], object_id: str
) -> set[str]:
    topic = topic_objects.get(object_id)
    if topic is None:
        return set()
    return _topic_object_tokens(topic)


def visual_scene_repair_targets(
    visual: VisualDesignPlan,
    script: ScriptDraft,
    issues: list[str],
) -> list[dict[str, Any]]:
    """Build a compact, word-level repair brief for the visual designer."""

    failing_indices = {
        int(match.group(1))
        for issue in issues
        if (match := re.match(r"scene (\d+):", issue))
    }
    if not failing_indices:
        return []

    script_by_index = {scene.index: scene for scene in script.scenes}
    topic_by_id = {topic.id: topic for topic in visual.topic_objects}
    topic_vocabulary = _topic_vocabulary(visual)
    targets: list[dict[str, Any]] = []

    for scene in visual.scenes:
        if scene.index not in failing_indices:
            continue
        script_scene = script_by_index.get(scene.index)
        anchor_content = _content_tokens(scene.context_anchor)
        literal_content = _content_tokens(scene.literal_visual)
        custom_ids = [prop.object_id for prop in scene.illustration_props]
        topic_content: set[str] = set()
        for object_id in custom_ids:
            topic_content |= _topic_tokens(topic_by_id, object_id)
        focus_content = (anchor_content - topic_vocabulary) or anchor_content
        required_total = _focus_required_count(focus_content)
        shared = len(focus_content & literal_content)
        targets.append(
            {
                "index": scene.index,
                "narration": script_scene.narration if script_scene else "",
                "context_anchor": scene.context_anchor,
                "literal_visual": scene.literal_visual,
                "required_words": sorted(focus_content - literal_content)[:8],
                "required_count": max(0, required_total - shared),
                "topic_labels": [
                    topic_by_id[object_id].label
                    for object_id in custom_ids
                    if object_id in topic_by_id
                ],
                "layout_mode": scene.layout_mode.value,
                "motion_beat": scene.motion_beat.value,
                "card_kind": scene.card_kind.value,
                "canvas_tone": scene.canvas_tone.value,
                "motif": scene.motif.value,
                "presenter_pose": scene.presenter_pose.value,
                "prop_mood": scene.prop_mood.value,
                "illustrations": [
                    {
                        "object_id": prop.object_id,
                        "mood": prop.mood.value,
                        "scale": prop.scale,
                        "emphasis": prop.emphasis,
                    }
                    for prop in scene.illustration_props
                ],
            }
        )
    return targets


def visual_context_issues(
    visual: VisualDesignPlan,
    script: ScriptDraft,
) -> list[str]:
    """Return human-readable reasons a visual plan drifted from the script.

    The checks are intentionally literal. An anchor must be a verbatim slice of
    the scene narration, and the literal visual must reuse its concrete
    subject/action and mention the scene's topic illustration. This catches the
    common failure where every scene gets the same generic vector layout
    regardless of what the narration is actually explaining.
    """

    issues: list[str] = []
    script_by_index = {scene.index: scene for scene in script.scenes}
    visual_indices = {scene.index for scene in visual.scenes}
    for missing_index in sorted(set(script_by_index) - visual_indices):
        issues.append(
            f"scene {missing_index}: visual plan is missing a scene for this narration"
        )

    topic_by_id = {topic.id: topic for topic in visual.topic_objects}
    topic_vocabulary = _topic_vocabulary(visual)
    seen_anchors: dict[str, int] = {}
    seen_literals: dict[str, int] = {}

    for scene in visual.scenes:
        script_scene = script_by_index.get(scene.index)
        if script_scene is None:
            issues.append(f"scene {scene.index}: narration is missing")
            continue

        narration_tokens = _tokens(script_scene.narration)
        anchor_tokens = _tokens(scene.context_anchor)
        literal_tokens = _tokens(scene.literal_visual)
        anchor_content = _content_tokens(scene.context_anchor)
        literal_content = _content_tokens(scene.literal_visual)

        if len(anchor_tokens) < 3:
            issues.append(
                f"scene {scene.index}: context_anchor must quote at least "
                "3 words from the narration"
            )
        elif len(anchor_tokens) > 16:
            issues.append(
                f"scene {scene.index}: context_anchor must quote at most "
                "16 words from the narration"
            )
        elif not _contains_sequence(narration_tokens, anchor_tokens):
            issues.append(
                f"scene {scene.index}: context_anchor is not a verbatim "
                "slice of the narration"
            )

        if len(literal_tokens) < 5:
            issues.append(
                f"scene {scene.index}: literal_visual must describe at least "
                "5 words of on-screen subject and action"
            )
        elif literal_tokens == anchor_tokens:
            issues.append(
                f"scene {scene.index}: literal_visual repeats the anchor; it "
                "must describe what is actually visible in the frame"
            )

        if not anchor_content:
            issues.append(
                f"scene {scene.index}: context_anchor must name a concrete "
                "subject, action, or place"
            )

        custom_ids = [prop.object_id for prop in scene.illustration_props]
        topic_content: set[str] = set()
        for object_id in custom_ids:
            topic_content |= _topic_tokens(topic_by_id, object_id)

        # Matching only the topic name is not enough. If the anchor contains a
        # concrete action, place, or object beyond the topic itself, the visual
        # description must reuse those concrete words.
        focus_content = (anchor_content - topic_vocabulary) or anchor_content
        shared_focus = focus_content & literal_content
        required_total = _focus_required_count(focus_content)
        required_missing = max(0, required_total - len(shared_focus))
        if not literal_content:
            issues.append(
                f"scene {scene.index}: literal_visual must name a concrete "
                "subject, action, or place"
            )
        elif focus_content and required_missing:
            required = ", ".join(
                sorted(focus_content - literal_content)[:6]
            )
            issues.append(
                f"scene {scene.index}: literal_visual does not reuse the "
                "concrete action or place from context_anchor; include at "
                f"least {required_missing} of these words verbatim: {required}"
            )
        elif anchor_content and not (anchor_content & literal_content):
            required = ", ".join(sorted(anchor_content - literal_content)[:6])
            issues.append(
                f"scene {scene.index}: literal_visual does not reuse the "
                "concrete subject from context_anchor; include at least one "
                f"of these words verbatim: {required}"
            )

        if topic_content and literal_content and not (topic_content & literal_content):
            issues.append(
                f"scene {scene.index}: literal_visual does not mention the "
                "topic illustration it puts on screen"
            )

        anchor_key = " ".join(anchor_tokens)
        if anchor_key:
            first_anchor = seen_anchors.get(anchor_key)
            if first_anchor is not None:
                issues.append(
                    f"scene {scene.index}: context_anchor duplicates "
                    f"scene {first_anchor}"
                )
            else:
                seen_anchors[anchor_key] = scene.index

        literal_key = " ".join(literal_tokens)
        if literal_key:
            first_literal = seen_literals.get(literal_key)
            if first_literal is not None:
                issues.append(
                    f"scene {scene.index}: literal_visual duplicates "
                    f"scene {first_literal}"
                )
            else:
                seen_literals[literal_key] = scene.index

    return issues
