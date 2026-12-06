"""Deterministic word-count trimming for AI-facing script drafts.

Generic filler padding sentences (``PAD_SENTENCES``) have been removed so
technical educational scripts are never interrupted by cliché filler lines.
Short drafts are expanded by the scriptwriter using research facts, while
overly long drafts can still have trailing sentences cleanly trimmed.

``ProductionBundle`` enforces the strict 230-265 word contract.
"""

from __future__ import annotations

import re

from .schemas import MAX_WORDS, ScriptDraft, word_count

_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")


def script_word_count(script: ScriptDraft) -> int:
    return sum(word_count(scene.narration) for scene in script.scenes)


def trim_script_to_max_words(script: ScriptDraft) -> ScriptDraft:
    """Remove whole sentences from middle scenes until the draft fits."""
    words = script_word_count(script)
    if words <= MAX_WORDS:
        return script

    scenes = list(script.scenes)
    order = sorted(
        range(1, len(scenes) - 1),
        key=lambda index: word_count(scenes[index].narration),
        reverse=True,
    )
    if not order:
        order = list(range(len(scenes)))

    for index in order:
        if words <= MAX_WORDS:
            break
        parts = _SENTENCE_SPLIT.split(scenes[index].narration.strip())
        while len(parts) > 1 and words > MAX_WORDS:
            parts.pop()
            scenes[index] = scenes[index].model_copy(
                update={"narration": " ".join(parts).strip()}
            )
            words = sum(word_count(scene.narration) for scene in scenes)

    return script.model_copy(update={"scenes": scenes})


def fit_script_word_count(script: ScriptDraft) -> ScriptDraft:
    """Trim an overlong draft without adding generic filler sentences."""
    if script_word_count(script) > MAX_WORDS:
        return trim_script_to_max_words(script)
    return script
