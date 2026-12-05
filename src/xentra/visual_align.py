"""Keep every scene visual tied to the narration it illustrates.

The visual designer is allowed to make the frame beautiful, but not to invent a
different scene. This module provides a deterministic check that the model's
own visual contract points back to the exact narration it is supposed to show.
"""

from __future__ import annotations

import re

from .schemas import DioramaPropKind, ScriptDraft, TopicObject, VisualDesignPlan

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


def _contains_sequence(haystack: list[str], needle: list[str]) -> bool:
    if not needle:
        return False
    width = len(needle)
    return any(
        haystack[index : index + width] == needle
        for index in range(len(haystack) - width + 1)
    )


_TOKEN_PATTERN = re.compile(r"[A-Za-z0-9]+")


def _best_anchor(narration: str, reference: str, used: set[str]) -> str:
    """Return the most relevant verbatim 3-16 word slice of ``narration``.

    This is a safety net for anchors that were paraphrased or omitted. It only
    changes the quote, never the visual description, so the model still has to
    describe props and action that match the narration.
    """

    matches = list(_TOKEN_PATTERN.finditer(narration))
    if not matches:
        return ""
    tokens = [match.group(0).lower() for match in matches]
    reference_content = _content_tokens(reference)
    best: tuple[tuple[int, int, int, int], int, int] | None = None

    for width in range(3, min(16, len(tokens)) + 1):
        for start in range(len(tokens) - width + 1):
            window = tokens[start : start + width]
            key = " ".join(window)
            if key in used:
                continue
            content = {token for token in window if len(token) >= 3 and token not in _STOPWORDS}
            score = (
                len(content & reference_content),
                -abs(width - 9),
                len(content),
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
        if not anchor_is_valid and script_scene is not None:
            replacement = _best_anchor(
                script_scene.narration,
                f"{scene.context_anchor} {scene.literal_visual}",
                used,
            )
            if replacement:
                scene = scene.model_copy(update={"context_anchor": replacement})
                anchor_tokens = _tokens(replacement)
                key = " ".join(anchor_tokens)
        if key:
            used.add(key)
        repaired_scenes.append(scene)

    return visual.model_copy(update={"scenes": repaired_scenes})


def _topic_tokens(
    topic_objects: dict[str, TopicObject], object_id: str
) -> set[str]:
    topic = topic_objects.get(object_id)
    if topic is None:
        return set()
    return _content_tokens(f"{topic.label} {topic.description}")


def visual_context_issues(
    visual: VisualDesignPlan,
    script: ScriptDraft,
) -> list[str]:
    """Return human-readable reasons a visual plan drifted from the script.

    The checks are intentionally literal. An anchor must be a verbatim slice of
    the scene narration, and the literal visual must reuse its concrete
    subject/action and mention the scene's custom topic object. This catches the
    common failure where every scene gets the same generic diorama regardless of
    what the narration is actually explaining.
    """

    issues: list[str] = []
    script_by_index = {scene.index: scene for scene in script.scenes}
    visual_indices = {scene.index for scene in visual.scenes}
    for missing_index in sorted(set(script_by_index) - visual_indices):
        issues.append(
            f"scene {missing_index}: visual plan is missing a scene for this narration"
        )

    topic_by_id = {topic.id: topic for topic in visual.topic_objects}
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

        custom_ids = [
            prop.object_id
            for prop in scene.diorama_props
            if prop.kind is DioramaPropKind.CUSTOM
        ]
        topic_content: set[str] = set()
        for object_id in custom_ids:
            topic_content |= _topic_tokens(topic_by_id, object_id)

        # Matching only the topic name is not enough. If the anchor contains a
        # concrete action, place, or object beyond the topic itself, the visual
        # description must reuse at least one of those concrete words.
        focus_content = anchor_content - topic_content
        if not literal_content:
            issues.append(
                f"scene {scene.index}: literal_visual must name a concrete "
                "subject, action, or place"
            )
        elif focus_content and not (focus_content & literal_content):
            issues.append(
                f"scene {scene.index}: literal_visual does not reuse the "
                "concrete action or place from context_anchor"
            )
        elif anchor_content and not (anchor_content & literal_content):
            issues.append(
                f"scene {scene.index}: literal_visual does not reuse the "
                "concrete subject from context_anchor"
            )

        if topic_content and literal_content and not (topic_content & literal_content):
            issues.append(
                f"scene {scene.index}: literal_visual does not mention the "
                "custom topic object it puts on screen"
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
