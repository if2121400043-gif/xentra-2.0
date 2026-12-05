"""Text cleaning helpers, especially for Azure Speech input."""

from __future__ import annotations

import re
import unicodedata

from ..schemas import word_count

_SOFT_HYPHEN = "\u00ad"
_MARKDOWN_NOISE = re.compile(r"[*_`#>\[\]{}]")
_WHITESPACE = re.compile(r"\s+")
_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")


def strip_markup(text: str) -> str:
    """Remove lightweight markdown/HTML-ish noise from model output."""
    text = re.sub(r"<[^>]+>", " ", text)
    text = _MARKDOWN_NOISE.sub("", text)
    return _WHITESPACE.sub(" ", text).strip()


def remove_artificial_hyphens(text: str) -> str:
    """Remove hyphens that make TTS spell a word letter by letter.

    Examples
    --------
    ``"k-a-t-a"`` -> ``"kata"``
    ``"me-nga-lami"`` -> ``"mengalami"``
    ``"anak-anak"`` -> ``"anakanak"`` (still intelligible to Indonesian TTS)
    ``"ke-2"`` -> ``"ke 2"`` (ordinal marker, not a word split)
    """
    text = text.replace(_SOFT_HYPHEN, "")
    text = re.sub(
        r"(?<=[A-Za-zÀ-ÖØ-öø-ÿ])-(?=[A-Za-zÀ-ÖØ-öø-ÿ])",
        "",
        text,
    )
    text = re.sub(r"(?<=[A-Za-zÀ-ÖØ-öø-ÿ])-(?=\d)", " ", text)
    text = re.sub(r"(?<=\d)-(?=[A-Za-zÀ-ÖØ-öø-ÿ])", " ", text)
    return text


def normalize_tts_text(text: str) -> str:
    """Prepare plain Indonesian text for SSML synthesis."""
    text = strip_markup(text)
    text = remove_artificial_hyphens(text)
    text = text.replace("\u2014", ", ").replace("\u2013", " ")
    text = text.replace("\u201c", '"').replace("\u201d", '"')
    text = text.replace("\u2018", "'").replace("\u2019", "'")
    text = re.sub(r"\s+([,.;:!?])", r"\1", text)
    text = _WHITESPACE.sub(" ", text).strip()
    if text and text[-1] not in ".!?":
        text += "."
    return text


def split_sentences(text: str) -> list[str]:
    text = _WHITESPACE.sub(" ", text).strip()
    if not text:
        return []
    return [part.strip() for part in _SENTENCE_SPLIT.split(text) if part.strip()]


def slugify(text: str, fallback: str = "xentra-video") -> str:
    normalized = unicodedata.normalize("NFKD", text)
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_text.lower()).strip("-")
    slug = re.sub(r"-{2,}", "-", slug)
    return slug or fallback


def truncate_words(text: str, max_words: int) -> str:
    if max_words <= 0:
        return ""
    words = text.split()
    if len(words) <= max_words:
        return text
    return " ".join(words[:max_words]).rstrip(".,;:!?") + "…"


def text_word_count(text: str) -> int:
    return word_count(text)


def hashtagize(value: str) -> str:
    cleaned = re.sub(r"[^0-9A-Za-zÀ-ÖØ-öø-ÿ]+", "", value)
    return "#" + cleaned if cleaned else ""
