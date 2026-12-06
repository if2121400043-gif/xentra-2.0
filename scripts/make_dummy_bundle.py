"""Create a complete, valid dummy ProductionBundle for tests and Remotion dev."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from xentra.normalizer import normalize_bundle
from xentra.schemas import FPS, LayoutConfig, SubtitleStyle, Theme
from xentra.utils import distribute_evenly, frames_to_ms, write_json, write_silence_wav

NARRATION = (
    "Tidur yang cukup membantu otak menyimpan ingatan dan menjaga suasana hati "
    "tetap stabil setiap hari."
)
TOKENS = NARRATION.split()
assert len(TOKENS) == 15, len(TOKENS)

TEMPLATES = [
    "hook_kinetic",
    "hero_spotlight",
    "data_counter",
    "split_compare",
    "process_flow",
    "callout_quote",
    "hero_spotlight",
    "data_counter",
    "split_compare",
    "process_flow",
    "callout_quote",
    "hero_spotlight",
    "data_counter",
    "split_compare",
    "process_flow",
    "discussion_cta",
]
DURATIONS = [206] * 15 + [210]
assert sum(DURATIONS) == 3300

ICONS = [
    "Moon",
    "Brain",
    "Gauge",
    "Scale",
    "Clock",
    "Lightbulb",
    "HeartPulse",
    "Activity",
    "ShieldCheck",
    "Timer",
    "Sparkles",
    "BookOpen",
    "TrendingUp",
    "Coffee",
    "Sun",
    "MessageCircle",
]
TONES = ["paper", "cream", "mint", "sky", "sand", "blush", "sage"]
MOTIFS = ["burst", "rings", "grid", "dots", "waves", "burst", "rings"]
TRANSITIONS = ["fade", "slide_left", "slide_up", "zoom", "wipe"]
ACCENTS = ["#F4B844", "#1A9E75", "#E05246", "#3B78B8"]


def _prop(
    object_id: str,
    label: str,
    prop_kind: str,
    mood: str = "normal",
    scale: float = 1.0,
) -> dict[str, Any]:
    return {
        "object_id": object_id,
        "label": label,
        "prop_kind": prop_kind,
        "mood": mood,
        "scale": scale,
        "rotation": 0.0,
        "emphasis": True,
        "layers": [],
    }


CANVAS_BY_INDEX = [
    # 1: hook_kinetic
    ("hero_illustration", "stat_callout", "highlight_sweep", "explaining", "Cek faktanya!", _prop("bed_night", "Waktu Tidur", "bed_night", "normal", 1.05)),
    # 2: hero_spotlight (mind_map showcase)
    ("progressive_diagram", "mind_map", "line_draw", "confident", "Jaringan otak!", _prop("brain_sleep", "Otak Segar", "brain_sleep", "success")),
    # 3: data_counter
    ("split_comparison", "stat_callout", "count_up", "pointing", "Ini datanya", _prop("chart_trend", "Skor Fokus", "chart_trend", "normal")),
    # 4: split_compare
    ("progressive_diagram", "two_column_compare", "step_stagger", "none", "", _prop("scale_balance", "Kualitas Tidur", "scale_balance", "normal")),
    # 5: process_flow
    ("progressive_diagram", "formula_flow", "line_draw", "explaining", "", _prop("clock_timer", "Ritme Harian", "clock_timer", "success")),
    # 6: callout_quote
    ("character_reaction", "receipt_stamp", "stamp_slam", "surprised", "Wajib catat!", _prop("brain_sleep", "Bebas Lelah", "brain_sleep", "alert")),
    # 7: hero_spotlight (social_post showcase)
    ("character_reaction", "social_post", "stamp_slam", "pointing", "Cek fakta!", _prop("heart_pulse", "Detak Stabil", "heart_pulse", "success")),
    # 8: data_counter (number_grid showcase)
    ("split_comparison", "number_grid", "count_up", "pointing", "28 hari!", _prop("clock_timer", "Siklus Rutin", "clock_timer", "success")),
    # 9: split_compare
    ("progressive_diagram", "two_column_compare", "step_stagger", "none", "", _prop("smartphone_chat", "Paparan Layar", "smartphone_chat", "alert")),
    # 10: process_flow (timeline_flow showcase)
    ("progressive_diagram", "timeline_flow", "step_stagger", "explaining", "", _prop("bed_night", "Kamar Gelap", "bed_night", "normal")),
    # 11: callout_quote
    ("character_reaction", "receipt_stamp", "stamp_slam", "surprised", "Jangan sepele!", _prop("warning_alert", "Utang Tidur", "warning_alert", "alert")),
    # 12: hero_spotlight
    ("stat_spotlight", "icon_columns", "step_stagger", "confident", "", _prop("sun_solar", "Cahaya Pagi", "sun_solar", "success")),
    # 13: data_counter
    ("split_comparison", "stat_callout", "count_up", "pointing", "", _prop("battery_energy", "Energi Otak", "battery_energy", "success")),
    # 14: split_compare
    ("progressive_diagram", "two_column_compare", "step_stagger", "none", "", _prop("coffee_cup", "Waktu Kafein", "coffee_cup", "normal")),
    # 15: process_flow
    ("progressive_diagram", "formula_flow", "line_draw", "explaining", "", _prop("clock_timer", "Jam Konsisten", "clock_timer", "success")),
    # 16: discussion_cta
    ("interactive_cta", "quiz_cta", "enter_reveal", "celebrating", "Pilih jawabanmu!", _prop("megaphone_voice", "Diskusi", "megaphone_voice", "success")),
]

ACTION_SCENES = [
    "sleep_bed",
    "none",
    "working_desk",
    "handshake",
    "teaching_board",
    "thinking_question",
    "phone_scrolling",
    "none",
    "greeting_wave",
    "sleep_bed",
    "doctor_checkup",
    "walking_together",
    "exercising",
    "eating_coffee",
    "reading_study",
    "none",
]

CHAPTERS = [
    (1, 3, "BAGIAN 01 · PEMBUKA", "Kenapa Tidur Menentukan Fokus?"),
    (4, 7, "BAGIAN 02 · MEKANISME", "Apa yang Terjadi di Otak Saat Tidur"),
    (8, 11, "BAGIAN 03 · DAMPAK NYATA", "Efek Kurang Tidur ke Tubuh"),
    (12, 16, "BAGIAN 04 · SOLUSI", "Cara Memperbaiki Ritme Tidur"),
]


def _chapter_for(index: int) -> tuple[str, str]:
    for start, end, kicker, title in CHAPTERS:
        if start <= index <= end:
            return kicker, title
    return "BAGIAN 01", "Tidur & Otak"


def _words(duration: int) -> list[dict[str, Any]]:
    lengths = distribute_evenly(duration, len(TOKENS))
    cursor = 0
    words: list[dict[str, Any]] = []
    for token, length in zip(TOKENS, lengths, strict=True):
        start = cursor
        end = min(duration - 1, start + max(1, length) - 1)
        start_ms = frames_to_ms(start)
        end_ms = max(start_ms + 1, frames_to_ms(end + 1))
        words.append(
            {
                "word": token,
                "start_ms": start_ms,
                "end_ms": end_ms,
                "start_frame": start,
                "end_frame": end,
            }
        )
        cursor += length
    return words


def build_raw_bundle() -> dict[str, Any]:
    scenes: list[dict[str, Any]] = []
    cursor = 0

    for index, (template, duration) in enumerate(
        zip(TEMPLATES, DURATIONS, strict=True), start=1
    ):
        if template == "hook_kinetic":
            headline = "Tidurmu Menentukan Harimu"
        elif template == "discussion_cta":
            headline = "Jam Berapa Kamu Tidur?"
        else:
            headline = f"Fakta Tidur {index:02d}"

        layout_mode, card_kind, motion_beat, pose, bubble, prop = CANVAS_BY_INDEX[index - 1]
        chapter_kicker, chapter_title = _chapter_for(index)

        scene: dict[str, Any] = {
            "id": f"scene_{index:02d}",
            "index": index,
            "scene_template": template,
            "start_frame": cursor,
            "duration_in_frames": duration,
            "narration": NARRATION,
            "headline": headline,
            "subheadline": "Kebiasaan kecil, dampak besar.",
            "icon": ICONS[index - 1],
            "accent_color": ACCENTS[index % len(ACCENTS)],
            "transition_in": TRANSITIONS[index % len(TRANSITIONS)],
            "transition_out": TRANSITIONS[(index + 1) % len(TRANSITIONS)],
            "bullets": ["Memori lebih tajam", "Mood lebih stabil", "Fokus lebih lama"],
            "stat": {"value": "", "label": "", "caption": "", "tone": "neutral", "bars": []},
            "comparison": {
                "left": {"label": "", "title": "", "tone": "negative", "points": []},
                "right": {"label": "", "title": "", "tone": "positive", "points": []},
                "verdict": "",
            },
            "process": {"steps": []},
            "quote": {"text": "", "attribution": "", "stamp": "CATATAN"},
            "cta": {"question": "", "prompt": "", "options": [], "keywords": []},
            "infographic": {
                "card_kind": card_kind,
                "progressive_items": ["Poin satu", "Poin dua"],
                "receipt": {
                    "title": headline,
                    "rows": [
                        {"label": "Sampah metabolik menumpuk", "value": "+40%", "highlight": False},
                        {"label": "Fokus menurun drastis", "value": "-35%", "highlight": True},
                    ],
                    "total_label": "Dampak",
                    "total_value": "Waspada",
                    "stamp_text": "RISIKO",
                    "stamp_tone": "negative",
                }
                if card_kind == "receipt_stamp"
                else {},
                "number_grid": {
                    "title": "Konsistensi Tidur 28 Hari",
                    "total": 28,
                    "filled": 22,
                    "columns": 7,
                    "unit_label": "Hari",
                }
                if card_kind == "number_grid"
                else {},
                "formula": {
                    "steps": [
                        {
                            "step_number": 1,
                            "label": "Jam konsisten",
                            "badge_text": "Ritme stabil",
                            "icon": "Clock",
                            "tone": "positive",
                        },
                        {
                            "step_number": 2,
                            "label": "Ruang gelap",
                            "badge_text": "Melatonin naik",
                            "icon": "Moon",
                            "tone": "neutral",
                        },
                    ],
                    "result_label": "HASIL",
                    "result_value": "Tidur nyenyak & otak pulih",
                    "result_tone": "positive",
                }
                if card_kind == "formula_flow"
                else {},
                "icon_columns": {
                    "columns": [
                        {
                            "title": "Memori Kuat",
                            "subtitle": "Ingatan tersimpan rapi",
                            "icon": "Brain",
                            "tone": "neutral",
                        },
                        {
                            "title": "Mood Stabil",
                            "subtitle": "Emosi lebih terkontrol",
                            "icon": "HeartPulse",
                            "tone": "positive",
                        },
                        {
                            "title": "Energi Penuh",
                            "subtitle": "Siap beraktivitas",
                            "icon": "Zap",
                            "tone": "warning",
                        },
                    ]
                }
                if card_kind == "icon_columns"
                else {},
                "social_post": {
                    "handle": "@info_tidur",
                    "tag": "VIRAL",
                    "body": "Kurang tidur katanya bisa diganti tidur panjang di akhir pekan.",
                    "footnote": "Utang tidur tidak bisa langsung lunas dalam semalam.",
                    "stamp_text": "MITOS KELIRU",
                    "stamp_tone": "negative",
                }
                if card_kind == "social_post"
                else {},
                "mind_map": {
                    "center_label": "Fungsi Tidur Dalam",
                    "branches": [
                        {"label": "Memori Jangka Panjang", "detail": "Sinapsis dirapikan", "icon": "Brain", "tone": "neutral"},
                        {"label": "Pembersihan Limbah", "detail": "Sistem glimfatik aktif", "icon": "Droplets", "tone": "positive"},
                        {"label": "Stabilitas Emosi", "detail": "Amigdala kembali tenang", "icon": "HeartPulse", "tone": "warning"},
                        {"label": "Perbaikan Sel", "detail": "Hormon pulih optimal", "icon": "Sparkles", "tone": "positive"},
                    ],
                }
                if card_kind == "mind_map"
                else {},
                "timeline": {
                    "events": [
                        {"time_label": "Menit 15", "title": "Otak melambat", "detail": "Gelombang alfa menurun", "tone": "neutral"},
                        {"time_label": "Menit 45", "title": "Masuk fase dalam", "detail": "Suhu inti tubuh turun", "tone": "positive"},
                        {"time_label": "Menit 90", "title": "Fase REM aktif", "detail": "Memori disusun ulang", "tone": "warning"},
                    ],
                }
                if card_kind == "timeline_flow"
                else {},
            },
            "canvas": {
                "tone": TONES[index % len(TONES)],
                "layout_mode": layout_mode,
                "motion_beat": motion_beat,
                "chapter_kicker": chapter_kicker,
                "chapter_title": chapter_title,
                "highlight_words": (
                    ["Tidur", "Fokus"]
                    if index <= 3
                    else ["Otak", "Tidur"]
                    if index <= 7
                    else ["Kurang", "Tubuh"]
                    if index <= 11
                    else ["Ritme", "Tidur"]
                ),
                "presenter_pose": pose,
                "action_scene": ACTION_SCENES[index - 1],
                "speech_bubble": bubble,
                "motif": MOTIFS[index % len(MOTIFS)],
                "source_note": (
                    "Sleep Foundation & NIH Neurological Study"
                    if index == len(TEMPLATES)
                    else ""
                ),
                "props": [prop],
            },
            "sfx": [{"name": "whoosh", "frame": 0, "volume": 0.45}],
            "words": _words(duration),
        }

        if template == "data_counter":
            scene["stat"] = {
                "value": "73%",
                "label": "Responden merasa lebih fokus",
                "caption": "Perbandingan kualitas fokus harian",
                "tone": "positive",
                "bars": [
                    {"label": "Fokus", "value": 73, "display_value": "73%"},
                    {"label": "Memori", "value": 64, "display_value": "64%"},
                    {"label": "Mood", "value": 82, "display_value": "82%"},
                ],
            }
            scene["sfx"].append({"name": "ding", "frame": 90, "volume": 0.35})

        if template == "split_compare":
            scene["comparison"] = {
                "left": {
                    "label": "KURANG TIDUR",
                    "title": "Tidur 4-5 Jam",
                    "tone": "negative",
                    "points": ["Konsentrasi turun", "Utang tidur menumpuk"],
                },
                "right": {
                    "label": "TIDUR CUKUP",
                    "title": "Tidur 7-9 Jam",
                    "tone": "positive",
                    "points": ["Memori lebih tajam", "Mood lebih stabil"],
                },
                "verdict": "Konsistensi tidur lebih penting daripada begadang.",
            }

        if template == "process_flow":
            scene["process"] = {
                "steps": [
                    {
                        "title": "Bangun rutinitas",
                        "description": "Tidur dan bangun di jam yang sama.",
                        "icon": "Clock",
                    },
                    {
                        "title": "Redupkan lampu",
                        "description": "Beri sinyal bahwa hari sudah selesai.",
                        "icon": "Moon",
                    },
                    {
                        "title": "Jauhi layar",
                        "description": "Beri otak waktu untuk melambat.",
                        "icon": "Smartphone",
                    },
                ]
            }

        if template == "callout_quote":
            scene["quote"] = {
                "text": "Otak membersihkan sampah metabolik saat kita tidur.",
                "attribution": "Ilustrasi neuroscience",
                "stamp": "RISIKO",
            }
            scene["sfx"].append({"name": "pop", "frame": 60, "volume": 0.3})

        if template == "discussion_cta":
            scene["cta"] = {
                "question": "Menurutmu, jam berapa waktu tidur terbaik?",
                "prompt": "Tulis pilihan A, B, atau C di komentar.",
                "options": [
                    {"key": "A", "text": "Jam 21.00 - 22.00", "highlight": True},
                    {"key": "B", "text": "Jam 23.00 - 00.00", "highlight": False},
                    {"key": "C", "text": "Di atas tengah malam", "highlight": False},
                ],
                "keywords": ["tidur", "kesehatan", "kebiasaan"],
            }
            scene["sfx"].append({"name": "impact", "frame": 30, "volume": 0.35})

        scenes.append(scene)
        cursor += duration

    return {
        "meta": {
            "topic": "Fakta tidur yang jarang disadari",
            "title": "Tidurmu Menentukan Harimu",
            "slug": "tidurmu-menentukan-harimu",
            "total_duration_in_frames": sum(DURATIONS),
            "total_duration_seconds": sum(DURATIONS) / FPS,
            "scene_count": len(scenes),
            "word_count": len(TOKENS) * len(scenes),
        },
        "render": {
            "composition_id": "XentraShort",
            "fps": FPS,
            "width": 1080,
            "height": 1920,
            "codec": "h264",
            "crf": 18,
        },
        "theme": Theme().model_dump(mode="json"),
        "layout": LayoutConfig().model_dump(mode="json"),
        "subtitle": SubtitleStyle().model_dump(mode="json"),
        "scenes": scenes,
        "audio": {
            "voiceover_src": "audio/voiceover.wav",
            "voiceover_volume": 1.0,
            "bgm_src": "bgm/curious.wav",
            "bgm_volume": 0.18,
            "bgm_ducked_volume": 0.06,
            "duck_fade_frames": 18,
            "duration_ms": 110_000,
        },
        "social": {
            "youtube_shorts": {
                "title": "Tidurmu Menentukan Harimu",
                "caption": "Ternyata tidur bukan cuma soal lelah. Simak sampai habis.",
                "hashtags": ["#tidur", "#kesehatan", "#fakta", "#edukasi", "#otak"],
            },
            "tiktok": {
                "title": "Fakta tidur",
                "caption": "Jam berapa kamu tidur semalam? Jawab di komentar.",
                "hashtags": ["#tidur", "#faktaunik", "#kesehatan", "#edukasi"],
            },
            "instagram_reels": {
                "title": "Fakta tidur",
                "caption": "Kebiasaan kecil yang menentukan harimu.",
                "hashtags": ["#tidur", "#wellness", "#fakta", "#edukasi"],
            },
            "thumbnail_text": "Tidurmu Menentukan Harimu",
            "pinned_comment": "Menurutmu, jam berapa waktu tidur terbaik?",
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "tests" / "fixtures" / "production_bundle_dummy.json",
    )
    parser.add_argument(
        "--copy-to-remotion",
        action="store_true",
        help="Also write remotion_project/src/production_bundle.json",
    )
    parser.add_argument(
        "--with-audio",
        action="store_true",
        help="Generate a silent 110s voiceover.wav for local Remotion previews",
    )
    args = parser.parse_args()

    bundle = normalize_bundle(build_raw_bundle())
    write_json(args.output, bundle)
    print(f"wrote {args.output}")

    if args.copy_to_remotion:
        target = ROOT / "remotion_project" / "src" / "production_bundle.json"
        write_json(target, bundle)
        print(f"wrote {target}")

    if args.with_audio:
        audio = ROOT / "remotion_project" / "public" / "audio" / "voiceover.wav"
        write_silence_wav(audio, 110_000)
        print(f"wrote {audio}")

    print(
        f"scenes={len(bundle.scenes)} frames={bundle.meta.total_duration_in_frames} "
        f"words={bundle.meta.word_count} templates={len({s.scene_template for s in bundle.scenes})}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
