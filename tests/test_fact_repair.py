from __future__ import annotations

from xentra.fact_repair import apply_factcheck_corrections
from xentra.schemas import (
    FactCheckItem,
    FactCheckReport,
    ScriptDraft,
    ScriptScene,
    word_count,
)


def _script() -> ScriptDraft:
    scenes: list[ScriptScene] = []
    for index in range(1, 16):
        if index == 3:
            narration = (
                "Komodo adalah kadal terbesar di dunia dengan panjang tubuh "
                "biasanya dua sampai tiga meter dan berat mencapai tujuh puluh "
                "kilogram. Fakta ini sering dibahas dalam penelitian."
            )
        elif index == 15:
            narration = (
                "Setelah memahami semua fakta ini, bagaimana pendapatmu tentang "
                "komodo dan cara alam bekerja? Tulis jawabanmu di kolom komentar "
                "agar kita bisa berdiskusi bersama."
            )
        else:
            narration = " ".join(
                ["fakta"] * 18
            ) + " yang menjelaskan topik ini dengan cukup lengkap dan jelas."
        scenes.append(ScriptScene(index=index, narration=narration))
    return ScriptDraft(
        title="Fakta Gila Komodo",
        hook="Komodo punya kemampuan yang jarang diketahui banyak orang.",
        scenes=scenes,
        closing_question="Apa pendapatmu tentang komodo?",
    )


def test_apply_correction_uses_scene_index() -> None:
    script = _script()
    report = FactCheckReport(
        approved=False,
        items=[
            FactCheckItem(
                claim=(
                    "Komodo adalah kadal terbesar di dunia dengan panjang tubuh "
                    "biasanya dua sampai tiga meter dan berat mencapai tujuh puluh "
                    "kilogram."
                ),
                verdict="corrected",
                scene_index=3,
                corrected_text=(
                    "Komodo adalah kadal terbesar dengan panjang dua sampai tiga "
                    "meter dan berat sekitar tujuh puluh kilogram."
                ),
            )
        ],
    )

    result = apply_factcheck_corrections(script, report)

    assert result.applied == 1
    assert result.skipped == 0
    assert "berat sekitar tujuh puluh kilogram" in result.script.scenes[2].narration
    assert result.script.scenes[0] == script.scenes[0]
    assert len(result.script.scenes) == len(script.scenes)


def test_apply_correction_fuzzy_matches_without_scene_index() -> None:
    script = _script()
    report = FactCheckReport(
        approved=False,
        items=[
            FactCheckItem(
                claim="kadal terbesar panjang dua sampai tiga meter berat tujuh puluh kilogram",
                verdict="corrected",
                corrected_text=(
                    "Komodo adalah kadal terbesar dengan panjang dua sampai tiga "
                    "meter dan berat sekitar tujuh puluh kilogram."
                ),
            )
        ],
    )

    result = apply_factcheck_corrections(script, report)

    assert result.applied == 1
    assert "berat sekitar tujuh puluh kilogram" in result.script.scenes[2].narration


def test_apply_correction_skips_unmatched_claim() -> None:
    script = _script()
    report = FactCheckReport(
        approved=False,
        items=[
            FactCheckItem(
                claim="Klaim yang sama sekali tidak ada di naskah.",
                verdict="corrected",
                corrected_text="Kalimat pengganti yang tidak akan dipakai.",
            )
        ],
    )

    result = apply_factcheck_corrections(script, report)

    assert result.applied == 0
    assert result.skipped == 1
    assert result.script == script


def test_apply_correction_skips_missing_corrected_text() -> None:
    script = _script()
    report = FactCheckReport(
        approved=False,
        items=[
            FactCheckItem(
                claim="Klaim yang perlu diperbaiki.",
                verdict="corrected",
            )
        ],
    )

    result = apply_factcheck_corrections(script, report)

    assert result.applied == 0
    assert result.skipped == 1


def test_correction_does_not_change_word_count_drastically() -> None:
    script = _script()
    before = sum(word_count(scene.narration) for scene in script.scenes)
    report = FactCheckReport(
        approved=False,
        items=[
            FactCheckItem(
                claim="Fakta ini sering dibahas dalam penelitian.",
                verdict="needs_context",
                scene_index=3,
                corrected_text="Fakta ini sering dibahas dalam penelitian terbaru.",
            )
        ],
    )

    result = apply_factcheck_corrections(script, report)

    after = sum(word_count(scene.narration) for scene in result.script.scenes)
    assert result.applied == 1
    assert after == before + 1


def test_apply_correction_matches_even_when_claim_includes_commentary() -> None:
    script = _script()
    report = FactCheckReport(
        approved=False,
        items=[
            FactCheckItem(
                claim=(
                    "Komodo adalah kadal terbesar di dunia dengan panjang tubuh "
                    "biasanya dua sampai tiga meter dan berat mencapai tujuh puluh "
                    "kilogram. Namun, riset yang tersedia tidak menyebutkan angka "
                    "pasti untuk semua individu di alam liar sehingga perlu dikoreksi."
                ),
                verdict="unsupported",
                corrected_text=(
                    "Komodo merupakan kadal terbesar di dunia dengan panjang "
                    "rata-rata dua hingga tiga meter."
                ),
            )
        ],
    )

    result = apply_factcheck_corrections(script, report)

    assert result.applied == 1
    assert "panjang rata-rata dua hingga tiga meter" in result.script.scenes[2].narration
