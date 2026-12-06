"""The ten virtual employees, their SOP files, and output contracts."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from pydantic import BaseModel

from .schemas import (
    ContentBrief,
    FactCheckReport,
    QAReport,
    ResearchDossier,
    ScriptDraft,
    SocialMetadata,
    SoundDesignPlan,
    Storyboard,
    VisualDesignPlan,
    VoicePlan,
)


class RoleError(RuntimeError):
    """Raised when a role or SOP file is missing."""


@dataclass(frozen=True, slots=True)
class RoleSpec:
    key: str
    employee_file: str
    display_name: str
    output_model: type[BaseModel]
    max_output_tokens: int
    temperature: float


ROLE_SPECS: dict[str, RoleSpec] = {
    "cio": RoleSpec(
        key="cio",
        employee_file="01_zulfi_cio.md",
        display_name="Zulfi — CIO",
        output_model=ContentBrief,
        max_output_tokens=2048,
        temperature=0.6,
    ),
    "researcher": RoleSpec(
        key="researcher",
        employee_file="02_rina_researcher.md",
        display_name="Rina — Researcher",
        output_model=ResearchDossier,
        max_output_tokens=4096,
        temperature=0.5,
    ),
    "scriptwriter": RoleSpec(
        key="scriptwriter",
        employee_file="03_bima_scriptwriter.md",
        display_name="Bima — Scriptwriter",
        output_model=ScriptDraft,
        max_output_tokens=4096,
        temperature=0.8,
    ),
    "factchecker": RoleSpec(
        key="factchecker",
        employee_file="04_sinta_factchecker.md",
        display_name="Sinta — Fact Checker",
        output_model=FactCheckReport,
        max_output_tokens=3072,
        temperature=0.2,
    ),
    "director": RoleSpec(
        key="director",
        employee_file="05_dimas_director.md",
        display_name="Dimas — Director",
        output_model=Storyboard,
        max_output_tokens=6144,
        temperature=0.7,
    ),
    "visual": RoleSpec(
        key="visual",
        employee_file="06_nadia_visual.md",
        display_name="Nadia — Visual Designer",
        output_model=VisualDesignPlan,
        max_output_tokens=12288,
        temperature=0.7,
    ),
    "sound": RoleSpec(
        key="sound",
        employee_file="07_raka_sound.md",
        display_name="Raka — Sound Designer",
        output_model=SoundDesignPlan,
        max_output_tokens=3072,
        temperature=0.6,
    ),
    "voice": RoleSpec(
        key="voice",
        employee_file="08_ayu_voice.md",
        display_name="Ayu — Voice Director",
        output_model=VoicePlan,
        max_output_tokens=4096,
        temperature=0.5,
    ),
    "qa": RoleSpec(
        key="qa",
        employee_file="09_fajar_qa.md",
        display_name="Fajar — QA",
        output_model=QAReport,
        max_output_tokens=3072,
        temperature=0.2,
    ),
    "social": RoleSpec(
        key="social",
        employee_file="10_kevin_social.md",
        display_name="Kevin — Social Media",
        output_model=SocialMetadata,
        max_output_tokens=4096,
        temperature=0.8,
    ),
}


def get_role(key: str) -> RoleSpec:
    try:
        return ROLE_SPECS[key]
    except KeyError as exc:
        raise RoleError(f"unknown role: {key}") from exc


def load_role_sop(role: RoleSpec | str, employees_dir: Path | str) -> str:
    spec = get_role(role) if isinstance(role, str) else role
    path = Path(employees_dir) / spec.employee_file
    if not path.exists():
        raise RoleError(f"SOP file not found for {spec.display_name}: {path}")
    return path.read_text(encoding="utf-8")
