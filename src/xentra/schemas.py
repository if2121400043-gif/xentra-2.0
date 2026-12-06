"""Xentra Project 2.0 — Pydantic v2 data contracts.

Design rules
------------
1. AI-facing models are deliberately lenient: ``extra="ignore"`` and complete
   defaults. They describe what a role must return, not what the renderer sees.
2. ``ProductionBundle`` is strict: ``extra="forbid"`` and a fully validated
   timeline. It is the only contract consumed by Remotion.
3. JSON is snake_case end-to-end. TypeScript mirrors these names 1:1, so there
   is no mapping layer that can silently drift.
4. Frame values are integers at 30 FPS. Word timestamps inside a scene are
   relative to that scene's first frame.
"""

from __future__ import annotations

import logging
import re
from collections import Counter
from collections.abc import Mapping
from datetime import UTC, datetime
from enum import Enum
from typing import Annotated, Any, Literal, TypeVar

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

FPS = 30
WIDTH = 1080
HEIGHT = 1920

MIN_DURATION_SECONDS = 110
MAX_DURATION_SECONDS = 120
MIN_TOTAL_FRAMES = MIN_DURATION_SECONDS * FPS  # 3_300
MAX_TOTAL_FRAMES = MAX_DURATION_SECONDS * FPS  # 3_600

MIN_SCENES = 15
MAX_SCENES = 18
MIN_WORDS = 230
MAX_WORDS = 265
TARGET_WORDS = 248

# Each scene holds its narration plus a short silent tail. The same duration is
# used as the gap between scene WAVs, so every scene's audio starts exactly when
# its visuals start. Changing one without the other breaks karaoke sync.
SCENE_TAIL_FRAMES = 6
SCENE_GAP_MS = round(SCENE_TAIL_FRAMES * 1000 / FPS)  # 200 ms

# A voiceover WAV contains (n-1) scene gaps, while the video contains n scene
# tails. The extra final tail means the WAV must end one tail before the hard
# 120s ceiling, otherwise the builder would have to steal tail frames from
# earlier scenes and drift out of sync.
MAX_VOICEOVER_FRAMES = MAX_TOTAL_FRAMES - SCENE_TAIL_FRAMES  # 3_594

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


class InfographicCardKind(str, Enum):
    """Editorial 2D infographic card modules with progressive staggered reveal."""

    RECEIPT_STAMP = "receipt_stamp"
    NUMBER_GRID = "number_grid"
    TWO_COLUMN_COMPARE = "two_column_compare"
    FORMULA_FLOW = "formula_flow"
    ICON_COLUMNS = "icon_columns"
    STAT_CALLOUT = "stat_callout"
    QUIZ_CTA = "quiz_cta"
    SOCIAL_POST = "social_post"
    MIND_MAP = "mind_map"
    TIMELINE_FLOW = "timeline_flow"


class SceneLayoutKind(str, Enum):
    """Story-driven dynamic composition layouts for 2D editorial scenes."""

    HERO_ILLUSTRATION = "hero_illustration"
    CHARACTER_REACTION = "character_reaction"
    PROGRESSIVE_DIAGRAM = "progressive_diagram"
    SPLIT_COMPARISON = "split_comparison"
    STAT_SPOTLIGHT = "stat_spotlight"
    INTERACTIVE_CTA = "interactive_cta"


LayoutMode = SceneLayoutKind


class MotionBeat(str, Enum):
    """Primary 2D vector motion emphasis for a scene."""

    ENTER_REVEAL = "enter_reveal"
    HIGHLIGHT_SWEEP = "highlight_sweep"
    STEP_STAGGER = "step_stagger"
    STAMP_SLAM = "stamp_slam"
    COUNT_UP = "count_up"
    LINE_DRAW = "line_draw"


class CharacterPose(str, Enum):
    """Modular 2D editorial vector character poses."""

    NONE = "none"
    NEUTRAL = "neutral"
    EXPLAINING = "explaining"
    SURPRISED = "surprised"
    CONFIDENT = "confident"
    POINTING = "pointing"
    CELEBRATING = "celebrating"


PresenterPose = CharacterPose


class ActionSceneKind(str, Enum):
    """Multi-character & situational 2D vector action scenes matching narration."""

    NONE = "none"
    HANDSHAKE = "handshake"
    GREETING_WAVE = "greeting_wave"
    TEAM_DISCUSSION = "team_discussion"
    WORKING_DESK = "working_desk"
    TEACHING_BOARD = "teaching_board"
    DOCTOR_CHECKUP = "doctor_checkup"
    CASHIER_PAYMENT = "cashier_payment"
    PHONE_SCROLLING = "phone_scrolling"
    SLEEP_BED = "sleep_bed"
    THINKING_QUESTION = "thinking_question"
    WALKING_TOGETHER = "walking_together"
    EATING_COFFEE = "eating_coffee"
    READING_STUDY = "reading_study"
    EXERCISING = "exercising"
    HELPING_HAND = "helping_hand"
    LISTENING_EMPATHY = "listening_empathy"
    CONFLICT_DEBATE = "conflict_debate"
    CELEBRATING_GROUP = "celebrating_group"


class ContextPropMood(str, Enum):
    """Visual mood/state for the 2D context illustration."""

    NORMAL = "normal"
    ALERT = "alert"
    SUCCESS = "success"


class ColumnTone(str, Enum):
    """Semantic color role for comparison columns, badges, and stamps."""

    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    WARNING = "warning"


class ContextPropKind(str, Enum):
    """Concrete 2D editorial vector prop library plus ``custom`` SVG layers."""

    CUSTOM = "custom"
    COIN_LEDGER = "coin_ledger"
    NETWORK_NODES = "network_nodes"
    BRAIN_SLEEP = "brain_sleep"
    BED_NIGHT = "bed_night"
    TRAIN_RAIL = "train_rail"
    THERMOMETER_HEAT = "thermometer_heat"
    BATTERY_ENERGY = "battery_energy"
    SHIELD_LOCK = "shield_lock"
    CHART_TREND = "chart_trend"
    CLOCK_TIMER = "clock_timer"
    DOCUMENT_RECEIPT = "document_receipt"
    COFFEE_CUP = "coffee_cup"
    MICROSCOPE_LAB = "microscope_lab"
    HEART_PULSE = "heart_pulse"
    VOLCANO_MOUNTAIN = "volcano_mountain"
    SUN_SOLAR = "sun_solar"
    WATER_WAVE = "water_wave"
    LEAF_NATURE = "leaf_nature"
    SMARTPHONE_CHAT = "smartphone_chat"
    LIGHTBULB_IDEA = "lightbulb_idea"
    SCALE_BALANCE = "scale_balance"
    SERVER_RACK = "server_rack"
    WARNING_ALERT = "warning_alert"
    COMPASS_MAP = "compass_map"
    ROCKET_LAUNCH = "rocket_launch"
    GLOBE_EARTH = "globe_earth"
    FACTORY_GEAR = "factory_gear"
    MAGNIFYING_GLASS = "magnifying_glass"
    MEGAPHONE_VOICE = "megaphone_voice"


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


class CanvasTone(str, Enum):
    """Light textured paper tones for the Flat 2D Editorial canvas."""

    PAPER = "paper"
    CREAM = "cream"
    MINT = "mint"
    SKY = "sky"
    SAND = "sand"
    BLUSH = "blush"
    SAGE = "sage"


class Motif(str, Enum):
    """Subtle editorial paper motifs behind the stage."""

    NONE = "none"
    DOTS = "dots"
    GRID = "grid"
    RINGS = "rings"
    WAVES = "waves"
    BURST = "burst"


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

    # Topic vocabulary — animals and nature
    BIRD = "Bird"
    FISH = "Fish"
    BUG = "Bug"
    PAW_PRINT = "PawPrint"
    TURTLE = "Turtle"
    SNAIL = "Snail"
    SQUIRREL = "Squirrel"
    RABBIT = "Rabbit"
    TREE_PALM = "TreePalm"
    MOUNTAIN = "Mountain"
    WAVES = "Waves"
    SPROUT = "Sprout"
    FLOWER_2 = "Flower2"
    SHELL = "Shell"
    FEATHER = "Feather"
    LEAFY_GREEN = "LeafyGreen"
    WHEAT = "Wheat"
    DROPLET = "Droplet"
    SNOWFLAKE = "Snowflake"
    CLOUD_RAIN = "CloudRain"
    SUNRISE = "Sunrise"
    MOON_STAR = "MoonStar"
    THERMOMETER_SUN = "ThermometerSun"

    # Topic vocabulary — science, body, and health
    MICROSCOPE = "Microscope"
    DNA = "Dna"
    BONE = "Bone"
    SKULL = "Skull"
    STETHOSCOPE = "Stethoscope"
    SYRINGE = "Syringe"
    TEST_TUBE = "TestTube"
    BEAKER = "Beaker"
    RADIATION = "Radiation"
    ORBIT = "Orbit"
    TELESCOPE = "Telescope"

    # Topic vocabulary — technology
    CIRCUIT_BOARD = "CircuitBoard"
    DATABASE = "Database"
    SERVER = "Server"
    BOT = "Bot"

    # Topic vocabulary — food
    UTENSILS = "Utensils"
    BEEF = "Beef"
    COOKING_POT = "CookingPot"
    EGG_FRIED = "EggFried"
    PIZZA = "Pizza"
    CANDY = "Candy"
    MILK = "Milk"
    CARROT = "Carrot"
    CHERRY = "Cherry"
    GRAPE = "Grape"
    BANANA = "Banana"
    DRUMSTICK = "Drumstick"
    SANDWICH = "Sandwich"
    SALAD = "Salad"
    SOUP = "Soup"
    CAKE_SLICE = "CakeSlice"
    ICE_CREAM_BOWL = "IceCreamBowl"
    CUP_SODA = "CupSoda"

    # Topic vocabulary — places and travel
    MAP = "Map"
    BUILDING_2 = "Building2"
    LANDMARK = "Landmark"
    SHIP = "Ship"
    SAILBOAT = "Sailboat"
    TENT = "Tent"

    # Topic vocabulary — symbols and signals
    ALERT_TRIANGLE = "AlertTriangle"
    INFO = "Info"
    HAND = "Hand"
    FOOTPRINTS = "Footprints"


_ICON_FALLBACKS = (
    IconName.SPARKLES,
    IconName.LIGHTBULB,
    IconName.TARGET,
    IconName.EYE,
    IconName.ZAP,
    IconName.HEART,
)

_ICON_SYNONYMS: dict[str, IconName] = {
    "anatomy": IconName.BRAIN,
    "aroma": IconName.WIND,
    "baby": IconName.HEART,
    "birth": IconName.EGG,
    "bug": IconName.BUG,
    "dna": IconName.DNA,
    "drops": IconName.DROPLETS,
    "fish": IconName.FISH,
    "footprint": IconName.FOOTPRINTS,
    "footprints": IconName.FOOTPRINTS,
    "gender": IconName.HEART,
    "greet": IconName.MESSAGE_CIRCLE,
    "greeting": IconName.MESSAGE_CIRCLE,
    "hamburger": IconName.SANDWICH,
    "handshake": IconName.USERS,
    "happy": IconName.SUN,
    "lizard": IconName.TURTLE,
    "lungs": IconName.HEART_PULSE,
    "microscope": IconName.MICROSCOPE,
    "mountain": IconName.MOUNTAIN,
    "neuron": IconName.BRAIN,
    "neurons": IconName.BRAIN,
    "nose": IconName.WIND,
    "office": IconName.BRIEFCASE,
    "paw": IconName.PAW_PRINT,
    "pawprint": IconName.PAW_PRINT,
    "rain": IconName.CLOUD_RAIN,
    "raindrop": IconName.DROPLET,
    "reptile": IconName.TURTLE,
    "ruler": IconName.SCALE,
    "scent": IconName.WIND,
    "seedling": IconName.SPROUT,
    "smell": IconName.WIND,
    "smile": IconName.SPARKLES,
    "snow": IconName.SNOWFLAKE,
    "soil": IconName.MOUNTAIN,
    "splash": IconName.DROPLETS,
    "sprout": IconName.SPROUT,
    "stethoscope": IconName.STETHOSCOPE,
    "synapse": IconName.ACTIVITY,
    "team": IconName.USERS,
    "tree": IconName.TREE_PALM,
    "treepine": IconName.TREE_PALM,
    "utensils": IconName.UTENSILS,
    "volcano": IconName.MOUNTAIN,
    "weight": IconName.SCALE,
    "worm": IconName.BUG,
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


EnumT = TypeVar("EnumT", bound=Enum)


def _coerce_enum(
    value: object,
    enum_cls: type[EnumT],
    default: EnumT,
    aliases: dict[str, str] | None = None,
) -> EnumT:
    """Normalize enum-like AI output instead of failing the whole role."""
    if isinstance(value, enum_cls):
        return value
    key = re.sub(r"[^a-z0-9]+", "_", str(value or "").strip().lower()).strip("_")
    if aliases and key in aliases:
        key = aliases[key]
    try:
        return enum_cls(key)
    except ValueError:
        logger.warning(
            "Invalid %s %r; using %s",
            enum_cls.__name__,
            value,
            default.value,
        )
        return default


_CANVAS_TONE_ALIASES = {
    "warm": "paper",
    "grey": "paper",
    "gray": "paper",
    "light": "paper",
    "off_white": "cream",
    "green": "mint",
    "teal": "mint",
    "blue": "sky",
    "lilac": "sky",
    "lavender": "sky",
    "purple": "sky",
    "yellow": "sand",
    "gold": "sand",
    "pink": "blush",
    "rose": "blush",
}

_MOTIF_ALIASES = {
    "none": "none",
    "plain": "none",
    "dot": "dots",
    "spots": "dots",
    "lines": "grid",
    "squares": "grid",
    "circle": "rings",
    "ring": "rings",
    "wave": "waves",
    "rays": "burst",
    "spark": "burst",
}

_CHARACTER_POSE_ALIASES = {
    "none": "none",
    "idle": "neutral",
    "standing": "neutral",
    "think": "neutral",
    "thinking": "neutral",
    "explain": "explaining",
    "surprised": "surprised",
    "panicked": "surprised",
    "panic": "surprised",
    "shocked": "surprised",
    "worried": "surprised",
    "present": "confident",
    "presenting": "confident",
    "happy": "confident",
    "point": "pointing",
    "pointing": "pointing",
    "showing_proof": "pointing",
    "proof": "pointing",
    "phone": "pointing",
    "card": "pointing",
    "wave": "celebrating",
    "waving": "celebrating",
    "celebrate": "celebrating",
    "cta": "celebrating",
}

_SCENE_LAYOUT_ALIASES = {
    "hero": "hero_illustration",
    "hero_stage": "hero_illustration",
    "story_panel": "hero_illustration",
    "character": "character_reaction",
    "presenter": "character_reaction",
    "presenter_spotlight": "character_reaction",
    "diagram": "progressive_diagram",
    "progressive": "progressive_diagram",
    "split_editorial": "progressive_diagram",
    "infographic": "progressive_diagram",
    "infographic_focus": "progressive_diagram",
    "card_focus": "progressive_diagram",
    "compare": "split_comparison",
    "split": "split_comparison",
    "split_compare": "split_comparison",
    "stat": "stat_spotlight",
    "data": "stat_spotlight",
    "quiz": "interactive_cta",
    "quiz_stage": "interactive_cta",
    "cta": "interactive_cta",
}

_MOTION_BEAT_ALIASES = {
    "reveal": "enter_reveal",
    "enter": "enter_reveal",
    "highlight": "highlight_sweep",
    "sweep": "highlight_sweep",
    "stagger": "step_stagger",
    "steps": "step_stagger",
    "stamp": "stamp_slam",
    "slam": "stamp_slam",
    "count": "count_up",
    "counter": "count_up",
    "draw": "line_draw",
    "line": "line_draw",
}

_CARD_KIND_ALIASES = {
    "receipt": "receipt_stamp",
    "stamp": "receipt_stamp",
    "callout_quote": "receipt_stamp",
    "grid": "number_grid",
    "matrix": "number_grid",
    "compare": "two_column_compare",
    "split_compare": "two_column_compare",
    "formula": "formula_flow",
    "process_flow": "formula_flow",
    "columns": "icon_columns",
    "pillars": "icon_columns",
    "hero_spotlight": "icon_columns",
    "stat": "stat_callout",
    "data_counter": "stat_callout",
    "quiz": "quiz_cta",
    "discussion_cta": "quiz_cta",
    "social": "social_post",
    "viral": "social_post",
    "post": "social_post",
    "fact_check": "social_post",
    "mindmap": "mind_map",
    "network": "mind_map",
    "nodes": "mind_map",
    "relation": "mind_map",
    "timeline": "timeline_flow",
    "chronology": "timeline_flow",
    "kronologi": "timeline_flow",
}

_ACTION_SCENE_ALIASES = {
    "shake_hands": "handshake",
    "shaking_hands": "handshake",
    "salaman": "handshake",
    "bersalaman": "handshake",
    "jabat_tangan": "handshake",
    "deal": "handshake",
    "greeting": "greeting_wave",
    "greet": "greeting_wave",
    "wave": "greeting_wave",
    "menyapa": "greeting_wave",
    "sapaan": "greeting_wave",
    "smile": "greeting_wave",
    "discussion": "team_discussion",
    "meeting": "team_discussion",
    "diskusi": "team_discussion",
    "team": "team_discussion",
    "desk": "working_desk",
    "office": "working_desk",
    "work": "working_desk",
    "laptop": "working_desk",
    "kantor": "working_desk",
    "teach": "teaching_board",
    "present": "teaching_board",
    "explain": "teaching_board",
    "whiteboard": "teaching_board",
    "doctor": "doctor_checkup",
    "hospital": "doctor_checkup",
    "nicu": "doctor_checkup",
    "dokter": "doctor_checkup",
    "cashier": "cashier_payment",
    "pay": "cashier_payment",
    "bayar": "cashier_payment",
    "kasir": "cashier_payment",
    "phone": "phone_scrolling",
    "smartphone": "phone_scrolling",
    "social_media": "phone_scrolling",
    "hp": "phone_scrolling",
    "sleep": "sleep_bed",
    "bed": "sleep_bed",
    "tidur": "sleep_bed",
    "think": "thinking_question",
    "confused": "thinking_question",
    "bingung": "thinking_question",
    "walk": "walking_together",
    "jalan": "walking_together",
    "coffee": "eating_coffee",
    "cafe": "eating_coffee",
    "kopi": "eating_coffee",
    "read": "reading_study",
    "study": "reading_study",
    "belajar": "reading_study",
    "exercise": "exercising",
    "run": "exercising",
    "olahraga": "exercising",
    "help": "helping_hand",
    "bantu": "helping_hand",
    "listen": "listening_empathy",
    "empathy": "listening_empathy",
    "empati": "listening_empathy",
    "debate": "conflict_debate",
    "argue": "conflict_debate",
    "konflik": "conflict_debate",
    "celebrate": "celebrating_group",
    "party": "celebrating_group",
}

_PROP_MOOD_ALIASES = {
    "default": "normal",
    "blue": "normal",
    "neutral": "normal",
    "warning": "alert",
    "danger": "alert",
    "red": "alert",
    "risk": "alert",
    "positive": "success",
    "green": "success",
    "ok": "success",
}

_COLUMN_TONE_ALIASES = {
    "green": "positive",
    "emerald": "positive",
    "good": "positive",
    "red": "negative",
    "coral": "negative",
    "bad": "negative",
    "risk": "negative",
    "blue": "neutral",
    "info": "neutral",
    "gold": "warning",
    "yellow": "warning",
}

_PROP_KIND_ALIASES = {
    "bitcoin": "coin_ledger",
    "coin": "coin_ledger",
    "money": "coin_ledger",
    "blockchain": "network_nodes",
    "network": "network_nodes",
    "brain": "brain_sleep",
    "sleep": "bed_night",
    "bed": "bed_night",
    "train": "train_rail",
    "rail": "train_rail",
    "heat": "thermometer_heat",
    "temperature": "thermometer_heat",
    "battery": "battery_energy",
    "energy": "battery_energy",
    "shield": "shield_lock",
    "lock": "shield_lock",
    "security": "shield_lock",
    "chart": "chart_trend",
    "graph": "chart_trend",
    "clock": "clock_timer",
    "timer": "clock_timer",
    "document": "document_receipt",
    "receipt": "document_receipt",
    "coffee": "coffee_cup",
    "microscope": "microscope_lab",
    "lab": "microscope_lab",
    "heart": "heart_pulse",
    "volcano": "volcano_mountain",
    "mountain": "volcano_mountain",
    "sun": "sun_solar",
    "water": "water_wave",
    "ocean": "water_wave",
    "leaf": "leaf_nature",
    "plant": "leaf_nature",
    "phone": "smartphone_chat",
    "smartphone": "smartphone_chat",
    "idea": "lightbulb_idea",
    "lightbulb": "lightbulb_idea",
    "scale": "scale_balance",
    "balance": "scale_balance",
    "server": "server_rack",
    "alert": "warning_alert",
    "warning": "warning_alert",
    "compass": "compass_map",
    "map": "compass_map",
    "rocket": "rocket_launch",
    "globe": "globe_earth",
    "earth": "globe_earth",
    "gear": "factory_gear",
    "factory": "factory_gear",
    "search": "magnifying_glass",
    "megaphone": "megaphone_voice",
}


_COLOR_NAMES = {
    "black": "#1E242B",
    "ink": "#1E242B",
    "navy": "#1D2B36",
    "white": "#FFFFFF",
    "cream": "#FAF7F0",
    "paper": "#EAECE8",
    "gray": "#8A9299",
    "grey": "#8A9299",
    "silver": "#C0C6CC",
    "brown": "#7A5236",
    "tan": "#C8A678",
    "sand": "#D5CEC3",
    "red": "#E05246",
    "coral": "#E05246",
    "orange": "#E07A3F",
    "amber": "#F4B844",
    "gold": "#F4B844",
    "yellow": "#F4B844",
    "green": "#1A9E75",
    "emerald": "#1A9E75",
    "teal": "#1A9E75",
    "blue": "#3B78B8",
    "purple": "#6B4F9E",
    "pink": "#D98BA6",
}


def _coerce_hex_color(value: object, default: str = "#3B78B8") -> str:
    text = str(value or "").strip().lower().replace(" ", "_")
    if text in _COLOR_NAMES:
        return _COLOR_NAMES[text]
    if re.fullmatch(r"#?[0-9a-f]{6}", text):
        return "#" + text.lstrip("#").upper()
    if re.fullmatch(r"#?[0-9a-f]{3}", text):
        digits = text.lstrip("#")
        return "#" + "".join(ch * 2 for ch in digits).upper()
    return default


def _coerce_svg_paint(value: object, default: str = "#3B78B8") -> str:
    text = str(value or "").strip().lower()
    if text == "none":
        return "none"
    return _coerce_hex_color(value, default)


def _clamp_float(value: object, low: float, high: float, default: float) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return default
    if number != number:  # NaN
        return default
    return max(low, min(high, number))


def _clamp_int(value: object, low: int, high: int, default: int) -> int:
    try:
        number = int(round(float(value)))
    except (TypeError, ValueError):
        return default
    return max(low, min(high, number))


def _clip_str(value: object, max_len: int) -> str:
    return str(value or "").strip()[:max_len]


def _clip_list(value: object, max_items: int) -> list[Any]:
    if not isinstance(value, (list, tuple)):
        return []
    return list(value)[:max_items]


def coerce_canvas_tone(value: object) -> CanvasTone:
    return _coerce_enum(
        value,
        CanvasTone,
        CanvasTone.PAPER,
        _CANVAS_TONE_ALIASES,
    )


def coerce_motif(value: object) -> Motif:
    return _coerce_enum(value, Motif, Motif.DOTS, _MOTIF_ALIASES)


def coerce_presenter_pose(value: object) -> CharacterPose:
    return _coerce_enum(
        value,
        CharacterPose,
        CharacterPose.NEUTRAL,
        _CHARACTER_POSE_ALIASES,
    )


coerce_character_pose = coerce_presenter_pose


def coerce_action_scene(value: object) -> ActionSceneKind:
    return _coerce_enum(
        value,
        ActionSceneKind,
        ActionSceneKind.NONE,
        _ACTION_SCENE_ALIASES,
    )


def coerce_layout_mode(value: object) -> SceneLayoutKind:
    return _coerce_enum(
        value,
        SceneLayoutKind,
        SceneLayoutKind.PROGRESSIVE_DIAGRAM,
        _SCENE_LAYOUT_ALIASES,
    )


coerce_scene_layout = coerce_layout_mode


def coerce_motion_beat(value: object) -> MotionBeat:
    return _coerce_enum(
        value,
        MotionBeat,
        MotionBeat.ENTER_REVEAL,
        _MOTION_BEAT_ALIASES,
    )


def coerce_card_kind(value: object) -> InfographicCardKind:
    return _coerce_enum(
        value,
        InfographicCardKind,
        InfographicCardKind.STAT_CALLOUT,
        _CARD_KIND_ALIASES,
    )


def coerce_prop_mood(value: object) -> ContextPropMood:
    return _coerce_enum(
        value,
        ContextPropMood,
        ContextPropMood.NORMAL,
        _PROP_MOOD_ALIASES,
    )


def coerce_column_tone(value: object) -> ColumnTone:
    return _coerce_enum(
        value,
        ColumnTone,
        ColumnTone.NEUTRAL,
        _COLUMN_TONE_ALIASES,
    )


def coerce_prop_kind(value: object) -> ContextPropKind:
    return _coerce_enum(
        value,
        ContextPropKind,
        ContextPropKind.CUSTOM,
        _PROP_KIND_ALIASES,
    )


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

    @field_validator("label", mode="before")
    @classmethod
    def clip_label(cls, value: object) -> str:
        return _clip_str(value, 60) or "Data"

    @field_validator("value", mode="before")
    @classmethod
    def clamp_value(cls, value: object) -> float:
        return _clamp_float(value, 0.0, 100.0, 50.0)

    @field_validator("display_value", mode="before")
    @classmethod
    def clip_display_value(cls, value: object) -> str:
        return _clip_str(value, 20)


class ProcessStepDraft(AIContract):
    title: str = Field(min_length=2, max_length=60)
    description: str = Field(default="", max_length=180)
    icon: IconName = IconName.LIGHTBULB

    @field_validator("title", mode="before")
    @classmethod
    def clip_title(cls, value: object) -> str:
        text = _clip_str(value, 60)
        return text if len(text) >= 2 else "Langkah"

    @field_validator("description", mode="before")
    @classmethod
    def clip_description(cls, value: object) -> str:
        return _clip_str(value, 180)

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
    bullets: list[str] = Field(default_factory=list, max_length=4)

    # Chapter & source metadata
    chapter_kicker: str = Field(default="", max_length=32)
    chapter_title: str = Field(default="", max_length=60)
    source_note: str = Field(default="", max_length=120)

    # data_counter / stat_callout
    stat_value: str = Field(default="", max_length=40)
    stat_label: str = Field(default="", max_length=120)
    stat_caption: str = Field(default="", max_length=200)
    stat_bars: list[StatBarDraft] = Field(default_factory=list, max_length=5)

    # split_compare / two_column_compare
    compare_left_label: str = Field(default="", max_length=40)
    compare_left_title: str = Field(default="", max_length=80)
    compare_left_tone: ColumnTone = ColumnTone.NEGATIVE
    compare_left_points: list[str] = Field(default_factory=list, max_length=4)
    compare_right_label: str = Field(default="", max_length=40)
    compare_right_title: str = Field(default="", max_length=80)
    compare_right_tone: ColumnTone = ColumnTone.POSITIVE
    compare_right_points: list[str] = Field(default_factory=list, max_length=4)
    compare_verdict: str = Field(default="", max_length=160)

    # process_flow / formula_flow
    process_steps: list[ProcessStepDraft] = Field(default_factory=list, max_length=4)

    # callout_quote / receipt_stamp
    quote_text: str = Field(default="", max_length=300)
    quote_attribution: str = Field(default="", max_length=120)
    quote_stamp: str = Field(default="", max_length=24)

    # discussion_cta / quiz_cta
    cta_question: str = Field(default="", max_length=200)
    cta_prompt: str = Field(default="", max_length=160)
    cta_keywords: list[str] = Field(default_factory=list, max_length=6)

    @field_validator("estimated_seconds", mode="before")
    @classmethod
    def clamp_estimated_seconds(cls, value: object) -> float:
        return _clamp_float(value, 2.5, 15.0, 7.2)

    @field_validator("chapter_kicker", mode="before")
    @classmethod
    def clip_chapter_kicker(cls, value: object) -> str:
        return _clip_str(value, 32)

    @field_validator("chapter_title", mode="before")
    @classmethod
    def clip_chapter_title(cls, value: object) -> str:
        return _clip_str(value, 60)

    @field_validator("source_note", "subheadline", "stat_label", "quote_attribution", mode="before")
    @classmethod
    def clip_scene_note(cls, value: object) -> str:
        return _clip_str(value, 120)

    @field_validator("quote_stamp", mode="before")
    @classmethod
    def clip_quote_stamp(cls, value: object) -> str:
        return _clip_str(value, 24)

    @field_validator("stat_value", "compare_left_label", "compare_right_label", mode="before")
    @classmethod
    def clip_40(cls, value: object) -> str:
        return _clip_str(value, 40)

    @field_validator("headline", "compare_left_title", "compare_right_title", mode="before")
    @classmethod
    def clip_80(cls, value: object) -> str:
        return _clip_str(value, 80)

    @field_validator("compare_verdict", "cta_prompt", mode="before")
    @classmethod
    def clip_160(cls, value: object) -> str:
        return _clip_str(value, 160)

    @field_validator("stat_caption", "cta_question", mode="before")
    @classmethod
    def clip_200(cls, value: object) -> str:
        return _clip_str(value, 200)

    @field_validator("quote_text", mode="before")
    @classmethod
    def clip_300(cls, value: object) -> str:
        return _clip_str(value, 300)

    @field_validator("visual_intent", mode="before")
    @classmethod
    def clip_visual_intent(cls, value: object) -> str:
        text = _clip_str(value, 400)
        return text if len(text) >= 10 else "Adegan kartun 2D editorial sesuai narasi"

    @field_validator("bullets", "compare_left_points", "compare_right_points", "process_steps", mode="before")
    @classmethod
    def cap_4_list(cls, value: object) -> list[Any]:
        return _clip_list(value, 4)

    @field_validator("stat_bars", mode="before")
    @classmethod
    def cap_5_list(cls, value: object) -> list[Any]:
        return _clip_list(value, 5)

    @field_validator("cta_keywords", mode="before")
    @classmethod
    def cap_6_list(cls, value: object) -> list[Any]:
        return _clip_list(value, 6)

    @field_validator("compare_left_tone", "compare_right_tone", mode="before")
    @classmethod
    def normalize_column_tone(cls, value: object) -> ColumnTone:
        return coerce_column_tone(value)

    @field_validator("headline")
    @classmethod
    def limit_headline_words(cls, value: str) -> str:
        if word_count(value) > 9:
            return " ".join(value.split()[:9])[:80]
        return value

    @field_validator("subheadline")
    @classmethod
    def limit_subheadline_words(cls, value: str) -> str:
        if value and word_count(value) > 14:
            return " ".join(value.split()[:14])[:120]
        return value

    @model_validator(mode="after")
    def require_template_content(self) -> StoryboardScene:
        template = self.scene_template

        if template == SceneTemplate.DATA_COUNTER and self.stat_value and not self.stat_label:
            self.stat_label = self.headline[:120]

        if template == SceneTemplate.SPLIT_COMPARE:
            if not self.compare_left_title:
                self.compare_left_title = "Sisi Pertama"
            if not self.compare_right_title:
                self.compare_right_title = "Sisi Kedua"
            if len(self.compare_left_points) < 2:
                fallback_left = [b for b in self.bullets[:2] if b] or [
                    self.subheadline or self.headline,
                    "Aspek awal sesuai konteks",
                ]
                while len(fallback_left) < 2:
                    fallback_left.append(self.headline)
                self.compare_left_points = fallback_left[:4]
            if len(self.compare_right_points) < 2:
                fallback_right = [b for b in self.bullets[1:3] if b] or [
                    self.headline,
                    "Dampak lanjutan sesuai konteks",
                ]
                while len(fallback_right) < 2:
                    fallback_right.append(self.subheadline or self.headline)
                self.compare_right_points = fallback_right[:4]

        if template == SceneTemplate.PROCESS_FLOW and len(self.process_steps) < 2:
            steps = [
                ProcessStepDraft(title=b[:60] or f"Tahap {idx}")
                for idx, b in enumerate(self.bullets[:3], start=1)
                if b
            ]
            while len(steps) < 2:
                idx = len(steps) + 1
                steps.append(
                    ProcessStepDraft(
                        title=(self.headline if idx == 1 else (self.subheadline or self.headline))[:60]
                    )
                )
            self.process_steps = steps[:4]

        if template == SceneTemplate.CALLOUT_QUOTE and not self.quote_text:
            self.quote_text = (self.subheadline or self.headline)[:300]

        if template == SceneTemplate.DISCUSSION_CTA and not self.cta_question:
            self.cta_question = self.headline[:200]

        return self


STORYBOARD_TEMPLATE_CAP = 4

_STORYBOARD_MIDDLE_TEMPLATES = (
    SceneTemplate.HERO_SPOTLIGHT,
    SceneTemplate.DATA_COUNTER,
    SceneTemplate.SPLIT_COMPARE,
    SceneTemplate.PROCESS_FLOW,
    SceneTemplate.CALLOUT_QUOTE,
)

_STORYBOARD_REBALANCE_PREFERENCE = {
    template: position
    for position, template in enumerate(_STORYBOARD_MIDDLE_TEMPLATES)
}


def storyboard_template_budget(scene_count: int) -> dict[SceneTemplate, int]:
    """Return a legal, balanced template budget for a storyboard."""
    if not MIN_SCENES <= scene_count <= MAX_SCENES:
        raise ValueError(f"scene_count must be {MIN_SCENES}-{MAX_SCENES}")

    remaining = scene_count - 2
    base, extra = divmod(remaining, len(_STORYBOARD_MIDDLE_TEMPLATES))
    budget = {
        SceneTemplate.HOOK_KINETIC: 1,
        SceneTemplate.DISCUSSION_CTA: 1,
    }
    for position, template in enumerate(_STORYBOARD_MIDDLE_TEMPLATES):
        budget[template] = base + (1 if position < extra else 0)
    return budget


_STORYBOARD_REBALANCE_TARGETS = (
    SceneTemplate.HERO_SPOTLIGHT,
    SceneTemplate.CALLOUT_QUOTE,
)


def _storyboard_scene_can_absorb(
    template: SceneTemplate, scene: dict[str, Any]
) -> bool:
    """Check whether a scene can switch templates without inventing facts."""
    if template == SceneTemplate.HERO_SPOTLIGHT:
        return True

    if template == SceneTemplate.CALLOUT_QUOTE:
        return bool(
            str(scene.get("headline") or "").strip()
            or str(scene.get("subheadline") or "").strip()
        )

    return False


def _rebalance_storyboard_templates(data: Any) -> Any:
    """Repair a storyboard that repeats one template too often."""
    if not isinstance(data, dict):
        return data

    scenes = data.get("scenes")
    if not isinstance(scenes, list) or not MIN_SCENES <= len(scenes) <= MAX_SCENES:
        return data

    templates: list[SceneTemplate] = []
    for scene in scenes:
        if not isinstance(scene, dict):
            return data
        try:
            templates.append(SceneTemplate(scene.get("scene_template")))
        except (TypeError, ValueError):
            return data

    if templates[0] != SceneTemplate.HOOK_KINETIC:
        return data
    if templates[-1] != SceneTemplate.DISCUSSION_CTA:
        return data

    counts = Counter(templates)
    if counts[SceneTemplate.HOOK_KINETIC] != 1:
        return data
    if counts[SceneTemplate.DISCUSSION_CTA] != 1:
        return data
    if any(template not in counts for template in SceneTemplate):
        return data
    if all(count <= STORYBOARD_TEMPLATE_CAP for count in counts.values()):
        return data

    adjusted = dict(data)
    adjusted_scenes = [dict(scene) for scene in scenes]
    adjusted["scenes"] = adjusted_scenes

    for index in range(len(adjusted_scenes) - 2, 0, -1):
        template = templates[index]
        if counts[template] <= STORYBOARD_TEMPLATE_CAP:
            continue

        candidates = [
            target
            for target in _STORYBOARD_REBALANCE_TARGETS
            if counts[target] < STORYBOARD_TEMPLATE_CAP
            and _storyboard_scene_can_absorb(target, adjusted_scenes[index])
        ]
        if not candidates:
            continue

        target = min(
            candidates,
            key=lambda item: (
                counts[item],
                _STORYBOARD_REBALANCE_PREFERENCE[item],
            ),
        )
        counts[template] -= 1
        counts[target] += 1

        scene = adjusted_scenes[index]
        scene["scene_template"] = target.value
        if target == SceneTemplate.CALLOUT_QUOTE and not str(
            scene.get("quote_text") or ""
        ).strip():
            scene["quote_text"] = str(
                scene.get("headline") or scene.get("subheadline") or ""
            )[:300]

        logger.warning(
            "Storyboard scene %s rebalanced from %s to %s to keep the "
            "template budget balanced",
            scene.get("index", index + 1),
            template.value,
            target.value,
        )

    return adjusted


class Storyboard(AIContract):
    scenes: list[StoryboardScene] = Field(min_length=MIN_SCENES, max_length=MAX_SCENES)
    visual_throughline: str = Field(default="", max_length=400)
    pacing_note: str = Field(default="", max_length=300)

    @field_validator("visual_throughline", mode="before")
    @classmethod
    def clip_throughline(cls, value: object) -> str:
        return _clip_str(value, 400)

    @field_validator("pacing_note", mode="before")
    @classmethod
    def clip_pacing_note(cls, value: object) -> str:
        return _clip_str(value, 300)

    @model_validator(mode="before")
    @classmethod
    def rebalance_template_counts(cls, data: Any) -> Any:
        return _rebalance_storyboard_templates(data)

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

        overused = {
            template.value: count
            for template, count in counts.items()
            if count > STORYBOARD_TEMPLATE_CAP
        }
        if overused:
            found = ", ".join(
                f"{template.value}={count}"
                for template, count in sorted(
                    counts.items(), key=lambda item: item[0].value
                )
            )
            budget = ", ".join(
                f"{template.value}={count}"
                for template, count in storyboard_template_budget(
                    len(self.scenes)
                ).items()
            )
            raise ValueError(
                "no scene template may appear more than "
                f"{STORYBOARD_TEMPLATE_CAP} times; counts: {found}; "
                f"recommended budget: {budget}"
            )

        missing = [template.value for template in SceneTemplate if template not in counts]
        if missing:
            raise ValueError(
                "storyboard must use all 7 scene templates; missing: "
                + ", ".join(missing)
            )

        total_seconds = sum(scene.estimated_seconds for scene in self.scenes)
        if not 105.0 <= total_seconds <= 125.0:
            target = 115.0
            scale = target / max(1.0, total_seconds)
            logger.warning(
                "Rescaling storyboard estimated duration from %.1fs to ~%.1fs",
                total_seconds,
                target,
            )
            for scene in self.scenes:
                scene.estimated_seconds = round(
                    max(2.5, min(15.0, scene.estimated_seconds * scale)), 1
                )
            total_seconds = sum(scene.estimated_seconds for scene in self.scenes)
            if total_seconds > 125.0:
                excess = round(total_seconds - 120.0, 1)
                for scene in self.scenes:
                    room = round(scene.estimated_seconds - 2.5, 1)
                    take = min(room, excess)
                    if take > 0:
                        scene.estimated_seconds = round(scene.estimated_seconds - take, 1)
                        excess = round(excess - take, 1)
                    if excess <= 0:
                        break
            elif total_seconds < 105.0:
                deficit = round(110.0 - total_seconds, 1)
                for scene in self.scenes:
                    room = round(15.0 - scene.estimated_seconds, 1)
                    add = min(room, deficit)
                    if add > 0:
                        scene.estimated_seconds = round(scene.estimated_seconds + add, 1)
                        deficit = round(deficit - add, 1)
                    if deficit <= 0:
                        break
        return self


# =============================================================================
# Role 06 — Nadia (Visual Designer)
# =============================================================================


class Palette(AIContract):
    """Flat 2D Editorial palette: warm paper, bold ink, semantic accents."""

    background: HexColor = "#EAECE8"
    surface: HexColor = "#FAF7F0"
    primary: HexColor = "#1D2B36"
    secondary: HexColor = "#3B78B8"
    accent: HexColor = "#F4B844"
    text: HexColor = "#1E242B"
    muted: HexColor = "#5A6570"
    success: HexColor = "#1A9E75"
    danger: HexColor = "#E05246"
    gradient_start: HexColor = "#EAECE8"
    gradient_end: HexColor = "#FAF7F0"


class VectorLayerDraft(AIContract):
    """One flat 2D SVG vector layer inside a 240x240 illustration canvas."""

    kind: Literal["rect", "circle", "ellipse", "polygon", "path", "line"] = "rect"
    fill: str = "#3B78B8"
    stroke: str = "#1E242B"
    stroke_width: float = Field(default=4.0, ge=0.0, le=12.0)
    x: float = 48.0
    y: float = 48.0
    width: float = 144.0
    height: float = 144.0
    rx: float = 16.0
    cx: float = 120.0
    cy: float = 120.0
    r: float = 52.0
    ry: float = 40.0
    x1: float = 40.0
    y1: float = 120.0
    x2: float = 200.0
    y2: float = 120.0
    points: str = Field(default="", max_length=240)
    d: str = Field(default="", max_length=600)
    rotation: float = Field(default=0.0, ge=-180.0, le=180.0)

    @field_validator("fill", mode="before")
    @classmethod
    def normalize_fill(cls, value: object) -> str:
        return _coerce_svg_paint(value, "#3B78B8")

    @field_validator("stroke", mode="before")
    @classmethod
    def normalize_stroke(cls, value: object) -> str:
        return _coerce_svg_paint(value, "#1E242B")

    @field_validator(
        "x", "y", "width", "height", "rx", "cx", "cy", "r", "ry", "x1", "y1", "x2", "y2",
        mode="before",
    )
    @classmethod
    def clamp_coord(cls, value: object) -> float:
        return _clamp_float(value, -40.0, 280.0, 120.0)

    @field_validator("stroke_width", mode="before")
    @classmethod
    def clamp_stroke_width(cls, value: object) -> float:
        return _clamp_float(value, 0.0, 12.0, 4.0)

    @field_validator("rotation", mode="before")
    @classmethod
    def clamp_rotation(cls, value: object) -> float:
        return _clamp_float(value, -180.0, 180.0, 0.0)


def _snake_key(value: object) -> str:
    text = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", str(value or "").strip())
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")[:40]


class TopicObject(AIContract):
    """A concrete 2D editorial vector prop designed specifically for the topic."""

    id: str = Field(min_length=2, max_length=40, pattern=r"^[a-z][a-z0-9_]*$")
    label: str = Field(min_length=2, max_length=80)
    description: str = Field(default="", max_length=240)
    prop_kind: ContextPropKind = ContextPropKind.CUSTOM
    layers: list[VectorLayerDraft] = Field(default_factory=list, max_length=18)

    @field_validator("id", mode="before")
    @classmethod
    def normalize_id(cls, value: object) -> str:
        return _snake_key(value)

    @field_validator("prop_kind", mode="before")
    @classmethod
    def normalize_prop_kind(cls, value: object) -> ContextPropKind:
        return coerce_prop_kind(value)


class VisualBible(AIContract):
    """The topic-first visual identity Nadia must follow for every scene."""

    subject: str = Field(default="", max_length=120)
    setting: str = Field(default="", max_length=160)
    atmosphere: str = Field(default="", max_length=160)
    motifs: list[str] = Field(default_factory=list, max_length=6)
    icon_story: list[str] = Field(default_factory=list, max_length=8)


class IllustrationPropDraft(AIContract):
    """Placement and semantic mood of a 2D topic prop in a scene."""

    object_id: str = Field(min_length=2, max_length=40)
    mood: ContextPropMood = ContextPropMood.NORMAL
    scale: float = 1.0
    rotation: float = 0.0
    emphasis: bool = False

    @field_validator("object_id", mode="before")
    @classmethod
    def normalize_object_id(cls, value: object) -> str:
        return _snake_key(value)

    @field_validator("mood", mode="before")
    @classmethod
    def normalize_mood(cls, value: object) -> ContextPropMood:
        return coerce_prop_mood(value)

    @field_validator("scale", mode="before")
    @classmethod
    def clamp_scale(cls, value: object) -> float:
        return _clamp_float(value, 0.5, 1.6, 1.0)

    @field_validator("rotation", mode="before")
    @classmethod
    def clamp_rotation(cls, value: object) -> float:
        return _clamp_float(value, -20.0, 20.0, 0.0)


class ReceiptRowDraft(AIContract):
    label: str = Field(min_length=1, max_length=64)
    value: str = Field(default="", max_length=32)
    highlight: bool = False

    @field_validator("label", mode="before")
    @classmethod
    def clip_label(cls, value: object) -> str:
        return _clip_str(value, 64) or "Poin"

    @field_validator("value", mode="before")
    @classmethod
    def clip_value(cls, value: object) -> str:
        return _clip_str(value, 32)


class FormulaStepDraft(AIContract):
    step_number: int = Field(default=1, ge=1, le=4)
    label: str = Field(min_length=1, max_length=48)
    badge_text: str = Field(default="", max_length=24)
    icon: IconName = IconName.CHECK_CIRCLE
    tone: ColumnTone = ColumnTone.POSITIVE

    @field_validator("step_number", mode="before")
    @classmethod
    def clamp_step_number(cls, value: object) -> int:
        return _clamp_int(value, 1, 4, 1)

    @field_validator("label", mode="before")
    @classmethod
    def clip_label(cls, value: object) -> str:
        return _clip_str(value, 48) or "Langkah"

    @field_validator("badge_text", mode="before")
    @classmethod
    def clip_badge(cls, value: object) -> str:
        return _clip_str(value, 24)

    @field_validator("icon", mode="before")
    @classmethod
    def normalize_icon(cls, value: object) -> IconName:
        return _coerce_icon(value)

    @field_validator("tone", mode="before")
    @classmethod
    def normalize_tone(cls, value: object) -> ColumnTone:
        return coerce_column_tone(value)


class IconColumnDraft(AIContract):
    title: str = Field(min_length=1, max_length=48)
    subtitle: str = Field(default="", max_length=96)
    icon: IconName = IconName.LIGHTBULB
    tone: ColumnTone = ColumnTone.NEUTRAL

    @field_validator("title", mode="before")
    @classmethod
    def clip_title(cls, value: object) -> str:
        return _clip_str(value, 48) or "Poin"

    @field_validator("subtitle", mode="before")
    @classmethod
    def clip_subtitle(cls, value: object) -> str:
        return _clip_str(value, 96)

    @field_validator("icon", mode="before")
    @classmethod
    def normalize_icon(cls, value: object) -> IconName:
        return _coerce_icon(value)

    @field_validator("tone", mode="before")
    @classmethod
    def normalize_tone(cls, value: object) -> ColumnTone:
        return coerce_column_tone(value)


class QuizOptionDraft(AIContract):
    key: Literal["A", "B", "C"] = "A"
    text: str = Field(min_length=1, max_length=64)
    highlight: bool = False

    @field_validator("text", mode="before")
    @classmethod
    def clip_text(cls, value: object) -> str:
        return _clip_str(value, 64) or "Opsi"


class MindMapBranchDraft(AIContract):
    label: str = Field(min_length=1, max_length=36)
    detail: str = Field(default="", max_length=64)
    icon: IconName = IconName.LIGHTBULB
    tone: ColumnTone = ColumnTone.NEUTRAL

    @field_validator("label", mode="before")
    @classmethod
    def clip_label(cls, value: object) -> str:
        return _clip_str(value, 36) or "Simpul"

    @field_validator("detail", mode="before")
    @classmethod
    def clip_detail(cls, value: object) -> str:
        return _clip_str(value, 64)

    @field_validator("icon", mode="before")
    @classmethod
    def normalize_icon(cls, value: object) -> IconName:
        return _coerce_icon(value)

    @field_validator("tone", mode="before")
    @classmethod
    def normalize_tone(cls, value: object) -> ColumnTone:
        return coerce_column_tone(value)


class TimelineEventDraft(AIContract):
    time_label: str = Field(min_length=1, max_length=24)
    title: str = Field(min_length=1, max_length=48)
    detail: str = Field(default="", max_length=72)
    tone: ColumnTone = ColumnTone.NEUTRAL

    @field_validator("time_label", mode="before")
    @classmethod
    def clip_time_label(cls, value: object) -> str:
        return _clip_str(value, 24) or "Tahap"

    @field_validator("title", mode="before")
    @classmethod
    def clip_title(cls, value: object) -> str:
        return _clip_str(value, 48) or "Peristiwa"

    @field_validator("detail", mode="before")
    @classmethod
    def clip_detail(cls, value: object) -> str:
        return _clip_str(value, 72)

    @field_validator("tone", mode="before")
    @classmethod
    def normalize_tone(cls, value: object) -> ColumnTone:
        return coerce_column_tone(value)


class SceneVisual(AIContract):
    index: int = Field(ge=1, le=MAX_SCENES)
    icon: IconName = IconName.LIGHTBULB
    accent_color: HexColor = "#F4B844"

    # Dynamic story-driven 2D editorial composition
    layout_mode: SceneLayoutKind = SceneLayoutKind.PROGRESSIVE_DIAGRAM
    motion_beat: MotionBeat = MotionBeat.ENTER_REVEAL
    card_kind: InfographicCardKind = InfographicCardKind.STAT_CALLOUT
    canvas_tone: CanvasTone = CanvasTone.PAPER
    chapter_kicker: str = Field(default="", max_length=32)
    chapter_title: str = Field(default="", max_length=60)
    highlight_words: list[str] = Field(default_factory=list, max_length=4)
    presenter_pose: CharacterPose = CharacterPose.NEUTRAL
    action_scene: ActionSceneKind = ActionSceneKind.NONE
    speech_bubble: str = Field(default="", max_length=42)
    motif: Motif = Motif.DOTS
    prop_mood: ContextPropMood = ContextPropMood.NORMAL
    visual_metaphor: str = Field(default="", max_length=200)
    source_note: str = Field(default="", max_length=120)

    # Narration-to-frame lock
    context_anchor: str = Field(default="", max_length=240)
    literal_visual: str = Field(default="", max_length=300)

    # Progressive reveal items for the scene's infographic card
    progressive_items: list[str] = Field(default_factory=list, max_length=8)

    # Optional card-specific data Nadia can customize per scene
    receipt_title: str = Field(default="", max_length=48)
    receipt_rows: list[ReceiptRowDraft] = Field(default_factory=list, max_length=5)
    receipt_total_label: str = Field(default="", max_length=32)
    receipt_total_value: str = Field(default="", max_length=32)
    stamp_text: str = Field(default="", max_length=24)
    stamp_tone: ColumnTone = ColumnTone.NEGATIVE

    grid_title: str = Field(default="", max_length=48)
    grid_total: int = Field(default=28, ge=4, le=35)
    grid_filled: int = Field(default=20, ge=0, le=35)
    grid_columns: int = Field(default=7, ge=3, le=7)
    grid_unit_label: str = Field(default="", max_length=32)

    formula_steps: list[FormulaStepDraft] = Field(default_factory=list, max_length=3)
    formula_result_label: str = Field(default="", max_length=40)
    formula_result_value: str = Field(default="", max_length=60)
    formula_result_tone: ColumnTone = ColumnTone.POSITIVE

    icon_columns: list[IconColumnDraft] = Field(default_factory=list, max_length=3)
    quiz_options: list[QuizOptionDraft] = Field(default_factory=list, max_length=3)

    social_handle: str = Field(default="", max_length=40)
    social_tag: str = Field(default="", max_length=24)
    social_body: str = Field(default="", max_length=160)
    social_footnote: str = Field(default="", max_length=80)

    mind_map_center: str = Field(default="", max_length=40)
    mind_map_branches: list[MindMapBranchDraft] = Field(
        default_factory=list, max_length=4
    )

    timeline_events: list[TimelineEventDraft] = Field(
        default_factory=list, max_length=4
    )

    illustration_props: list[IllustrationPropDraft] = Field(
        default_factory=list, max_length=2
    )

    @field_validator("icon", mode="before")
    @classmethod
    def normalize_icon(cls, value: object) -> IconName:
        return _coerce_icon(value)

    @field_validator("layout_mode", mode="before")
    @classmethod
    def normalize_layout_mode(cls, value: object) -> SceneLayoutKind:
        return coerce_layout_mode(value)

    @field_validator("motion_beat", mode="before")
    @classmethod
    def normalize_motion_beat(cls, value: object) -> MotionBeat:
        return coerce_motion_beat(value)

    @field_validator("card_kind", mode="before")
    @classmethod
    def normalize_card_kind(cls, value: object) -> InfographicCardKind:
        return coerce_card_kind(value)

    @field_validator("canvas_tone", mode="before")
    @classmethod
    def normalize_canvas_tone(cls, value: object) -> CanvasTone:
        return coerce_canvas_tone(value)

    @field_validator("presenter_pose", mode="before")
    @classmethod
    def normalize_presenter_pose(cls, value: object) -> CharacterPose:
        return coerce_presenter_pose(value)

    @field_validator("action_scene", mode="before")
    @classmethod
    def normalize_action_scene(cls, value: object) -> ActionSceneKind:
        return coerce_action_scene(value)

    @field_validator("motif", mode="before")
    @classmethod
    def normalize_motif(cls, value: object) -> Motif:
        return coerce_motif(value)

    @field_validator("prop_mood", mode="before")
    @classmethod
    def normalize_prop_mood(cls, value: object) -> ContextPropMood:
        return coerce_prop_mood(value)

    @field_validator("stamp_tone", "formula_result_tone", mode="before")
    @classmethod
    def normalize_tones(cls, value: object) -> ColumnTone:
        return coerce_column_tone(value)

    @field_validator("grid_total", mode="before")
    @classmethod
    def clamp_grid_total(cls, value: object) -> int:
        return _clamp_int(value, 4, 35, 28)

    @field_validator("grid_filled", mode="before")
    @classmethod
    def clamp_grid_filled(cls, value: object) -> int:
        return _clamp_int(value, 0, 35, 20)

    @field_validator("grid_columns", mode="before")
    @classmethod
    def clamp_grid_columns(cls, value: object) -> int:
        return _clamp_int(value, 3, 7, 7)

    @field_validator("progressive_items", mode="before")
    @classmethod
    def normalize_progressive_items(cls, value: object) -> list[str]:
        return [
            item[:80]
            for item in (str(x or "").strip() for x in _clip_list(value, 8))
            if item
        ]

    @field_validator("receipt_rows", mode="before")
    @classmethod
    def cap_receipt_rows(cls, value: object) -> list[Any]:
        return _clip_list(value, 5)

    @field_validator("formula_steps", mode="before")
    @classmethod
    def cap_formula_steps(cls, value: object) -> list[Any]:
        return _clip_list(value, 3)

    @field_validator("icon_columns", mode="before")
    @classmethod
    def cap_icon_columns(cls, value: object) -> list[Any]:
        return _clip_list(value, 3)

    @field_validator("quiz_options", mode="before")
    @classmethod
    def cap_quiz_options(cls, value: object) -> list[Any]:
        return _clip_list(value, 3)

    @field_validator("illustration_props", mode="before")
    @classmethod
    def cap_props(cls, value: object) -> list[Any]:
        return _clip_list(value, 2)

    @field_validator("mind_map_branches", "timeline_events", mode="before")
    @classmethod
    def cap_diagram_items(cls, value: object) -> list[Any]:
        return _clip_list(value, 4)

    @field_validator("social_handle", "mind_map_center", mode="before")
    @classmethod
    def clip_social_40(cls, value: object) -> str:
        return _clip_str(value, 40)

    @field_validator("social_tag", mode="before")
    @classmethod
    def clip_social_tag(cls, value: object) -> str:
        return _clip_str(value, 24)

    @field_validator("social_footnote", mode="before")
    @classmethod
    def clip_social_footnote(cls, value: object) -> str:
        return _clip_str(value, 80)

    @field_validator("social_body", mode="before")
    @classmethod
    def clip_social_body(cls, value: object) -> str:
        return _clip_str(value, 160)

    @field_validator("chapter_kicker", "receipt_total_label", "receipt_total_value", "grid_unit_label", mode="before")
    @classmethod
    def clip_32(cls, value: object) -> str:
        return _clip_str(value, 32)

    @field_validator("stamp_text", mode="before")
    @classmethod
    def clip_24(cls, value: object) -> str:
        return _clip_str(value, 24)

    @field_validator("speech_bubble", mode="before")
    @classmethod
    def clip_bubble(cls, value: object) -> str:
        return _clip_str(value, 42)

    @field_validator("chapter_title", "formula_result_value", mode="before")
    @classmethod
    def clip_60(cls, value: object) -> str:
        return _clip_str(value, 60)

    @field_validator("receipt_title", "grid_title", mode="before")
    @classmethod
    def clip_48(cls, value: object) -> str:
        return _clip_str(value, 48)

    @field_validator("formula_result_label", mode="before")
    @classmethod
    def clip_40(cls, value: object) -> str:
        return _clip_str(value, 40)

    @field_validator("source_note", mode="before")
    @classmethod
    def clip_120(cls, value: object) -> str:
        return _clip_str(value, 120)

    @field_validator("visual_metaphor", mode="before")
    @classmethod
    def clip_200(cls, value: object) -> str:
        return _clip_str(value, 200)

    @field_validator("context_anchor", mode="before")
    @classmethod
    def clip_240(cls, value: object) -> str:
        return _clip_str(value, 240)

    @field_validator("literal_visual", mode="before")
    @classmethod
    def clip_300(cls, value: object) -> str:
        return _clip_str(value, 300)

    @model_validator(mode="after")
    def sync_grid_filled(self) -> SceneVisual:
        if self.grid_filled > self.grid_total:
            self.grid_filled = self.grid_total
        return self

    @field_validator("highlight_words", mode="before")
    @classmethod
    def normalize_highlights(cls, value: object) -> list[str]:
        if not isinstance(value, (list, tuple)):
            return []
        words: list[str] = []
        for item in value:
            text = str(item or "").strip()
            if text and text.casefold() not in {word.casefold() for word in words}:
                words.append(text[:24])
            if len(words) >= 4:
                break
        return words


class VisualDesignPlan(AIContract):
    palette: Palette = Field(default_factory=Palette)
    visual_bible: VisualBible = Field(default_factory=VisualBible)
    topic_objects: list[TopicObject] = Field(min_length=1, max_length=5)
    scenes: list[SceneVisual] = Field(min_length=MIN_SCENES, max_length=MAX_SCENES)
    typography_note: str = Field(default="", max_length=300)

    @model_validator(mode="before")
    @classmethod
    def repair_topic_references(cls, data: Any) -> Any:
        """Keep every scene anchored to a valid 2D topic prop."""
        if not isinstance(data, Mapping):
            return data
        payload = dict(data)
        raw_objects = payload.get("topic_objects")
        if not isinstance(raw_objects, list):
            return payload

        object_ids = [
            _snake_key(
                item.get("id")
                if isinstance(item, Mapping)
                else getattr(item, "id", "")
            )
            for item in raw_objects
        ]
        object_ids = [object_id for object_id in object_ids if object_id]
        if not object_ids:
            return payload
        valid_ids = set(object_ids)
        fallback_id = object_ids[0]

        raw_scenes = payload.get("scenes")
        if not isinstance(raw_scenes, list):
            return payload

        repaired_scenes: list[Any] = []
        for raw_scene in raw_scenes:
            if hasattr(raw_scene, "model_dump"):
                raw_scene = raw_scene.model_dump(mode="json")
            if not isinstance(raw_scene, Mapping):
                repaired_scenes.append(raw_scene)
                continue
            scene = dict(raw_scene)
            raw_props = scene.get("illustration_props")
            props = list(raw_props) if isinstance(raw_props, list) else []

            anchored = False
            repaired_props: list[Any] = []
            for raw_prop in props:
                if not isinstance(raw_prop, Mapping):
                    repaired_props.append(raw_prop)
                    continue
                prop = dict(raw_prop)
                object_id = _snake_key(
                    prop.get("object_id")
                    or prop.get("topic_object_id")
                    or prop.get("model_id")
                    or ""
                )
                if object_id not in valid_ids:
                    object_id = fallback_id
                prop["object_id"] = object_id
                anchored = True
                repaired_props.append(prop)

            if not anchored:
                repaired_props.insert(
                    0,
                    {
                        "object_id": fallback_id,
                        "mood": scene.get("prop_mood", "normal"),
                        "scale": 1.0,
                        "rotation": 0.0,
                        "emphasis": True,
                    },
                )
            scene["illustration_props"] = repaired_props[:2]
            repaired_scenes.append(scene)

        payload["scenes"] = repaired_scenes
        return payload

    @model_validator(mode="after")
    def validate_scene_visuals(self) -> VisualDesignPlan:
        indices = [scene.index for scene in self.scenes]
        if indices != list(range(1, len(self.scenes) + 1)):
            raise ValueError("visual scene indices must be contiguous and start at 1")
        if len({scene.icon for scene in self.scenes}) < 5:
            raise ValueError("use at least 5 distinct icons across the video")

        object_ids = [item.id for item in self.topic_objects]
        if len(object_ids) != len(set(object_ids)):
            raise ValueError("topic object ids must be unique")

        references = {
            prop.object_id
            for scene in self.scenes
            for prop in scene.illustration_props
        }
        unknown = references - set(object_ids)
        if unknown:
            raise ValueError(
                "illustration props reference unknown topic objects: "
                + ", ".join(sorted(unknown))
            )

        missing_topic_objects = [
            scene.index
            for scene in self.scenes
            if not scene.illustration_props
        ]
        if missing_topic_objects:
            raise ValueError(
                "every scene must include at least one topic illustration; "
                "missing scenes: "
                + ", ".join(str(index) for index in missing_topic_objects)
            )

        distinct_layouts = {scene.layout_mode for scene in self.scenes}
        if len(distinct_layouts) < 3:
            raise ValueError(
                "use at least 3 distinct layout_mode values across the video "
                "so composition shifts dynamically with the story"
            )

        unused = set(object_ids) - references
        if unused:
            logger.warning(
                "Visual plan defines unused topic objects: %s",
                ", ".join(sorted(unused)),
            )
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
    pause_after_ms: int = Field(default=340, ge=120, le=800)
    rate: SpeechRate = "-5%"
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
    tone: ColumnTone = ColumnTone.NEUTRAL
    bars: list[StatBar] = Field(default_factory=list, max_length=5)


class ComparisonColumn(FinalContract):
    label: str = Field(default="", max_length=40)
    title: str = Field(default="", max_length=80)
    tone: ColumnTone = ColumnTone.NEUTRAL
    points: list[str] = Field(default_factory=list, max_length=4)


ComparisonSide = ComparisonColumn


class ComparisonBlock(FinalContract):
    left: ComparisonColumn = Field(default_factory=ComparisonColumn)
    right: ComparisonColumn = Field(default_factory=ComparisonColumn)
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


class QuizOption(FinalContract):
    key: Literal["A", "B", "C"] = "A"
    text: str = Field(default="", max_length=64)
    highlight: bool = False


class CtaBlock(FinalContract):
    question: str = Field(default="", max_length=200)
    prompt: str = Field(default="", max_length=160)
    options: list[QuizOption] = Field(default_factory=list, max_length=3)
    keywords: list[str] = Field(default_factory=list, max_length=6)


class ReceiptRow(FinalContract):
    label: str = Field(default="", max_length=64)
    value: str = Field(default="", max_length=32)
    highlight: bool = False


class ReceiptBlock(FinalContract):
    title: str = Field(default="", max_length=48)
    rows: list[ReceiptRow] = Field(default_factory=list, max_length=5)
    total_label: str = Field(default="", max_length=32)
    total_value: str = Field(default="", max_length=32)
    stamp_text: str = Field(default="", max_length=24)
    stamp_tone: ColumnTone = ColumnTone.NEGATIVE


class NumberGridBlock(FinalContract):
    title: str = Field(default="", max_length=48)
    total: int = Field(default=28, ge=4, le=35)
    filled: int = Field(default=20, ge=0, le=35)
    columns: int = Field(default=7, ge=3, le=7)
    unit_label: str = Field(default="", max_length=32)

    @field_validator("total", mode="before")
    @classmethod
    def clamp_total(cls, value: object) -> int:
        return _clamp_int(value, 4, 35, 28)

    @field_validator("filled", mode="before")
    @classmethod
    def clamp_filled(cls, value: object) -> int:
        return _clamp_int(value, 0, 35, 20)

    @field_validator("columns", mode="before")
    @classmethod
    def clamp_columns(cls, value: object) -> int:
        return _clamp_int(value, 3, 7, 7)

    @model_validator(mode="after")
    def clamp_filled_to_total(self) -> NumberGridBlock:
        if self.filled > self.total:
            self.filled = self.total
        return self


class FormulaStep(FinalContract):
    step_number: int = Field(default=1, ge=1, le=4)
    label: str = Field(default="", max_length=48)
    badge_text: str = Field(default="", max_length=24)
    icon: IconName = IconName.CHECK_CIRCLE
    tone: ColumnTone = ColumnTone.POSITIVE


class FormulaBlock(FinalContract):
    steps: list[FormulaStep] = Field(default_factory=list, max_length=3)
    result_label: str = Field(default="", max_length=40)
    result_value: str = Field(default="", max_length=60)
    result_tone: ColumnTone = ColumnTone.POSITIVE


class IconColumnItem(FinalContract):
    title: str = Field(default="", max_length=48)
    subtitle: str = Field(default="", max_length=96)
    icon: IconName = IconName.LIGHTBULB
    tone: ColumnTone = ColumnTone.NEUTRAL


class IconColumnsBlock(FinalContract):
    columns: list[IconColumnItem] = Field(default_factory=list, max_length=3)


class SocialPostBlock(FinalContract):
    handle: str = Field(default="", max_length=40)
    tag: str = Field(default="", max_length=24)
    body: str = Field(default="", max_length=160)
    footnote: str = Field(default="", max_length=80)
    stamp_text: str = Field(default="", max_length=24)
    stamp_tone: ColumnTone = ColumnTone.NEGATIVE


class MindMapBranch(FinalContract):
    label: str = Field(default="", max_length=36)
    detail: str = Field(default="", max_length=64)
    icon: IconName = IconName.LIGHTBULB
    tone: ColumnTone = ColumnTone.NEUTRAL


class MindMapBlock(FinalContract):
    center_label: str = Field(default="", max_length=40)
    branches: list[MindMapBranch] = Field(default_factory=list, max_length=4)


class TimelineEvent(FinalContract):
    time_label: str = Field(default="", max_length=24)
    title: str = Field(default="", max_length=48)
    detail: str = Field(default="", max_length=72)
    tone: ColumnTone = ColumnTone.NEUTRAL


class TimelineBlock(FinalContract):
    events: list[TimelineEvent] = Field(default_factory=list, max_length=4)


class InfographicBlock(FinalContract):
    card_kind: InfographicCardKind = InfographicCardKind.STAT_CALLOUT
    progressive_items: list[str] = Field(default_factory=list, max_length=8)
    receipt: ReceiptBlock = Field(default_factory=ReceiptBlock)
    number_grid: NumberGridBlock = Field(default_factory=NumberGridBlock)
    formula: FormulaBlock = Field(default_factory=FormulaBlock)
    icon_columns: IconColumnsBlock = Field(default_factory=IconColumnsBlock)
    social_post: SocialPostBlock = Field(default_factory=SocialPostBlock)
    mind_map: MindMapBlock = Field(default_factory=MindMapBlock)
    timeline: TimelineBlock = Field(default_factory=TimelineBlock)


class VectorLayer(FinalContract):
    kind: Literal["rect", "circle", "ellipse", "polygon", "path", "line"] = "rect"
    fill: str = "#3B78B8"
    stroke: str = "#1E242B"
    stroke_width: float = Field(default=4.0, ge=0.0, le=12.0)
    x: float = 48.0
    y: float = 48.0
    width: float = 144.0
    height: float = 144.0
    rx: float = 16.0
    cx: float = 120.0
    cy: float = 120.0
    r: float = 52.0
    ry: float = 40.0
    x1: float = 40.0
    y1: float = 120.0
    x2: float = 200.0
    y2: float = 120.0
    points: str = Field(default="", max_length=240)
    d: str = Field(default="", max_length=600)
    rotation: float = Field(default=0.0, ge=-180.0, le=180.0)


class VectorIllustrationSpec(FinalContract):
    """A concrete 2D editorial vector prop resolved for one scene."""

    object_id: str = Field(default="", max_length=40)
    label: str = Field(default="", max_length=80)
    prop_kind: ContextPropKind = ContextPropKind.CUSTOM
    mood: ContextPropMood = ContextPropMood.NORMAL
    scale: float = Field(default=1.0, ge=0.5, le=1.6)
    rotation: float = Field(default=0.0, ge=-20.0, le=20.0)
    emphasis: bool = False
    layers: list[VectorLayer] = Field(default_factory=list, max_length=18)


ContextProp = VectorIllustrationSpec


class SceneCanvas(FinalContract):
    """Dynamic 2D editorial stage metadata for one scene."""

    tone: CanvasTone = CanvasTone.PAPER
    layout_mode: SceneLayoutKind = SceneLayoutKind.PROGRESSIVE_DIAGRAM
    motion_beat: MotionBeat = MotionBeat.ENTER_REVEAL
    chapter_kicker: str = Field(default="", max_length=32)
    chapter_title: str = Field(default="", max_length=60)
    highlight_words: list[str] = Field(default_factory=list, max_length=4)
    presenter_pose: CharacterPose = CharacterPose.NEUTRAL
    action_scene: ActionSceneKind = ActionSceneKind.NONE
    speech_bubble: str = Field(default="", max_length=42)
    motif: Motif = Motif.DOTS
    source_note: str = Field(default="", max_length=120)
    props: list[VectorIllustrationSpec] = Field(default_factory=list, max_length=2)


class Scene(FinalContract):
    id: str = Field(pattern=r"^scene_[0-9]{2}$")
    index: int = Field(ge=1, le=MAX_SCENES)
    scene_template: SceneTemplate
    start_frame: int = Field(ge=0)
    duration_in_frames: int = Field(ge=45)
    narration: str = Field(min_length=1)
    headline: str = Field(default="", max_length=80)
    subheadline: str = Field(default="", max_length=120)
    icon: IconName = IconName.LIGHTBULB
    accent_color: HexColor = "#F4B844"
    transition_in: TransitionType = TransitionType.FADE
    transition_out: TransitionType = TransitionType.FADE
    bullets: list[str] = Field(default_factory=list, max_length=4)
    stat: StatBlock = Field(default_factory=StatBlock)
    comparison: ComparisonBlock = Field(default_factory=ComparisonBlock)
    process: ProcessBlock = Field(default_factory=ProcessBlock)
    quote: QuoteBlock = Field(default_factory=QuoteBlock)
    cta: CtaBlock = Field(default_factory=CtaBlock)
    infographic: InfographicBlock = Field(default_factory=InfographicBlock)
    canvas: SceneCanvas = Field(default_factory=SceneCanvas)
    sfx: list[SceneSfxCue] = Field(default_factory=list, max_length=6)
    words: list[WordTimestamp] = Field(default_factory=list)


class Theme(FinalContract):
    background: HexColor = "#EAECE8"
    surface: HexColor = "#FAF7F0"
    primary: HexColor = "#1D2B36"
    secondary: HexColor = "#3B78B8"
    accent: HexColor = "#F4B844"
    text: HexColor = "#1E242B"
    muted: HexColor = "#5A6570"
    success: HexColor = "#1A9E75"
    danger: HexColor = "#E05246"
    gradient_start: HexColor = "#EAECE8"
    gradient_end: HexColor = "#FAF7F0"
    font_family: str = Field(default="Poppins", max_length=80)


class LayoutConfig(FinalContract):
    safe_area_top: int = Field(default=190, ge=0, le=500)
    safe_area_bottom: int = Field(default=220, ge=0, le=500)
    side_padding: int = Field(default=44, ge=0, le=200)


class SubtitleStyle(FinalContract):
    style: Literal["clean", "panel"] = "panel"
    active_color: HexColor = "#F4B844"
    inactive_color: HexColor = "#1E242B"
    stroke_color: HexColor = "#1E242B"
    panel_color: HexColorAlpha = "#FFFFFFFF"
    font_size: int = Field(default=44, ge=28, le=80)
    max_words_per_line: int = Field(default=6, ge=2, le=8)
    bottom_offset: int = Field(default=64, ge=40, le=600)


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
    fps: Literal[30] = 30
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
    fps: Literal[30] = 30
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

    if template == SceneTemplate.DATA_COUNTER and scene.stat.value and not scene.stat.label:
        issues.append("data_counter: stat.label is empty")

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
