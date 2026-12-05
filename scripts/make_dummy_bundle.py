"""Create a complete, valid dummy ProductionBundle for tests and Remotion dev."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from xentra.normalizer import normalize_bundle
from xentra.schemas import FPS
from xentra.utils import distribute_evenly, frames_to_ms, write_json, write_silence_wav

NARRATION = (
    "Tidur yang cukup ternyata membantu otak menyimpan ingatan dan menjaga "
    "suasana hati tetap lebih stabil setiap hari baik."
)
TOKENS = NARRATION.split()
assert len(TOKENS) == 18, len(TOKENS)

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
DURATIONS = [412] * 15 + [420]
assert sum(DURATIONS) == 6600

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
BACKGROUNDS = ["aurora", "grid", "orb", "particles", "waves", "nebula", "spotlight"]
TRANSITIONS = ["fade", "slide_left", "slide_up", "zoom", "wipe"]
ACCENTS = ["#F59E0B", "#22D3EE", "#A78BFA", "#34D399"]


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
            "background_variant": BACKGROUNDS[index % len(BACKGROUNDS)],
            "transition_in": TRANSITIONS[index % len(TRANSITIONS)],
            "transition_out": TRANSITIONS[(index + 1) % len(TRANSITIONS)],
            "bullets": ["Memori lebih tajam", "Mood lebih stabil"],
            "stat": {"value": "", "label": "", "caption": "", "bars": []},
            "comparison": {
                "left": {"label": "", "title": "", "points": []},
                "right": {"label": "", "title": "", "points": []},
                "verdict": "",
            },
            "process": {"steps": []},
            "quote": {"text": "", "attribution": "", "stamp": "FAKTA"},
            "cta": {"question": "", "prompt": "", "keywords": []},
            "sfx": [{"name": "whoosh", "frame": 0, "volume": 0.45}],
            "words": _words(duration),
        }

        if template == "data_counter":
            scene["stat"] = {
                "value": "73%",
                "label": "Responden merasa lebih fokus",
                "caption": "Ilustrasi data untuk dummy bundle",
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
                    "label": "MITOS",
                    "title": "Tidur 4 jam cukup",
                    "points": ["Terlihat produktif", "Tidak butuh istirahat"],
                },
                "right": {
                    "label": "FAKTA",
                    "title": "7-9 jam dibutuhkan",
                    "points": ["Memori lebih tajam", "Mood lebih stabil"],
                },
                "verdict": "Kurang tidur menumpuk dari hari ke hari.",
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
                "stamp": "FAKTA",
            }
            scene["sfx"].append({"name": "pop", "frame": 60, "volume": 0.3})

        if template == "discussion_cta":
            scene["cta"] = {
                "question": "Menurutmu, jam berapa waktu tidur terbaik?",
                "prompt": "Tulis jawabanmu di komentar.",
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
            "fps": 60,
            "width": 1080,
            "height": 1920,
            "codec": "h264",
            "crf": 18,
        },
        "theme": {
            "background": "#070B18",
            "surface": "#101827",
            "primary": "#6366F1",
            "secondary": "#22D3EE",
            "accent": "#F59E0B",
            "text": "#F8FAFC",
            "muted": "#94A3B8",
            "success": "#34D399",
            "gradient_start": "#0B1024",
            "gradient_end": "#1E1B4B",
        },
        "layout": {
            "safe_area_top": 170,
            "safe_area_bottom": 300,
            "side_padding": 64,
        },
        "subtitle": {
            "active_color": "#FDE047",
            "inactive_color": "#F8FAFC",
            "stroke_color": "#020617",
            "panel_color": "#020617B3",
            "font_size": 54,
            "max_words_per_line": 4,
            "bottom_offset": 300,
        },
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
