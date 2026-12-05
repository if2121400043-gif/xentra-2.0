from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pytest
from pydantic import BaseModel

from xentra.config import Settings
from xentra.llm_client import AzureLLMClient, extract_json_object


class Answer(BaseModel):
    ok: bool = True


class FakeNotFound(Exception):
    status_code = 404


class FakeRateLimit(Exception):
    status_code = 429


@dataclass
class _Message:
    content: str


@dataclass
class _Choice:
    message: _Message


@dataclass
class _Usage:
    prompt_tokens: int = 10
    completion_tokens: int = 5
    total_tokens: int = 15


@dataclass
class _Response:
    content: str

    @property
    def choices(self) -> list[_Choice]:
        return [_Choice(message=_Message(content=self.content))]

    @property
    def usage(self) -> _Usage:
        return _Usage()


class _Completions:
    def __init__(self, outcomes: list[object], calls: list[str]) -> None:
        self._outcomes = outcomes
        self._calls = calls

    def create(self, *, model: str, **_: object) -> _Response:
        self._calls.append(model)
        outcome = self._outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return _Response(content=str(outcome))


class _Chat:
    def __init__(self, outcomes: list[object], calls: list[str]) -> None:
        self.completions = _Completions(outcomes, calls)


class FakeClient:
    def __init__(self, outcomes: list[object]) -> None:
        self.calls: list[str] = []
        self.chat = _Chat(outcomes, self.calls)


def _settings(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Settings:
    monkeypatch.setenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4.1-mini")
    monkeypatch.setenv("AZURE_OPENAI_FALLBACK_DEPLOYMENT", "gpt-4o-mini")
    monkeypatch.setenv("AZURE_OPENAI_MAX_RETRIES", "3")
    return Settings.load(project_root=tmp_path)


def test_extract_json_object_accepts_fenced_output() -> None:
    parsed = extract_json_object('```json\n{"ok": true}\n```')
    assert parsed == {"ok": True}


def test_missing_deployment_falls_back(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    client = FakeClient([FakeNotFound("DeploymentNotFound"), '{"ok": true}'])
    llm = AzureLLMClient(_settings(tmp_path, monkeypatch), client=client)

    result = llm.complete_json(
        system_prompt="Return JSON.",
        user_payload={"task": "test"},
        schema=Answer,
    )

    assert result.model.ok is True
    assert client.calls == ["gpt-4.1-mini", "gpt-4o-mini"]


def test_rate_limit_waits_for_quota_window(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    waits: list[float] = []
    client = FakeClient([FakeRateLimit("TPM exceeded"), '{"ok": true}'])
    llm = AzureLLMClient(
        _settings(tmp_path, monkeypatch), client=client, sleep=waits.append
    )

    result = llm.complete_json(
        system_prompt="Return JSON.",
        user_payload={"task": "test"},
        schema=Answer,
    )

    assert result.model.ok is True
    assert waits == [60.0]


def test_invalid_json_gets_one_repair_attempt(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    client = FakeClient(["not json", '{"ok": true}'])
    llm = AzureLLMClient(_settings(tmp_path, monkeypatch), client=client)

    result = llm.complete_json(
        system_prompt="Return JSON.",
        user_payload={"task": "test"},
        schema=Answer,
        max_repairs=1,
    )

    assert result.attempts == 2
    assert result.model.ok is True
