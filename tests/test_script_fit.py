from __future__ import annotations

from xentra import prompts
from xentra.schemas import (
    MAX_WORDS,
    MIN_WORDS,
    FactCheckItem,
    FactCheckReport,
    ResearchDossier,
    ResearchFact,
    ScriptDraft,
    ScriptScene,
)
from xentra.script_fit import fit_script_word_count, script_word_count


def _research() -> ResearchDossier:
    facts = [
        ResearchFact(
            claim=f"Fakta uji nomor {index} yang cukup panjang.",
            explanation=f"Penjelasan uji nomor {index} yang cukup panjang.",
            source_name="Sumber Uji",
            confidence=0.9,
        )
        for index in range(1, 6)
    ]
    return ResearchDossier(
        topic="Topik uji",
        thesis="Tesis uji yang cukup panjang.",
        surprising_insight="Insight uji yang cukup panjang.",
        facts=facts,
        hook_angles=["Angle satu", "Angle dua", "Angle tiga"],
    )


def _script_with_words(total_words: int, *, split_middle: bool = False) -> ScriptDraft:
    scene_count = 15
    base, extra = divmod(total_words, scene_count)
    scenes: list[ScriptScene] = []
    for index in range(1, scene_count + 1):
        count = base + (1 if index <= extra else 0)
        if split_middle and 1 < index < scene_count and count >= 4:
            first = count // 2
            second = count - first
            narration = (
                " ".join(["kata"] * first)
                + ". "
                + " ".join(["kata"] * second)
                + "."
            )
        else:
            narration = " ".join(["kata"] * count)
            narration += "?" if index == scene_count else "."
        scenes.append(ScriptScene(index=index, narration=narration))

    return ScriptDraft(
        title="Judul Naskah Uji",
        hook="Hook pembuka yang cukup panjang.",
        scenes=scenes,
        closing_question="Apa pendapatmu tentang hal ini?",
    )


def test_script_draft_allows_a_short_draft() -> None:
    script = _script_with_words(220)
    assert script_word_count(script) == 220


def test_fit_script_word_count_does_not_inject_generic_filler() -> None:
    script = _script_with_words(220)
    fitted = fit_script_word_count(script)

    assert fitted is script
    assert script_word_count(fitted) == 220


def test_fit_script_word_count_trims_long_draft() -> None:
    script = _script_with_words(290, split_middle=True)
    fitted = fit_script_word_count(script)

    assert MIN_WORDS <= script_word_count(fitted) <= MAX_WORDS
    assert len(fitted.scenes) == len(script.scenes)
    assert fitted.scenes[-1].narration.endswith("?")


def test_fit_script_word_count_keeps_valid_draft() -> None:
    script = _script_with_words(248)
    assert fit_script_word_count(script) is script


def test_factcheck_revision_payload_includes_word_constraints() -> None:
    script = _script_with_words(220)
    report = FactCheckReport(
        approved=False,
        items=[
            FactCheckItem(
                claim="Klaim uji yang perlu diperbaiki.",
                verdict="unsupported",
                note="Ganti dengan fakta yang didukung riset.",
            )
        ],
        risk_flags=["Konteks tambahan diperlukan."],
    )

    payload = prompts.factcheck_revision_input(script, report, _research())

    constraints = payload["constraints"]
    assert constraints["scene_count"] == len(script.scenes)
    assert constraints["current_word_count"] == 220
    assert constraints["word_count_range"] == [MIN_WORDS, MAX_WORDS]
    assert payload["must_fix"][0]["claim"] == "Klaim uji yang perlu diperbaiki."
    assert payload["must_fix"][0]["verdict"] == "unsupported"
    assert payload["must_fix"][0]["corrected_text"] == ""
    assert payload["risk_flags_to_address"] == ["Konteks tambahan diperlukan."]
    assert len(payload["research_facts"]) == 5


def test_factcheck_revision_payload_uses_corrected_claims_fallback() -> None:
    script = _script_with_words(220)
    report = FactCheckReport(
        approved=False,
        items=[
            FactCheckItem(
                claim="Klaim uji yang perlu diperbaiki.",
                verdict="corrected",
            )
        ],
        corrected_claims=["Kalimat pengganti yang benar."],
    )

    payload = prompts.factcheck_revision_input(script, report, _research())

    assert payload["must_fix"][0]["corrected_text"] == "Kalimat pengganti yang benar."


def test_script_revision_payload_includes_word_count() -> None:
    script = _script_with_words(220)
    payload = prompts.script_revision_input(script, "test feedback")
    assert payload["current_word_count"] == 220
    assert payload["word_count_range"] == [MIN_WORDS, MAX_WORDS]
    assert "word_count" in payload["previous_script"]["scenes"][0]


def test_expand_from_research_reaches_min_words() -> None:
    from xentra.pipeline import Pipeline

    script = _script_with_words(210)
    expanded = Pipeline._expand_from_research(script, _research())
    assert script_word_count(expanded) >= MIN_WORDS
