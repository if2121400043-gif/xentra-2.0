from __future__ import annotations

import json
from pathlib import Path

import pytest

from xentra.schemas import ProductionBundle

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests" / "fixtures" / "production_bundle_dummy.json"


@pytest.fixture()
def dummy_bundle_raw() -> dict:
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


@pytest.fixture()
def dummy_bundle(dummy_bundle_raw: dict) -> ProductionBundle:
    return ProductionBundle.model_validate(dummy_bundle_raw)
