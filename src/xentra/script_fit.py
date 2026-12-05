"""Deterministic word-count fitting for AI-facing script drafts.

The scriptwriter is asked to hit 280-310 words, but a fact-check revision can
legitimately shorten the draft. Hard-failing the role at 271 words wastes the
whole run, so the pipeline fits the draft before TTS:

* short drafts get neutral transition sentences (no new factual claims),
* long drafts lose whole sentences from middle scenes.

``ProductionBundle`` still enforces the strict 280-310 word contract.
"""

from __future__ import annotations

import re

from .schemas import MAX_WORDS, MIN_WORDS, ScriptDraft, word_count

# Neutral, non-factual transitions. Each is 9-11 words so adding one to a
# 271-word draft lands safely inside the 280-310 window.
_PAD_SENTENCES: tuple[str, ...] = (
    "Itu sebabnya fakta ini penting untuk kita pahami bersama.",
    "Yang menarik, hal ini masih sering terlewat dari perhatian kita.",
    "Dengan memahami ini, kita bisa melihatnya dari sudut pandang yang berbeda.",
    "Fakta ini menunjukkan betapa kompleksnya dunia yang kita tinggali.",
    "Semoga informasi ini membuat kita lebih sadar dan ingin tahu.",
    "Mari kita lihat bagaimana hal ini bekerja dalam kehidupan sehari-hari.",
    "Ini adalah pengingat bahwa alam selalu punya cara yang mengejutkan.",
    "Pemahaman ini membantu kita menghargai proses yang terjadi di alam.",
)

_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")


def script_word_count(script: ScriptDraft) -> int:
    return sum(word_count(scene.narration) for scene in script.scenes)


def _append_sentence(narration: str, sentence: str) -> str:
    base = narration.strip()
    separator = " " if base.endswith((".", "!", "?")) else ". "
    return f"{base}{separator}{sentence}"


def pad_script_to_min_words(script: ScriptDraft) -> ScriptDraft:
    """Add neutral transitions until the draft reaches ``MIN_WORDS``."""
    words = script_word_count(script)
    if words >= MIN_WORDS:
        return script

    scenes = list(script.scenes)
    # Prefer middle scenes so the hook and the closing question stay intact.
    candidates = sorted(
        range(1, len(scenes) - 1),
        key=lambda index: word_count(scenes[index].narration),
    )
    if not candidates:
        candidates = list(range(len(scenes)))

    step = 0
    while words < MIN_WORDS and step < 40:
        index = candidates[step % len(candidates)]
        sentence = _PAD_SENTENCES[step % len(_PAD_SENTENCES)]
        scenes[index] = scenes[index].model_copy(
            update={
                "narration": _append_sentence(scenes[index].narration, sentence)
            }
        )
        words = sum(word_count(scene.narration) for scene in scenes)
        step += 1

    return script.model_copy(update={"scenes": scenes})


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
    """Pad a short draft or trim a long draft without changing scene count."""
    if script_word_count(script) < MIN_WORDS:
        return pad_script_to_min_words(script)
    if script_word_count(script) > MAX_WORDS:
        return trim_script_to_max_words(script)
    return script
