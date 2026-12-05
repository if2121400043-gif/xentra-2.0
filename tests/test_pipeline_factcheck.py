from __future__ import annotations

from pathlib import Path

from xentra.pipeline import Pipeline
from xentra.schemas import (
    FactCheckItem,
    FactCheckReport,
    ResearchDossier,
    ResearchFact,
    ScriptDraft,
    ScriptScene,
)


def _research() -> ResearchDossier:
    return ResearchDossier(
        topic="Topik uji",
        thesis="Tesis uji yang cukup panjang.",
        surprising_insight="Insight uji yang cukup panjang.",
        facts=[
            ResearchFact(
                claim=f"Fakta uji nomor {index} yang cukup panjang.",
                explanation=f"Penjelasan uji nomor {index} yang cukup panjang.",
                confidence=0.9,
            )
            for index in range(1, 6)
        ],
        hook_angles=["Angle satu", "Angle dua", "Angle tiga"],
    )


def _script() -> ScriptDraft:
    scenes: list[ScriptScene] = []
    for index in range(1, 16):
        if index == 3:
            narration = (
                "Komodo adalah kadal terbesar dengan berat tujuh puluh kilogram. "
                "Fakta ini sering dibahas dalam penelitian."
            )
        elif index == 15:
            narration = (
                "Bagaimana pendapatmu tentang komodo dan cara alam bekerja? "
                "Tulis jawabanmu di kolom komentar."
            )
        else:
            narration = " ".join(
                ["fakta"] * 18
            ) + " yang menjelaskan topik ini dengan cukup lengkap."
        scenes.append(ScriptScene(index=index, narration=narration))
    return ScriptDraft(
        title="Fakta Gila Komodo",
        hook="Komodo punya kemampuan yang jarang diketahui banyak orang.",
        scenes=scenes,
        closing_question="Apa pendapatmu tentang komodo?",
    )


def test_resolve_factcheck_applies_corrected_text(tmp_path: Path) -> None:
    pipeline = Pipeline.__new__(Pipeline)
    pipeline._system_prompts = {}
    pipeline._ensure_script_words = (  # type: ignore[method-assign]
        lambda run_dir, script, **kwargs: script
    )
    report = FactCheckReport(
        approved=False,
        items=[
            FactCheckItem(
                claim="Komodo adalah kadal terbesar dengan berat tujuh puluh kilogram.",
                verdict="corrected",
                scene_index=3,
                corrected_text=(
                    "Komodo adalah kadal terbesar dengan berat sekitar tujuh puluh "
                    "kilogram."
                ),
            )
        ],
    )
    approved = FactCheckReport(approved=True)
    calls: list[str] = []

    def fake_role(
        run_dir: Path,
        role_key: str,
        payload: object,
        expected_type: type[object],
        artifact_name: str | None = None,
    ) -> FactCheckReport:
        calls.append(role_key)
        return approved

    pipeline._role = fake_role  # type: ignore[method-assign]

    result = pipeline._resolve_factcheck(
        tmp_path, _script(), _research(), report
    )

    assert "sekitar tujuh puluh kilogram" in result.scenes[2].narration
    assert calls == ["factchecker"]


def test_resolve_factcheck_accepts_nuance_after_max_revisions(
    tmp_path: Path,
) -> None:
    pipeline = Pipeline.__new__(Pipeline)
    pipeline._system_prompts = {}
    pipeline._ensure_script_words = (  # type: ignore[method-assign]
        lambda run_dir, script, **kwargs: script
    )
    script = _script()
    report = FactCheckReport(
        approved=False,
        items=[
            FactCheckItem(
                claim="Komodo adalah kadal terbesar dengan berat tujuh puluh kilogram.",
                verdict="corrected",
                scene_index=3,
                corrected_text=(
                    "Komodo adalah kadal terbesar dengan berat sekitar tujuh puluh "
                    "kilogram."
                ),
            )
        ],
        risk_flags=["Angka perlu pembulatan yang konsisten."],
    )

    def fake_role(
        run_dir: Path,
        role_key: str,
        payload: object,
        expected_type: type[object],
        artifact_name: str | None = None,
    ) -> ScriptDraft | FactCheckReport:
        if role_key == "factchecker":
            return report
        return script

    pipeline._role = fake_role  # type: ignore[method-assign]

    result = pipeline._resolve_factcheck(tmp_path, script, _research(), report)

    assert "sekitar tujuh puluh kilogram" in result.scenes[2].narration


def test_factcheck_passed_accepts_advisory_risk_flags() -> None:
    report = FactCheckReport(
        approved=False,
        items=[FactCheckItem(claim="Klaim yang sudah benar.", verdict="verified")],
        risk_flags=["Topik sensasional, tetapi fakta didukung riset."],
    )

    assert Pipeline._factcheck_passed(report) is True


def test_factcheck_passed_rejects_unsupported_claim() -> None:
    report = FactCheckReport(
        approved=False,
        items=[FactCheckItem(claim="Klaim tanpa dasar riset.", verdict="unsupported")],
    )

    assert Pipeline._factcheck_passed(report) is False
