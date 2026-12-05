"""Azure OpenAI client with JSON mode, validation, and smart 429 retries."""

from __future__ import annotations

import json
import logging
import re
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any, Generic, TypeVar

from pydantic import BaseModel, ValidationError

from .config import Settings

logger = logging.getLogger(__name__)

ModelT = TypeVar("ModelT", bound=BaseModel)


class LLMError(RuntimeError):
    """Base error for the text-intelligence layer."""


class LLMConfigurationError(LLMError):
    """Azure OpenAI is not configured correctly."""


class LLMResponseFormatError(LLMError):
    """The model did not return a JSON object."""


class LLMValidationError(LLMError):
    """The model returned JSON that does not satisfy the Pydantic contract."""


class LLMRateLimitError(LLMError):
    """The TPM window did not recover after all retries."""


@dataclass(frozen=True, slots=True)
class LLMResult(Generic[ModelT]):
    model: ModelT
    raw: str
    parsed: dict[str, Any]
    attempts: int
    usage: dict[str, int] = field(default_factory=dict)


def estimate_tokens(text: str) -> int:
    """Cheap conservative estimate; good enough for budget warnings."""
    return max(1, len(text) // 3)


def extract_json_object(text: str) -> dict[str, Any]:
    """Extract a JSON object from plain text or a fenced code block."""
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\s*```$", "", cleaned)

    candidates = [cleaned]
    first = cleaned.find("{")
    last = cleaned.rfind("}")
    if first != -1 and last > first:
        candidates.append(cleaned[first : last + 1])

    last_error: Exception | None = None
    for candidate in candidates:
        try:
            parsed = json.loads(candidate)
        except json.JSONDecodeError as exc:
            last_error = exc
            continue
        if not isinstance(parsed, dict):
            raise LLMResponseFormatError("expected a JSON object at the root")
        return parsed

    raise LLMResponseFormatError(f"could not parse JSON object: {last_error}")


def summarize_validation_error(exc: ValidationError) -> str:
    lines: list[str] = []
    for error in exc.errors()[:12]:
        location = ".".join(str(part) for part in error["loc"])
        lines.append(f"- {location}: {error['msg']}")
    return "\n".join(lines)


def _status_code(exc: Exception) -> int | None:
    value = getattr(exc, "status_code", None)
    return value if isinstance(value, int) else None


def _is_rate_limit(exc: Exception) -> bool:
    return _status_code(exc) == 429 or "ratelimit" in type(exc).__name__.lower()


def _is_missing_deployment(exc: Exception) -> bool:
    if _status_code(exc) == 404:
        return True
    message = str(exc).lower()
    return "deploymentnotfound" in message or "deployment not found" in message


def _is_retryable(exc: Exception) -> bool:
    status = _status_code(exc)
    if status in {408, 409, 429, 500, 502, 503, 504}:
        return True
    name = type(exc).__name__.lower()
    return any(
        marker in name
        for marker in ("timeout", "connection", "internalserver", "serviceunavailable")
    )


def _retry_after_seconds(exc: Exception, fallback: float) -> float:
    response = getattr(exc, "response", None)
    headers = getattr(response, "headers", None)
    if headers:
        raw = headers.get("retry-after") or headers.get("Retry-After")
        if raw:
            try:
                return max(fallback, float(raw))
            except ValueError:
                pass
    return fallback


class AzureLLMClient:
    """Thin, testable wrapper around the Azure OpenAI chat completions API."""

    def __init__(
        self,
        settings: Settings,
        *,
        client: Any | None = None,
        sleep: Callable[[float], None] = time.sleep,
        max_payload_chars: int = 48_000,
    ) -> None:
        self.settings = settings
        self._client = client
        self._sleep = sleep
        self._max_payload_chars = max_payload_chars
        self._active_deployment = settings.azure_openai_deployment

    def _ensure_client(self) -> Any:
        if self._client is not None:
            return self._client

        if not self.settings.azure_openai_key or not self.settings.azure_openai_endpoint:
            raise LLMConfigurationError(
                "AZURE_OPENAI_KEY and AZURE_OPENAI_ENDPOINT are required"
            )

        try:
            from openai import AzureOpenAI
        except ImportError as exc:
            raise LLMConfigurationError(
                "the openai package is required for Azure OpenAI"
            ) from exc

        self._client = AzureOpenAI(
            api_key=self.settings.azure_openai_key,
            azure_endpoint=self.settings.azure_openai_endpoint,
            api_version=self.settings.azure_openai_api_version,
            max_retries=0,
            timeout=120.0,
        )
        return self._client

    def complete_json(
        self,
        *,
        system_prompt: str,
        user_payload: Mapping[str, Any] | str,
        schema: type[ModelT],
        max_repairs: int = 2,
        max_output_tokens: int | None = None,
        temperature: float | None = None,
    ) -> LLMResult[ModelT]:
        user_content = (
            user_payload
            if isinstance(user_payload, str)
            else json.dumps(user_payload, ensure_ascii=False, separators=(",", ":"))
        )
        if len(user_content) > self._max_payload_chars:
            raise LLMError(
                f"user payload is too large ({len(user_content)} chars); "
                "trim it with a role projection before calling the model"
            )

        messages: list[dict[str, str]] = [
            {
                "role": "system",
                "content": (
                    system_prompt
                    + "\n\nReturn exactly one valid JSON object. "
                    "Do not use markdown fences, commentary, or trailing commas."
                ),
            },
            {"role": "user", "content": user_content},
        ]

        attempts = 0
        last_raw = ""
        last_error: str = ""

        for repair in range(max_repairs + 1):
            raw, usage = self._chat(
                messages,
                max_output_tokens=max_output_tokens
                or self.settings.azure_openai_max_output_tokens,
                temperature=(
                    self.settings.azure_openai_temperature
                    if temperature is None
                    else temperature
                ),
            )
            attempts += 1
            last_raw = raw

            try:
                parsed = extract_json_object(raw)
            except LLMResponseFormatError as exc:
                last_error = str(exc)
                if repair >= max_repairs:
                    raise LLMResponseFormatError(
                        f"{last_error}; raw response starts with: {raw[:300]!r}"
                    ) from exc
                messages.extend(
                    [
                        {"role": "assistant", "content": raw},
                        {
                            "role": "user",
                            "content": (
                                "Your previous response was not a valid JSON object. "
                                f"Error: {last_error}. Return only corrected JSON."
                            ),
                        },
                    ]
                )
                continue

            try:
                model = schema.model_validate(parsed)
            except ValidationError as exc:
                last_error = summarize_validation_error(exc)
                if repair >= max_repairs:
                    raise LLMValidationError(
                        f"JSON failed {schema.__name__} validation:\n{last_error}\n"
                        f"raw response starts with: {raw[:500]!r}"
                    ) from exc
                messages.extend(
                    [
                        {"role": "assistant", "content": raw},
                        {
                            "role": "user",
                            "content": (
                                "Your previous JSON failed the output contract. "
                                f"Fix these errors and return the complete JSON again:\n"
                                f"{last_error}"
                            ),
                        },
                    ]
                )
                continue

            logger.info(
                "LLM %s ok in %s attempt(s), usage=%s",
                schema.__name__,
                attempts,
                usage,
            )
            return LLMResult(
                model=model,
                raw=last_raw,
                parsed=parsed,
                attempts=attempts,
                usage=usage,
            )

        raise LLMValidationError(last_error or "unknown validation failure")

    def _chat(
        self,
        messages: list[dict[str, str]],
        *,
        max_output_tokens: int,
        temperature: float,
    ) -> tuple[str, dict[str, int]]:
        client = self._ensure_client()
        max_attempts = max(1, self.settings.azure_openai_max_retries)

        for attempt in range(1, max_attempts + 1):
            try:
                response = client.chat.completions.create(
                    model=self._active_deployment,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_output_tokens,
                    response_format={"type": "json_object"},
                )
                choice = response.choices[0]
                content = choice.message.content or ""
                if not content.strip():
                    raise LLMResponseFormatError("model returned an empty response")
                usage = getattr(response, "usage", None)
                usage_dict = {
                    "prompt_tokens": int(getattr(usage, "prompt_tokens", 0) or 0),
                    "completion_tokens": int(
                        getattr(usage, "completion_tokens", 0) or 0
                    ),
                    "total_tokens": int(getattr(usage, "total_tokens", 0) or 0),
                }
                return content, usage_dict

            except Exception as exc:
                if _is_missing_deployment(exc):
                    fallback = self.settings.azure_openai_fallback_deployment
                    if fallback and fallback != self._active_deployment:
                        logger.warning(
                            "Azure OpenAI deployment %r was not found; "
                            "switching to fallback deployment %r",
                            self._active_deployment,
                            fallback,
                        )
                        self._active_deployment = fallback
                        # A deployment switch is not a transient retry.
                        attempt -= 1
                        continue
                    raise LLMError(
                        "Azure OpenAI deployment is unavailable: "
                        f"{self._active_deployment}: {exc}"
                    ) from exc

                if _is_rate_limit(exc):
                    if attempt >= max_attempts:
                        raise LLMRateLimitError(
                            "Azure OpenAI is still rate-limited after "
                            f"{max_attempts} attempts: {exc}"
                        ) from exc
                    wait = _retry_after_seconds(
                        exc, float(self.settings.azure_openai_retry_base_seconds)
                    )
                    logger.warning(
                        "Azure OpenAI 429/TPM on attempt %s/%s; waiting %.0fs "
                        "for the quota window to reset",
                        attempt,
                        max_attempts,
                        wait,
                    )
                    self._sleep(wait)
                    continue

                if _is_retryable(exc) and attempt < max_attempts:
                    wait = min(30.0, float(2**attempt))
                    logger.warning(
                        "Azure OpenAI transient error on attempt %s/%s: %s; "
                        "retrying in %.0fs",
                        attempt,
                        max_attempts,
                        exc,
                        wait,
                    )
                    self._sleep(wait)
                    continue

                raise LLMError(f"Azure OpenAI request failed: {exc}") from exc

        raise LLMError("Azure OpenAI request exhausted retries")
