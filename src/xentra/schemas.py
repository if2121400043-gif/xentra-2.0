"""Xentra Project 2.0 — Pydantic v2 data contracts.

Design rules
------------
1. AI-facing models are deliberately lenient: ``extra="ignore"`` and complete
   defaults. They describe what a role must return, not what the renderer sees.
2. ``ProductionBundle`` is strict: ``extra="forbid"`` and a fully validated
   timeline. It is the only contract consumed by Remotion.
3. JSON is snake_case end-to-end. TypeScript mirrors these names 1:1, so there
   is no mapping layer that can silently drift.
4. Frame values are integers at 60 FPS. Word timestamps inside a scene are
   relative to that scene's first frame.
"""

from __future__ import annotations

import logging
import re
from collections import Counter
from datetime import UTC, datetime
from enum import Enum
from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

logger = logging.getLogger(__name__)

# =============================================================================
# Production constants
# =============================================================================

FPS = 60
WIDTH = 1080
HEIGHT = 1920

MIN_DURATION_SECONDS = 110
MAX_DURATION_SECONDS = 120
MIN_TOTAL_FRAMES = MIN_DURATION_SECONDS * FPS  # 6_600
MAX_TOTAL_FRAMES = MAX_DURATION_SECONDS * FPS  # 7_200

MIN_SCENES = 15
MAX_SCENES = 18
MIN_WORDS = 280
MAX_WORDS = 310
TARGET_WORDS = 295

# Each scene holds its narration plus a short silent tail. The same duration is
# used as the gap between scene WAVs, so every scene's audio starts exactly when
# its visuals start. Changing one without the other breaks karaoke sync.
SCENE_TAIL_FRAMES = 12
SCENE_GAP_MS = round(SCENE_TAIL_FRAMES * 1000 / FPS)  # 200 ms

# A voiceover WAV contains (n-1) scene gaps, while the video contains n scene
# tails. The extra final tail means the WAV must end one tail before the hard
# 120s ceiling, otherwise the builder would have to steal tail frames from
# earlier scenes and drift out of sync.
MAX_VOICEOVER_FRAMES = MAX_TOTAL_FRAMES - SCENE_TAIL_FRAMES  # 7_188

SCHEMA_VERSION = "2.0.0"
PIPELINE_VERSION = "2.0.0"
LANGUAGE = "id-ID"
VOICE_NAME = "id-ID-ArdiNeural"
COMPOSITION_ID = "XentraShort"

HEX_COLOR_RE = r"^#[0-9A-Fa-f]{6}$"
HEX_COLOR_ALPHA_RE = r"^#[0-9A-Fa-f]{8}$"
SLUG_RE = r"^[a-z0-9]+(?:-[a-z0-9]+)*$"
AUDIO_FILE_RE = r"^[A-Za-z0-9_./-]+\.(mp3|wav)$"
BGM_TRACK_RE = r"^[A-Za-z0-9_-]+\.(mp3|wav)$"

HexColor = Annotated[str, Field(pattern=HEX_COLOR_RE)]
HexColorAlpha = Annotated[str, Field(pattern=HEX_COLOR_ALPHA_RE)]
Slug = Annotated[str, Field(pattern=SLUG_RE)]
AudioPath = Annotated[str, Field(pattern=AUDIO_FILE_RE)]

_WORD_RE = re.compile(
    r"[0-9A-Za-zÀ-ÖØ-öø-ÿ]+(?:['’\-][0-9A-Za-zÀ-ÖØ-öø-ÿ]+)*"
)
_INTRO_RE = re.compile(
    r"^(halo|hai|selamat datang|kembali lagi|apa kabar|perkenalkan)\b",
    re.IGNORECASE,
)


def word_count(text: str) -> int:
    """Count real words, ignoring punctuation and SSML noise."""
    return len(_WORD_RE.findall(text))


# =============================================================================
# Enumerations shared by AI contracts and the final bundle
# =============================================================================


class SceneTemplate(str, Enum):
    HOOK_KINETIC = "hook_kinetic"
    HERO_SPOTLIGHT = "hero_spotlight"
    DATA_COUNTER = "data_counter"
    SPLIT_COMPARE = "split_compare"
    PROCESS_FLOW = "process_flow"
    CALLOUT_QUOTE = "callout_quote"
    DISCUSSION_CTA = "discussion_cta"


class TransitionType(str, Enum):
    CUT = "cut"
    FADE = "fade"
    SLIDE_LEFT = "slide_left"
    SLIDE_UP = "slide_up"
    WIPE = "wipe"
    ZOOM = "zoom"


class SfxName(str, Enum):
    WHOOSH = "whoosh"
    POP = "pop"
    DING = "ding"
    IMPACT = "impact"


class BgmMood(str, Enum):
    CURIOUS = "curious"
    ENERGETIC = "energetic"
    CALM = "calm"
    DRAMATIC = "dramatic"
    WARM = "warm"


class BackgroundVariant(str, Enum):
    AURORA = "aurora"
    GRID = "grid"
    ORB = "orb"
    PARTICLES = "particles"
    WAVES = "waves"
    NEBULA = "nebula"
    SPOTLIGHT = "spotlight"


SpeechRate = Literal[
    "-25%",
    "-20%",
    "-15%",
    "-10%",
    "-5%",
    "+0%",
    "+5%",
    "+10%",
    "+15%",
    "+20%",
    "+25%",
]


class IconName(str, Enum):
    """Curated Lucide icon allowlist.

    The renderer has a static registry for exactly these names. An unknown
    icon can never reach a component and crash the render.
    """

    ACTIVITY = "Activity"
    ALARM_CLOCK = "AlarmClock"
    APPLE = "Apple"
    ARROW_RIGHT = "ArrowRight"
    ATOM = "Atom"
    AWARD = "Award"
    BATTERY = "Battery"
    BIKE = "Bike"
    BOOK_OPEN = "BookOpen"
    BRAIN = "Brain"
    BRIEFCASE = "Briefcase"
    CALENDAR = "Calendar"
    CAMERA = "Camera"
    CAR = "Car"
    CHECK_CIRCLE = "CheckCircle2"
    CHEVRON_RIGHT = "ChevronRight"
    CLOCK = "Clock"
    CLOUD = "Cloud"
    COFFEE = "Coffee"
    COINS = "Coins"
    COMPASS = "Compass"
    CPU = "Cpu"
    CREDIT_CARD = "CreditCard"
    DROPLETS = "Droplets"
    DUMBBELL = "Dumbbell"
    EGG = "Egg"
    EYE = "Eye"
    FLAME = "Flame"
    FLASK = "FlaskConical"
    GAUGE = "Gauge"
    GLOBE = "Globe"
    GRADUATION_CAP = "GraduationCap"
    HEART = "Heart"
    HEART_PULSE = "HeartPulse"
    HOME = "Home"
    LEAF = "Leaf"
    LIGHTBULB = "Lightbulb"
    MAP_PIN = "MapPin"
    MESSAGE_CIRCLE = "MessageCircle"
    MOON = "Moon"
    MUSIC = "Music"
    PACKAGE = "Package"
    PENCIL = "Pencil"
    PHONE = "Phone"
    PILL = "Pill"
    PLANE = "Plane"
    RECYCLE = "Recycle"
    ROCKET = "Rocket"
    SCALE = "Scale"
    SEARCH = "Search"
    SHIELD_CHECK = "ShieldCheck"
    SHOPPING_CART = "ShoppingCart"
    SMARTPHONE = "Smartphone"
    SPARKLES = "Sparkles"
    SUN = "Sun"
    TARGET = "Target"
    THERMOMETER = "Thermometer"
    TIMER = "Timer"
    TRENDING_UP = "TrendingUp"
    TROPHY = "Trophy"
    TV = "Tv"
    USERS = "Users"
    WALLET = "Wallet"
    WIFI = "Wifi"
    WIND = "Wind"
    ZAP = "Zap"


_ICON_FALLBACKS = (
    IconName.SPARKLES,
    IconName.LIGHTBULB,
    IconName.TARGET,
    IconName.EYE,
    IconName.ZAP,
    IconName.HEART,
)

# Common model choices that are not in the curated allowlist. Mapping them is
# safer than failing the whole run after the visual role has already succeeded.
_ICON_SYNONYMS: dict[str, IconName] = {
    "baby": IconName.HEART,
    "birth": IconName.EGG,
    "bug": IconName.ACTIVITY,
    "dna": IconName.ATOM,
    "fish": IconName.DROPLETS,
    "footprint": IconName.MAP_PIN,
    "footprints": IconName.MAP_PIN,
    "gender": IconName.HEART,
    "lizard": IconName.ACTIVITY,
    "microscope": IconName.FLASK,
    "mountain": IconName.GLOBE,
    "paw": IconName.HEART,
    "pawprint": IconName.HEART,
    "reptile": IconName.ACTIVITY,
    "ruler": IconName.SCALE,
    "stethoscope": IconName.HEART_PULSE,
    "tree": IconName.LEAF,
    "treepine": IconName.LEAF,
    "utensils": IconName.COFFEE,
    "weight": IconName.SCALE,
    "worm": IconName.ACTIVITY,
}


def _icon_key(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", value.lower())


_ICON_BY_KEY = {_icon_key(member.value): member for member in IconName}


def _coerce_icon(value: object) -> IconName:
    """Keep valid icons, map common synonyms, and never fail on a stray name."""
    if isinstance(value, IconName):
        return value
    text = str(value or "").strip()
    key = _icon_key(text)
    if key in _ICON_BY_KEY:
        return _ICON_BY_KEY[key]
    synonym = _ICON_SYNONYMS.get(key)
    if synonym is not None:
        logger.warning("Mapped unknown icon %r to %s", text, synonym.value)
        return synonym
    fallback = _ICON_FALLBACKS[
        sum(ord(char) for char in key) % len(_ICON_FALLBACKS)
    ]
    logger.warning("Unknown icon %r; falling back to %s", text, fallback.value)
    return fallback


# =============================================================================
# Base contracts
# =============================================================================


class AIContract(BaseModel):
    """Lenient contract for a single AI role output."""

    model_config = ConfigDict(extra="ignore", str_strip_whitespace=True)


class FinalContract(BaseModel):
    """Strict contract for data that reaches the renderer."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


# =============================================================================
# Role 01 — Zulfi (CIO)
# =============================================================================


class ContentBrief(AIContract):
    topic: str = Field(min_length=3, max_length=200)
    angle: str = Field(min_length=10, max_length=400)
    target_audience: str = Field(min_length=3, max_length=200)
    core_promise: str = Field(min_length=10, max_length=300)
    tone: str = Field(default="hangat, percaya diri, tidak menggurui", max_length=200)
    hook_direction: str = Field(min_length=10, max_length=300)
    must_include: list[str] = Field(default_factory=list, max_length=5)
    must_avoid: list[str] = Field(default_factory=list, max_length=5)
    content_pillars: list[str] = Field(default_factory=list, max_length=4)


# =============================================================================
# Role 02 — Rina (Researcher)
# =============================================================================


class ResearchFact(AIContract):
    claim: str = Field(min_length=10, max_length=500)
    explanation: str = Field(min_length=10, max_length=800)
    source_name: str = Field(default="", max_length=200)
    source_url: str = Field(default="", max_length=500)
    confidence: float = Field(default=0.7, ge=0.0, le=1.0)
    surprise_score: int = Field(default=5, ge=1, le=10)


class ResearchStat(AIContract):
    value: str = Field(min_length=1, max_length=40)
    label: str = Field(min_length=1, max_length=120)
    context: str = Field(default="", max_length=300)
    source_name: str = Field(default="", max_length=200)


class Misconception(AIContract):
    myth: str = Field(min_length=5, max_length=300)
    reality: str = Field(min_length=5, max_length=400)


class ResearchDossier(AIContract):
    topic: str = Field(min_length=3, max_length=200)
    thesis: str = Field(min_length=10, max_length=500)
    surprising_insight: str = Field(min_length=10, max_length=500)
    facts: list[ResearchFact] = Field(min_length=5, max_length=12)
    stats: list[ResearchStat] = Field(default_factory=list, max_length=5)
    misconceptions: list[Misconception] = Field(default_factory=list, max_length=4)
    hook_angles: list[str] = Field(min_length=3, max_length=6)
    sources: list[str] = Field(default_factory=list, max_length=12)


# =============================================================================
# Role 03 — Bima (Scriptwriter)
# =============================================================================


class ScriptScene(AIContract):
    index: int = Field(ge=1, le=MAX_SCENES)
    narration: str = Field(min_length=10, max_length=600)
    purpose: str = Field(default="", max_length=200)
    visual_note: str = Field(default="", max_length=300)


class ScriptDraft(AIContract):
    title: str = Field(min_length=8, max_length=100)
    hook: str = Field(min_length=10, max_length=300)
    scenes: list[ScriptScene] = Field(min_length=MIN_SCENES, max_length=MAX_SCENES)
    closing_question: str = Field(min_length=10, max_length=300)
    estimated_duration_seconds: float = Field(default=115.0, ge=100.0, le=130.0)

    @model_validator(mode="after")
    def validate_script(self) -> ScriptDraft:
        indices = [scene.index for scene in self.scenes]
        if indices != list(range(1, len(self.scenes) + 1)):
            raise ValueError("scene indices must be contiguous and start at 1")

        # Word count is a production target, not a structural contract. The
        # pipeline fits short/long drafts after fact-checking, and the final
        # ProductionBundle still enforces 280-310 words.

        first = self.scenes[0].narration
        if _INTRO_RE.match(first):
            raise ValueError(
                "scene 1 must open with a hook, not an introduction or greeting"
            )

        last = self.scenes[-1].narration
        if "?" not in last:
            raise ValueError("the final scene narration must contain a question")
        return self


# =============================================================================
# Role 04 — Sinta (Fact Checker)
# =============================================================================


class FactCheckItem(AIContract):
    claim: str = Field(min_length=5, max_length=500)
    verdict: Literal["verified", "corrected", "unsupported", "needs_context"]
    note: str = Field(default="", max_length=500)
    source: str = Field(default="", max_length=300)
    scene_index: int | None = Field(default=None, ge=1, le=MAX_SCENES)
    corrected_text: str = Field(default="", max_length=600)


class FactCheckReport(AIContract):
    approved: bool
    items: list[FactCheckItem] = Field(default_factory=list, max_length=30)
    corrected_claims: list[str] = Field(default_factory=list, max_length=10)
    risk_flags: list[str] = Field(default_factory=list, max_length=10)
    reviewer_note: str = Field(default="", max_length=800)

    @property
    def blocking_items(self) -> list[FactCheckItem]:
        """Claims that must be fixed before production, unlike advisory flags."""
        return [
            item
            for item in self.items
            if item.verdict in ("unsupported", "needs_context", "corrected")
        ]

    @property
    def only_needs_context(self) -> bool:
        """True when every remaining blocker is a nuance issue, not a false fact."""
        blockers = self.blocking_items
        return bool(blockers) and all(
            item.verdict == "needs_context" for item in blockers
        )

    @property
    def only_nuance_issues(self) -> bool:
        """True when no remaining blocker is an unsupported claim."""
        blockers = self.blocking_items
        return bool(blockers) and all(
            item.verdict in ("needs_context", "corrected") for item in blockers
        )

    @model_validator(mode="after")
    def reject_unresolved_claims(self) -> FactCheckReport:
        unsupported = [item.claim for item in self.blocking_items]
        if self.approved and unsupported:
            raise ValueError(
                "report cannot be approved while blocking claims remain: "
                f"{unsupported[:3]}"
            )
        return self


# =============================================================================
# Role 05 — Dimas (Director / Storyboard)
# =============================================================================


class StatBarDraft(AIContract):
    label: str = Field(min_length=1, max_length=60)
    value: float = Field(ge=0.0, le=100.0)
    display_value: str = Field(default="", max_length=20)


class ProcessStepDraft(AIContract):
    title: str = Field(min_length=2, max_length=60)
    description: str = Field(default="", max_length=180)
    icon: IconName = IconName.LIGHTBULB

    @field_validator("icon", mode="before")
    @classmethod
    def normalize_icon(cls, value: object) -> IconName:
        return _coerce_icon(value)


class StoryboardScene(AIContract):
    index: int = Field(ge=1, le=MAX_SCENES)
    scene_template: SceneTemplate
    headline: str = Field(min_length=3, max_length=80)
    subheadline: str = Field(default="", max_length=120)
    visual_intent: str = Field(min_length=10, max_length=400)
    estimated_seconds: float = Field(gt=2.0, le=15.0)
    transition_in: TransitionType = TransitionType.FADE
    transition_out: TransitionType = TransitionType.FADE
    bullets: list[str] = Field(default_factory=list, max_length=3)

    # data_counter
    stat_value: str = Field(default="", max_length=40)
    stat_label: str = Field(default="", max_length=120)
    stat_caption: str = Field(default="", max_length=200)
    stat_bars: list[StatBarDraft] = Field(default_factory=list, max_length=5)

    # split_compare
    compare_left_label: str = Field(default="", max_length=40)
    compare_left_title: str = Field(default="", max_length=80)
    compare_left_points: list[str] = Field(default_factory=list, max_length=4)
    compare_right_label: str = Field(default="", max_length=40)
    compare_right_title: str = Field(default="", max_length=80)
    compare_right_points: list[str] = Field(default_factory=list, max_length=4)
    compare_verdict: str = Field(default="", max_length=160)

    # process_flow
    process_steps: list[ProcessStepDraft] = Field(default_factory=list, max_length=4)

    # callout_quote
    quote_text: str = Field(default="", max_length=300)
    quote_attribution: str = Field(default="", max_length=120)
    quote_stamp: str = Field(default="FAKTA", max_length=24)

    # discussion_cta
    cta_question: str = Field(default="", max_length=200)
    cta_prompt: str = Field(default="", max_length=160)
    cta_keywords: list[str] = Field(default_factory=list, max_length=6)

    @field_validator("headline")
    @classmethod
    def limit_headline_words(cls, value: str) -> str:
        if word_count(value) > 9:
            raise ValueError("headline must be at most 9 words")
        return value

    @field_validator("subheadline")
    @classmethod
    def limit_subheadline_words(cls, value: str) -> str:
        if value and word_count(value) > 14:
            raise ValueError("subheadline must be at most 14 words")
        return value

    @model_validator(mode="after")
    def require_template_content(self) -> StoryboardScene:
        template = self.scene_template

        if template == SceneTemplate.DATA_COUNTER:
            if not self.stat_value or not self.stat_label:
                raise ValueError(
                    "data_counter requires stat_value and stat_label"
                )
            if not self.stat_bars:
                raise ValueError("data_counter requires at least one stat bar")

        if template == SceneTemplate.SPLIT_COMPARE:
            if not self.compare_left_title or not self.compare_right_title:
                raise ValueError("split_compare requires both side titles")
            if len(self.compare_left_points) < 2 or len(self.compare_right_points) < 2:
                raise ValueError(
                    "split_compare requires at least two points per side"
                )

        if template == SceneTemplate.PROCESS_FLOW and not 2 <= len(
            self.process_steps
        ) <= 4:
            raise ValueError("process_flow requires 2-4 steps")

        if template == SceneTemplate.CALLOUT_QUOTE and not self.quote_text:
            raise ValueError("callout_quote requires quote_text")

        if template == SceneTemplate.DISCUSSION_CTA and not self.cta_question:
            raise ValueError("discussion_cta requires cta_question")

        return self


class Storyboard(AIContract):
    scenes: list[StoryboardScene] = Field(min_length=MIN_SCENES, max_length=MAX_SCENES)
    visual_throughline: str = Field(default="", max_length=400)
    pacing_note: str = Field(default="", max_length=300)

    @model_validator(mode="after")
    def validate_storyboard(self) -> Storyboard:
        indices = [scene.index for scene in self.scenes]
        if indices != list(range(1, len(self.scenes) + 1)):
            raise ValueError("scene indices must be contiguous and start at 1")

        if self.scenes[0].scene_template != SceneTemplate.HOOK_KINETIC:
            raise ValueError("scene 1 must use hook_kinetic")
        if self.scenes[-1].scene_template != SceneTemplate.DISCUSSION_CTA:
            raise ValueError("the final scene must use discussion_cta")

        counts = Counter(scene.scene_template for scene in self.scenes)
        if counts[SceneTemplate.HOOK_KINETIC] != 1:
            raise ValueError("hook_kinetic must appear exactly once")
        if counts[SceneTemplate.DISCUSSION_CTA] != 1:
            raise ValueError("discussion_cta must appear exactly once")
        if any(count > 4 for count in counts.values()):
            raise ValueError("no scene template may appear more than 4 times")

        missing = [template.value for template in SceneTemplate if template not in counts]
        if missing:
            raise ValueError(
                "storyboard must use all 7 scene templates; missing: "
                + ", ".join(missing)
            )

        total_seconds = sum(scene.estimated_seconds for scene in self.scenes)
        if not 105.0 <= total_seconds <= 125.0:
            raise ValueError(
                "storyboard estimated duration must be 105-125 seconds; "
                f"got {total_seconds:.1f}"
            )
        return self


# =============================================================================
# Role 06 — Nadia (Visual Designer)
# =============================================================================


class Palette(AIContract):
    background: HexColor = "#070B18"
    surface: HexColor = "#101827"
    primary: HexColor = "#6366F1"
    secondary: HexColor = "#22D3EE"
    accent: HexColor = "#F59E0B"
    text: HexColor = "#F8FAFC"
    muted: HexColor = "#94A3B8"
    success: HexColor = "#34D399"
    gradient_start: HexColor = "#0B1024"
    gradient_end: HexColor = "#1E1B4B"


class SceneVisual(AIContract):
    index: int = Field(ge=1, le=MAX_SCENES)
    icon: IconName = IconName.LIGHTBULB
    accent_color: HexColor = "#F59E0B"
    background_variant: BackgroundVariant = BackgroundVariant.AURORA
    visual_metaphor: str = Field(default="", max_length=200)

    @field_validator("icon", mode="before")
    @classmethod
    def normalize_icon(cls, value: object) -> IconName:
        return _coerce_icon(value)


class VisualDesignPlan(AIContract):
    palette: Palette = Field(default_factory=Palette)
    scenes: list[SceneVisual] = Field(min_length=MIN_SCENES, max_length=MAX_SCENES)
    typography_note: str = Field(default="", max_length=300)

    @model_validator(mode="after")
    def validate_scene_visuals(self) -> VisualDesignPlan:
        indices = [scene.index for scene in self.scenes]
        if indices != list(range(1, len(self.scenes) + 1)):
            raise ValueError("visual scene indices must be contiguous and start at 1")
        if len({scene.icon for scene in self.scenes}) < 5:
            raise ValueError("use at least 5 distinct icons across the video")
        return self


# =============================================================================
# Role 07 — Raka (Sound Designer)
# =============================================================================


class SfxCueDraft(AIContract):
    scene_index: int = Field(ge=1, le=MAX_SCENES)
    sfx: SfxName
    at_seconds: float = Field(ge=0.0, le=15.0)
    volume: float = Field(default=0.6, ge=0.0, le=1.0)
    reason: str = Field(default="", max_length=160)


class SoundDesignPlan(AIContract):
    bgm_mood: BgmMood = BgmMood.CURIOUS
    bgm_track: str = Field(default="curious.wav", pattern=BGM_TRACK_RE)
    bgm_volume: float = Field(default=0.18, ge=0.0, le=0.5)
    ducked_volume: float = Field(default=0.06, ge=0.0, le=0.3)
    sfx_cues: list[SfxCueDraft] = Field(default_factory=list, max_length=24)
    sound_note: str = Field(default="", max_length=300)

    @model_validator(mode="after")
    def validate_ducking(self) -> SoundDesignPlan:
        if self.ducked_volume > self.bgm_volume:
            raise ValueError("ducked_volume must be <= bgm_volume")
        return self


# =============================================================================
# Role 08 — Ayu (Voice Director)
# =============================================================================


class VoiceScene(AIContract):
    index: int = Field(ge=1, le=MAX_SCENES)
    speech_text: str = Field(min_length=10, max_length=600)
    emphasis_words: list[str] = Field(default_factory=list, max_length=6)
    pause_after_ms: int = Field(default=280, ge=120, le=800)
    rate: SpeechRate = "+0%"
    pitch: Literal["-4Hz", "-2Hz", "+0Hz", "+2Hz", "+4Hz"] = "+0Hz"

    @field_validator("speech_text")
    @classmethod
    def reject_markup(cls, value: str) -> str:
        if "<" in value or ">" in value:
            raise ValueError("speech_text must be plain text, not SSML/HTML")
        return value


class VoicePlan(AIContract):
    voice: Literal["id-ID-ArdiNeural"] = VOICE_NAME  # type: ignore[assignment]
    scenes: list[VoiceScene] = Field(min_length=MIN_SCENES, max_length=MAX_SCENES)
    pronunciation: dict[str, str] = Field(default_factory=dict)

    @model_validator(mode="after")
    def validate_voice_scenes(self) -> VoicePlan:
        indices = [scene.index for scene in self.scenes]
        if indices != list(range(1, len(self.scenes) + 1)):
            raise ValueError("voice scene indices must be contiguous and start at 1")
        return self


# =============================================================================
# Role 09 — Fajar (QA)
# =============================================================================


class QACheck(AIContract):
    name: str = Field(min_length=2, max_length=100)
    passed: bool
    detail: str = Field(default="", max_length=500)


class QAReport(AIContract):
    approved: bool
    checks: list[QACheck] = Field(default_factory=list, max_length=30)
    blocking_issues: list[str] = Field(default_factory=list, max_length=10)
    warnings: list[str] = Field(default_factory=list, max_length=10)


# =============================================================================
# Role 10 — Kevin (Social Media)
# =============================================================================


class PlatformMetadata(AIContract):
    title: str = Field(min_length=5, max_length=100)
    caption: str = Field(min_length=10, max_length=2200)
    hashtags: list[str] = Field(min_length=3, max_length=15)

    @field_validator("hashtags")
    @classmethod
    def normalize_hashtags(cls, values: list[str]) -> list[str]:
        normalized: list[str] = []
        for value in values:
            tag = value.strip()
            if not tag.startswith("#"):
                tag = "#" + tag
            tag = re.sub(r"\s+", "", tag)
            if len(tag) < 2:
                raise ValueError("hashtag cannot be empty")
            normalized.append(tag)
        if len(set(normalized)) != len(normalized):
            raise ValueError("hashtags must be unique")
        return normalized


class SocialMetadata(AIContract):
    youtube_shorts: PlatformMetadata
    tiktok: PlatformMetadata
    instagram_reels: PlatformMetadata
    thumbnail_text: str = Field(default="", max_length=40)
    pinned_comment: str = Field(default="", max_length=300)


# =============================================================================
# Final render contracts — consumed 1:1 by Remotion
# =============================================================================

class WordTimestamp(FinalContract):
    """A spoken word, timed relative to its scene's first frame."""

    word: str = Field(min_length=1, max_length=80)
    start_ms: int = Field(ge=0)
    end_ms: int = Field(ge=0)
    start_frame: int = Field(ge=0)
    end_frame: int = Field(ge=0)

    @model_validator(mode="after")
    def validate_word_timing(self) -> WordTimestamp:
        if self.end_ms < self.start_ms:
            raise ValueError("end_ms must be >= start_ms")
        if self.end_frame < self.start_frame:
            raise ValueError("end_frame must be >= start_frame")
        return self


class SceneSfxCue(FinalContract):
    name: SfxName
    frame: int = Field(ge=0)
    volume: float = Field(default=0.6, ge=0.0, le=1.0)


class StatBar(FinalContract):
    label: str = Field(default="", max_length=60)
    value: float = Field(default=0.0, ge=0.0, le=100.0)
    display_value: str = Field(default="", max_length=20)


class StatBlock(FinalContract):
    value: str = Field(default="", max_length=40)
    label: str = Field(default="", max_length=120)
    caption: str = Field(default="", max_length=200)
    bars: list[StatBar] = Field(default_factory=list, max_length=5)


class ComparisonSide(FinalContract):
    label: str = Field(default="", max_length=40)
    title: str = Field(default="", max_length=80)
    points: list[str] = Field(default_factory=list, max_length=4)


class ComparisonBlock(FinalContract):
    left: ComparisonSide = Field(default_factory=ComparisonSide)
    right: ComparisonSide = Field(default_factory=ComparisonSide)
    verdict: str = Field(default="", max_length=160)


class ProcessStep(FinalContract):
    title: str = Field(default="", max_length=60)
    description: str = Field(default="", max_length=180)
    icon: IconName = IconName.LIGHTBULB


class ProcessBlock(FinalContract):
    steps: list[ProcessStep] = Field(default_factory=list, max_length=4)


class QuoteBlock(FinalContract):
    text: str = Field(default="", max_length=300)
    attribution: str = Field(default="", max_length=120)
    stamp: str = Field(default="FAKTA", max_length=24)


class CtaBlock(FinalContract):
    question: str = Field(default="", max_length=200)
    prompt: str = Field(default="", max_length=160)
    keywords: list[str] = Field(default_factory=list, max_length=6)


class Scene(FinalContract):
    id: str = Field(pattern=r"^scene_[0-9]{2}$")
    index: int = Field(ge=1, le=MAX_SCENES)
    scene_template: SceneTemplate
    start_frame: int = Field(ge=0)
    duration_in_frames: int = Field(ge=90)
    narration: str = Field(min_length=1)
    headline: str = Field(default="", max_length=80)
    subheadline: str = Field(default="", max_length=120)
    icon: IconName = IconName.LIGHTBULB
    accent_color: HexColor = "#F59E0B"
    background_variant: BackgroundVariant = BackgroundVariant.AURORA
    transition_in: TransitionType = TransitionType.FADE
    transition_out: TransitionType = TransitionType.FADE
    bullets: list[str] = Field(default_factory=list, max_length=4)
    stat: StatBlock = Field(default_factory=StatBlock)
    comparison: ComparisonBlock = Field(default_factory=ComparisonBlock)
    process: ProcessBlock = Field(default_factory=ProcessBlock)
    quote: QuoteBlock = Field(default_factory=QuoteBlock)
    cta: CtaBlock = Field(default_factory=CtaBlock)
    sfx: list[SceneSfxCue] = Field(default_factory=list, max_length=6)
    words: list[WordTimestamp] = Field(default_factory=list)


class Theme(FinalContract):
    background: HexColor = "#070B18"
    surface: HexColor = "#101827"
    primary: HexColor = "#6366F1"
    secondary: HexColor = "#22D3EE"
    accent: HexColor = "#F59E0B"
    text: HexColor = "#F8FAFC"
    muted: HexColor = "#94A3B8"
    success: HexColor = "#34D399"
    gradient_start: HexColor = "#0B1024"
    gradient_end: HexColor = "#1E1B4B"
    font_family: str = Field(default="Plus Jakarta Sans", max_length=80)


class LayoutConfig(FinalContract):
    safe_area_top: int = Field(default=170, ge=0, le=500)
    safe_area_bottom: int = Field(default=300, ge=0, le=500)
    side_padding: int = Field(default=64, ge=0, le=200)


class SubtitleStyle(FinalContract):
    active_color: HexColor = "#FDE047"
    inactive_color: HexColor = "#F8FAFC"
    stroke_color: HexColor = "#020617"
    panel_color: HexColorAlpha = "#020617B3"
    font_size: int = Field(default=54, ge=32, le=80)
    max_words_per_line: int = Field(default=4, ge=2, le=6)
    bottom_offset: int = Field(default=300, ge=100, le=600)


class AudioConfig(FinalContract):
    voiceover_src: AudioPath = "audio/voiceover.wav"
    voiceover_volume: float = Field(default=1.0, ge=0.0, le=1.0)
    bgm_src: AudioPath = "bgm/curious.wav"
    bgm_volume: float = Field(default=0.18, ge=0.0, le=0.5)
    bgm_ducked_volume: float = Field(default=0.06, ge=0.0, le=0.3)
    duck_fade_frames: int = Field(default=18, ge=0, le=60)
    duration_ms: int = Field(default=0, ge=0)

    @model_validator(mode="after")
    def validate_ducking(self) -> AudioConfig:
        if self.bgm_ducked_volume > self.bgm_volume:
            raise ValueError("bgm_ducked_volume must be <= bgm_volume")
        return self


class RenderConfig(FinalContract):
    composition_id: str = Field(default=COMPOSITION_ID, max_length=60)
    fps: Literal[60] = 60
    width: Literal[1080] = 1080
    height: Literal[1920] = 1920
    codec: Literal["h264"] = "h264"
    crf: int = Field(default=18, ge=0, le=51)


class BundleMeta(FinalContract):
    schema_version: Literal["2.0.0"] = "2.0.0"
    pipeline_version: str = Field(default=PIPELINE_VERSION, max_length=20)
    topic: str = Field(min_length=3, max_length=200)
    title: str = Field(min_length=8, max_length=100)
    slug: Slug
    language: Literal["id-ID"] = "id-ID"
    fps: Literal[60] = 60
    width: Literal[1080] = 1080
    height: Literal[1920] = 1920
    total_duration_in_frames: int = Field(
        ge=MIN_TOTAL_FRAMES, le=MAX_TOTAL_FRAMES
    )
    total_duration_seconds: float = Field(
        ge=MIN_DURATION_SECONDS, le=MAX_DURATION_SECONDS
    )
    scene_count: int = Field(ge=MIN_SCENES, le=MAX_SCENES)
    word_count: int = Field(ge=MIN_WORDS, le=MAX_WORDS)
    generated_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC)
    )


class ProductionBundle(FinalContract):
    """The single JSON contract consumed by the locked Remotion project."""

    meta: BundleMeta
    render: RenderConfig = Field(default_factory=RenderConfig)
    theme: Theme = Field(default_factory=Theme)
    layout: LayoutConfig = Field(default_factory=LayoutConfig)
    subtitle: SubtitleStyle = Field(default_factory=SubtitleStyle)
    scenes: list[Scene] = Field(min_length=MIN_SCENES, max_length=MAX_SCENES)
    audio: AudioConfig = Field(default_factory=AudioConfig)
    social: SocialMetadata

    @model_validator(mode="after")
    def validate_timeline(self) -> ProductionBundle:
        if (self.meta.fps, self.meta.width, self.meta.height) != (
            self.render.fps,
            self.render.width,
            self.render.height,
        ):
            raise ValueError("meta and render format must match")

        expected_start = 0
        for expected_index, scene in enumerate(self.scenes, start=1):
            if scene.index != expected_index:
                raise ValueError(
                    f"scene {expected_index} has index {scene.index}"
                )
            if scene.id != f"scene_{expected_index:02d}":
                raise ValueError(
                    f"scene {expected_index} has id {scene.id!r}; "
                    f"expected 'scene_{expected_index:02d}'"
                )
            if scene.start_frame != expected_start:
                raise ValueError(
                    f"scene {expected_index} starts at {scene.start_frame}; "
                    f"expected {expected_start}"
                )

            previous_word_start = -1
            for word in scene.words:
                if word.start_frame < previous_word_start:
                    raise ValueError(
                        f"scene {expected_index} has unsorted word timestamps"
                    )
                if word.end_frame > scene.duration_in_frames:
                    raise ValueError(
                        f"scene {expected_index} has a word outside its duration"
                    )
                previous_word_start = word.start_frame

            for cue in scene.sfx:
                if cue.frame >= scene.duration_in_frames:
                    raise ValueError(
                        f"scene {expected_index} has an SFX cue outside its duration"
                    )

            expected_start += scene.duration_in_frames

        if expected_start != self.meta.total_duration_in_frames:
            raise ValueError(
                "scene durations do not sum to meta.total_duration_in_frames "
                f"({expected_start} != {self.meta.total_duration_in_frames})"
            )
        if not MIN_TOTAL_FRAMES <= expected_start <= MAX_TOTAL_FRAMES:
            raise ValueError(
                f"total duration {expected_start} frames is outside "
                f"{MIN_TOTAL_FRAMES}-{MAX_TOTAL_FRAMES}"
            )
        if self.meta.scene_count != len(self.scenes):
            raise ValueError("meta.scene_count does not match scenes length")
        if self.scenes[0].scene_template != SceneTemplate.HOOK_KINETIC:
            raise ValueError("scene 1 must be hook_kinetic")
        if self.scenes[-1].scene_template != SceneTemplate.DISCUSSION_CTA:
            raise ValueError("the final scene must be discussion_cta")
        if len({scene.scene_template for scene in self.scenes}) < 5:
            raise ValueError("final bundle must use at least 5 distinct templates")

        total_words = sum(word_count(scene.narration) for scene in self.scenes)
        if total_words != self.meta.word_count:
            raise ValueError(
                f"meta.word_count is {self.meta.word_count}, actual is {total_words}"
            )
        if not MIN_WORDS <= total_words <= MAX_WORDS:
            raise ValueError(
                f"narration must contain {MIN_WORDS}-{MAX_WORDS} words; "
                f"got {total_words}"
            )

        expected_seconds = expected_start / FPS
        if abs(self.meta.total_duration_seconds - expected_seconds) > 0.05:
            raise ValueError(
                "meta.total_duration_seconds does not match total frames"
            )
        return self


# =============================================================================
# Helpers used by the normalizer and QA role
# =============================================================================


def template_content_issues(scene: Scene) -> list[str]:
    """Return human-readable issues for the template's required content."""
    issues: list[str] = []
    template = scene.scene_template

    if template in (SceneTemplate.HOOK_KINETIC, SceneTemplate.HERO_SPOTLIGHT) and not (
        scene.headline
    ):
        issues.append(f"{template.value}: headline is empty")

    if template == SceneTemplate.DATA_COUNTER:
        if not scene.stat.value:
            issues.append("data_counter: stat.value is empty")
        if not scene.stat.label:
            issues.append("data_counter: stat.label is empty")
        if not scene.stat.bars:
            issues.append("data_counter: at least one bar is required")

    if template == SceneTemplate.SPLIT_COMPARE:
        if not scene.comparison.left.title or not scene.comparison.right.title:
            issues.append("split_compare: both side titles are required")
        if len(scene.comparison.left.points) < 2:
            issues.append("split_compare: left side needs at least 2 points")
        if len(scene.comparison.right.points) < 2:
            issues.append("split_compare: right side needs at least 2 points")

    if template == SceneTemplate.PROCESS_FLOW and not 2 <= len(
        scene.process.steps
    ) <= 4:
        issues.append("process_flow: 2-4 steps are required")

    if template == SceneTemplate.CALLOUT_QUOTE and not scene.quote.text:
        issues.append("callout_quote: quote.text is empty")

    if template == SceneTemplate.DISCUSSION_CTA and not scene.cta.question:
        issues.append("discussion_cta: cta.question is empty")

    return issues

