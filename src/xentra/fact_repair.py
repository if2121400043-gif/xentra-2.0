"""Deterministic application of fact-check corrections.

The scriptwriter is good at prose but unreliable at copying exact numbers. When
Sinta supplies a complete replacement sentence, applying it directly is both
faster and safer than asking Bima to paraphrase the correction again.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from pydantic import ValidationError

from .schemas import FactCheckReport, ScriptDraft, ScriptScene

_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")
_TOKEN_RE = re.compile(r"[0-9A-Za-zÀ-ÖØ-öø-ÿ]+")
_SENTENCE_END = (".", "!", "?")

# Function words only. Domain words and numbers stay so they can anchor a match.
_STOPWORDS = {
    "ada",
    "adalah",
    "agar",
    "akan",
    "antara",
    "atau",
    "bagi",
    "bahwa",
    "banyak",
    "bisa",
    "dalam",
    "dan",
    "dari",
    "dengan",
    "di",
    "dia",
    "hanya",
    "hingga",
    "ia",
    "ini",
    "itu",
    "jadi",
    "jika",
    "juga",
    "kah",
    "kalau",
    "kamu",
    "kami",
    "karena",
    "ke",
    "kita",
    "lah",
    "lebih",
    "masih",
    "mereka",
    "merupakan",
    "nya",
    "oleh",
    "pada",
    "para",
    "per",
    "pun",
    "sampai",
    "sangat",
    "saat",
    "sebagai",
    "sebuah",
    "sedang",
    "seorang",
    "setelah",
    "setiap",
    "sudah",
    "supaya",
    "tapi",
    "telah",
    "tidak",
    "untuk",
    "yang",
}


@dataclass(frozen=True, slots=True)
class FactRepairResult:
    script: ScriptDraft
    applied: int
    skipped: int


def _tokens(text: str) -> set[str]:
    return {
        token
        for token in _TOKEN_RE.findall(text.lower())
        if token not in _STOPWORDS
    }


def _sentences(narration: str) -> list[str]:
    return [
        sentence.strip()
        for sentence in _SENTENCE_SPLIT.split(narration.strip())
        if sentence.strip()
    ]


def _overlap(claim_tokens: set[str], sentence: str) -> float:
    if not claim_tokens:
        return 0.0
    sentence_tokens = _tokens(sentence)
    if not sentence_tokens:
        return 0.0
    shared = len(claim_tokens & sentence_tokens)
    recall_claim = shared / len(claim_tokens)
    # If the reviewer appended commentary inside `claim`, check how much of the
    # script sentence itself is covered by `claim` (requiring >= 3 shared tokens).
    recall_sentence = (
        shared / len(sentence_tokens) if shared >= 3 else 0.0
    )
    return max(recall_claim, recall_sentence)


def _best_sentence(narration: str, claim: str) -> str | None:
    claim_tokens = _tokens(claim)
    best_score = 0.0
    best: str | None = None
    for sentence in _sentences(narration):
        score = _overlap(claim_tokens, sentence)
        if score > best_score:
            best_score = score
            best = sentence
    return best if best_score >= 0.45 else None


def _best_scene(
    scenes: list[ScriptScene], claim: str
) -> tuple[int, str] | None:
    claim_tokens = _tokens(claim)
    best_score = 0.0
    best: tuple[int, str] | None = None
    for index, scene in enumerate(scenes):
        for sentence in _sentences(scene.narration):
            score = _overlap(claim_tokens, sentence)
            if score > best_score:
                best_score = score
                best = (index, sentence)
    return best if best_score >= 0.45 else None


def _ensure_sentence_end(text: str) -> str:
    stripped = text.strip()
    if stripped.endswith(_SENTENCE_END):
        return stripped
    return f"{stripped}."


def apply_factcheck_corrections(
    script: ScriptDraft, report: FactCheckReport
) -> FactRepairResult:
    """Replace flagged sentences with Sinta's complete corrected sentences."""
    scenes = list(script.scenes)
    applied = 0
    skipped = 0

    for item in report.blocking_items:
        replacement = item.corrected_text.strip()
        if not replacement:
            skipped += 1
            continue

        target: tuple[int, str] | None = None
        if item.scene_index is not None and 1 <= item.scene_index <= len(scenes):
            scene_index = item.scene_index - 1
            sentence = _best_sentence(scenes[scene_index].narration, item.claim)
            if sentence is not None:
                target = (scene_index, sentence)
        if target is None:
            target = _best_scene(scenes, item.claim)
        if target is None:
            skipped += 1
            continue

        scene_index, sentence = target
        narration = scenes[scene_index].narration
        replacement_sentence = _ensure_sentence_end(replacement)
        new_narration = narration.replace(sentence, replacement_sentence, 1)
        if new_narration == narration:
            skipped += 1
            continue

        candidate_scenes = list(scenes)
        candidate_scenes[scene_index] = scenes[scene_index].model_copy(
            update={"narration": new_narration.strip()}
        )
        candidate = script.model_copy(update={"scenes": candidate_scenes})
        try:
            ScriptDraft.model_validate(candidate.model_dump())
        except ValidationError:
            skipped += 1
            continue

        scenes = candidate_scenes
        applied += 1

    return FactRepairResult(
        script=script.model_copy(update={"scenes": scenes}),
        applied=applied,
        skipped=skipped,
    )
