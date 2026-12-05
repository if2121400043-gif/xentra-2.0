"""Environment, paths, and fixed production settings for Xentra 2.0."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from .schemas import (
    COMPOSITION_ID,
    FPS,
    HEIGHT,
    MAX_DURATION_SECONDS,
    MIN_DURATION_SECONDS,
    VOICE_NAME,
    WIDTH,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
EMPLOYEES_DIR = PROJECT_ROOT / "employees"
REMOTION_DIR = PROJECT_ROOT / "remotion_project"
REMOTION_PUBLIC_DIR = REMOTION_DIR / "public"
REMOTION_SRC_DIR = REMOTION_DIR / "src"
BUNDLE_PATH = REMOTION_SRC_DIR / "production_bundle.json"
OUTPUT_DIR = PROJECT_ROOT / "output"
RUNS_DIR = PROJECT_ROOT / "runs"

DEFAULT_OPENAI_API_VERSION = "2024-12-01-preview"
DEFAULT_OPENAI_DEPLOYMENT = "gpt-4.1-mini"
DEFAULT_OPENAI_FALLBACK_DEPLOYMENT = "gpt-4o-mini"
DEFAULT_SPEECH_REGION = "southeastasia"
DEFAULT_SPEECH_OUTPUT_FORMAT = "riff-24khz-16bit-mono-pcm"


class ConfigError(RuntimeError):
    """Raised when required configuration is missing or invalid."""


def _load_dotenv(path: Path) -> None:
    """Load a simple .env file without making python-dotenv mandatory."""
    if not path.exists():
        return
    try:
        from dotenv import load_dotenv

        load_dotenv(dotenv_path=path, override=False)
        return
    except ImportError:
        pass

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def _env_str(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


def _env_int(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    try:
        return int(raw.strip())
    except ValueError as exc:
        raise ConfigError(f"{name} must be an integer, got {raw!r}") from exc


def _env_float(name: str, default: float) -> float:
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    try:
        return float(raw.strip())
    except ValueError as exc:
        raise ConfigError(f"{name} must be a number, got {raw!r}") from exc


def _env_bool(name: str, default: bool = False) -> bool:
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _resolve_path(value: str, root: Path) -> Path:
    path = Path(value).expanduser()
    return path if path.is_absolute() else root / path


@dataclass(frozen=True, slots=True)
class Settings:
    project_root: Path
    employees_dir: Path
    remotion_dir: Path
    remotion_public_dir: Path
    remotion_src_dir: Path
    bundle_path: Path
    output_dir: Path
    runs_dir: Path

    azure_openai_key: str
    azure_openai_endpoint: str
    azure_openai_api_version: str
    azure_openai_deployment: str
    azure_openai_fallback_deployment: str
    azure_openai_temperature: float
    azure_openai_max_output_tokens: int
    azure_openai_max_retries: int
    azure_openai_retry_base_seconds: int

    azure_speech_key: str
    azure_speech_region: str
    azure_speech_voice: str
    azure_speech_output_format: str

    video_topic: str
    target_min_seconds: int
    target_max_seconds: int
    dry_run: bool
    skip_render: bool
    cartoon_enabled: bool

    composition_id: str
    remotion_concurrency: int
    remotion_crf: int
    ffmpeg_bin: str
    ffprobe_bin: str

    @classmethod
    def load(
        cls,
        env_file: Path | str | None = None,
        project_root: Path | None = None,
    ) -> Settings:
        root = Path(project_root or PROJECT_ROOT).resolve()
        _load_dotenv(Path(env_file) if env_file else root / ".env")

        output_dir = _resolve_path(_env_str("XENTRA_OUTPUT_DIR", "output"), root)
        runs_dir = _resolve_path(_env_str("XENTRA_RUNS_DIR", "runs"), root)

        target_min = _env_int("XENTRA_TARGET_MIN_SECONDS", MIN_DURATION_SECONDS)
        target_max = _env_int("XENTRA_TARGET_MAX_SECONDS", MAX_DURATION_SECONDS)
        if target_min < MIN_DURATION_SECONDS or target_max > MAX_DURATION_SECONDS:
            raise ConfigError(
                "target duration must stay inside "
                f"{MIN_DURATION_SECONDS}-{MAX_DURATION_SECONDS} seconds"
            )
        if target_min >= target_max:
            raise ConfigError("XENTRA_TARGET_MIN_SECONDS must be < XENTRA_TARGET_MAX_SECONDS")

        temperature = _env_float("AZURE_OPENAI_TEMPERATURE", 0.7)
        if not 0.0 <= temperature <= 2.0:
            raise ConfigError("AZURE_OPENAI_TEMPERATURE must be between 0 and 2")

        concurrency = _env_int("REMOTION_CONCURRENCY", 2)
        if concurrency < 1:
            raise ConfigError("REMOTION_CONCURRENCY must be >= 1")

        crf = _env_int("REMOTION_CRF", 18)
        if not 0 <= crf <= 51:
            raise ConfigError("REMOTION_CRF must be between 0 and 51")

        return cls(
            project_root=root,
            employees_dir=root / "employees",
            remotion_dir=root / "remotion_project",
            remotion_public_dir=root / "remotion_project" / "public",
            remotion_src_dir=root / "remotion_project" / "src",
            bundle_path=root / "remotion_project" / "src" / "production_bundle.json",
            output_dir=output_dir,
            runs_dir=runs_dir,
            azure_openai_key=_env_str("AZURE_OPENAI_KEY"),
            azure_openai_endpoint=_env_str("AZURE_OPENAI_ENDPOINT").rstrip("/"),
            azure_openai_api_version=_env_str(
                "AZURE_OPENAI_API_VERSION", DEFAULT_OPENAI_API_VERSION
            ),
            azure_openai_deployment=_env_str(
                "AZURE_OPENAI_DEPLOYMENT", DEFAULT_OPENAI_DEPLOYMENT
            ),
            azure_openai_fallback_deployment=_env_str(
                "AZURE_OPENAI_FALLBACK_DEPLOYMENT",
                DEFAULT_OPENAI_FALLBACK_DEPLOYMENT,
            ),
            azure_openai_temperature=temperature,
            azure_openai_max_output_tokens=_env_int(
                "AZURE_OPENAI_MAX_OUTPUT_TOKENS", 4096
            ),
            azure_openai_max_retries=_env_int("AZURE_OPENAI_MAX_RETRIES", 5),
            azure_openai_retry_base_seconds=_env_int(
                "AZURE_OPENAI_RETRY_BASE_SECONDS", 60
            ),
            azure_speech_key=_env_str("AZURE_SPEECH_KEY"),
            azure_speech_region=_env_str("AZURE_SPEECH_REGION", DEFAULT_SPEECH_REGION),
            azure_speech_voice=_env_str("AZURE_SPEECH_VOICE", VOICE_NAME),
            azure_speech_output_format=_env_str(
                "AZURE_SPEECH_OUTPUT_FORMAT", DEFAULT_SPEECH_OUTPUT_FORMAT
            ),
            video_topic=_env_str("VIDEO_TOPIC"),
            target_min_seconds=target_min,
            target_max_seconds=target_max,
            dry_run=_env_bool("XENTRA_DRY_RUN", False),
            skip_render=_env_bool("XENTRA_SKIP_RENDER", False),
            composition_id=_env_str("REMOTION_COMPOSITION_ID", COMPOSITION_ID),
            remotion_concurrency=concurrency,
            remotion_crf=crf,
            ffmpeg_bin=_env_str("FFMPEG_BIN", "ffmpeg"),
            ffprobe_bin=_env_str("FFPROBE_BIN", "ffprobe"),
        )

    def require_azure(self) -> None:
        missing: list[str] = []
        if not self.azure_openai_key:
            missing.append("AZURE_OPENAI_KEY")
        if not self.azure_openai_endpoint:
            missing.append("AZURE_OPENAI_ENDPOINT")
        if not self.azure_speech_key:
            missing.append("AZURE_SPEECH_KEY")
        if not self.azure_speech_region:
            missing.append("AZURE_SPEECH_REGION")
        if missing:
            raise ConfigError(
                "missing Azure configuration: " + ", ".join(missing)
            )
        if not self.azure_openai_endpoint.startswith(("https://", "http://")):
            raise ConfigError("AZURE_OPENAI_ENDPOINT must be an http(s) URL")

    def ensure_directories(self) -> None:
        for path in (
            self.output_dir,
            self.runs_dir,
            self.remotion_public_dir / "audio",
            self.remotion_public_dir / "bgm",
            self.remotion_public_dir / "sfx",
            self.remotion_src_dir,
        ):
            path.mkdir(parents=True, exist_ok=True)

    def voiceover_path(self, extension: str = "mp3") -> Path:
        return self.remotion_public_dir / "audio" / f"voiceover.{extension.lstrip('.')}"

    def public_relative(self, path: Path) -> str:
        return path.resolve().relative_to(self.remotion_public_dir.resolve()).as_posix()

    def redacted(self) -> dict[str, object]:
        return {
            "project_root": str(self.project_root),
            "azure_openai_endpoint": self.azure_openai_endpoint,
            "azure_openai_deployment": self.azure_openai_deployment,
            "azure_openai_fallback_deployment": self.azure_openai_fallback_deployment,
            "azure_speech_region": self.azure_speech_region,
            "azure_speech_voice": self.azure_speech_voice,
            "video_topic": self.video_topic,
            "target_seconds": [self.target_min_seconds, self.target_max_seconds],
            "dry_run": self.dry_run,
            "skip_render": self.skip_render,
            "cartoon_enabled": self.cartoon_enabled,
            "composition_id": self.composition_id,
            "format": [WIDTH, HEIGHT, FPS],
        }


def load_settings(
    env_file: Path | str | None = None,
    project_root: Path | None = None,
) -> Settings:
    return Settings.load(env_file=env_file, project_root=project_root)
