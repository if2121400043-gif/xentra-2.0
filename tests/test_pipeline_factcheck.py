from __future__ import annotations

from xentra.pipeline import Pipeline
from xentra.schemas import FactCheckItem, FactCheckReport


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
