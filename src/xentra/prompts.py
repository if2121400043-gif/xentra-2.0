"""Prompt construction and token-lean projections between roles.

Each downstream role receives only the slice of upstream data it needs. This is
the main defence against Azure OpenAI TPM 429s: the full ProductionBundle is
never sent back through the model.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .fact_repair import _best_scene, _best_sentence
from .roles import RoleSpec, load_role_sop
from .schemas import (
    MAX_TOTAL_FRAMES,
    MAX_WORDS,
    MIN_TOTAL_FRAMES,
    MIN_WORDS,
    STORYBOARD_TEMPLATE_CAP,
    ActionSceneKind,
    CanvasTone,
    CharacterPose,
    ColumnTone,
    ContentBrief,
    ContextPropKind,
    ContextPropMood,
    FactCheckReport,
    IconName,
    InfographicCardKind,
    Motif,
    MotionBeat,
    ProductionBundle,
    ResearchDossier,
    SceneLayoutKind,
    ScriptDraft,
    Storyboard,
    VisualDesignPlan,
    storyboard_template_budget,
    word_count,
)
from .visual_align import visual_scene_repair_targets

GLOBAL_RULES = """
- Bahasa Indonesia natural, conversational, tidak menggurui.
- Gaya referensi: narasi orang kedua yang penasaran, sesekali pertanyaan retoris, satu angka konkret per ide, dan analogi sehari-hari.
- Gaya visual: Flat 2D Editorial Vector Motion Graphics dengan komposisi layar dinamis per adegan, karakter vektor 2D ekspresif, dan animasi bertahap. Tanpa cio_intro dan tanpa maskot kartun konyol.
- Tidak ada adegan perkenalan. Scene 1 adalah hook tajam yang langsung bicara di detik 0.
- Scene terakhir wajib berisi pertanyaan diskusi untuk memancing komentar.
- Target 110-120 detik, 15-18 adegan, 230-265 kata, 1080x1920, 30 FPS (agar ritme bicara tetap tenang dan jelas).
- Fakta harus spesifik dan bisa dipertanggungjawabkan. Jangan mengarang sumber.
- Output hanya JSON sesuai kontrak. Jangan menulis kode, markdown, atau komentar.
""".strip()


def format_spec() -> dict[str, Any]:
    return {
        "language": "id-ID",
        "resolution": [1080, 1920],
        "fps": 30,
        "duration_seconds": [110, 120],
        "total_frames": [MIN_TOTAL_FRAMES, MAX_TOTAL_FRAMES],
        "scene_count": [15, 18],
        "word_count": [MIN_WORDS, MAX_WORDS],
        "mascot": False,
        "intro_scene": False,
    }


def build_system_prompt(role: RoleSpec, employees_dir: Path | str) -> str:
    sop = load_role_sop(role, employees_dir)
    schema = json.dumps(
        role.output_model.model_json_schema(),
        ensure_ascii=False,
        separators=(",", ":"),
    )
    return (
        f"{sop}\n\n"
        f"=== XENTRA 2.0 GLOBAL RULES ===\n{GLOBAL_RULES}\n\n"
        f"=== OUTPUT CONTRACT: {role.output_model.__name__} ===\n"
        f"{schema}"
    )


def build_user_prompt(payload: dict[str, Any] | list[Any] | str) -> str:
    if isinstance(payload, str):
        return payload
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


def build_repair_prompt(raw: str, error_summary: str) -> str:
    return (
        "Perbaiki JSON berikut agar lolos kontrak. Kembalikan JSON lengkap, "
        "bukan diff.\n\nERRORS:\n"
        f"{error_summary}\n\nPREVIOUS JSON:\n{raw}"
    )


def brief_payload(brief: ContentBrief) -> dict[str, Any]:
    return {
        "topic": brief.topic,
        "angle": brief.angle,
        "target_audience": brief.target_audience,
        "core_promise": brief.core_promise,
        "tone": brief.tone,
        "hook_direction": brief.hook_direction,
        "must_include": brief.must_include,
        "must_avoid": brief.must_avoid,
        "content_pillars": brief.content_pillars,
        "format": format_spec(),
    }


def research_input(brief: ContentBrief) -> dict[str, Any]:
    return {"brief": brief_payload(brief), "format": format_spec()}


def script_input(brief: ContentBrief, research: ResearchDossier) -> dict[str, Any]:
    return {
        "brief": brief_payload(brief),
        "research": {
            "thesis": research.thesis,
            "surprising_insight": research.surprising_insight,
            "facts": [
                {
                    "claim": fact.claim,
                    "explanation": fact.explanation,
                    "confidence": fact.confidence,
                }
                for fact in research.facts
            ],
            "stats": [
                {
                    "value": stat.value,
                    "label": stat.label,
                    "context": stat.context,
                }
                for stat in research.stats
            ],
            "misconceptions": [
                {"myth": item.myth, "reality": item.reality}
                for item in research.misconceptions
            ],
            "hook_angles": research.hook_angles,
        },
        "format": format_spec(),
    }


def factcheck_input(
    script: ScriptDraft, research: ResearchDossier
) -> dict[str, Any]:
    return {
        "script": {
            "title": script.title,
            "hook": script.hook,
            "scenes": [
                {"index": scene.index, "narration": scene.narration}
                for scene in script.scenes
            ],
            "closing_question": script.closing_question,
        },
        "research": {
            "facts": [
                {
                    "claim": fact.claim,
                    "explanation": fact.explanation,
                    "source_name": fact.source_name,
                    "source_url": fact.source_url,
                    "confidence": fact.confidence,
                }
                for fact in research.facts
            ],
            "stats": [
                {"value": stat.value, "label": stat.label, "context": stat.context}
                for stat in research.stats
            ],
            "sources": research.sources,
        },
        "review_policy": {
            "approval_rule": (
                "approved=true hanya jika tidak ada item unsupported, "
                "needs_context, atau corrected."
            ),
            "risk_flags": (
                "risk_flags bersifat advisory. Jangan membuat approved=false "
                "hanya karena risk_flags."
            ),
            "needs_context": (
                "Pakai needs_context hanya jika tanpa kualifikasi tambahan klaim "
                "berubah makna atau menyesatkan. Jika riset mendukung dan naskah "
                "sudah jelas, pakai verified."
            ),
            "sensational_topics": (
                "Topik yang mengejutkan tetap boleh verified selama riset "
                "mendukung. Nilai akurasi, bukan sensasionalnya."
            ),
            "corrected": (
                "Pakai corrected jika klaim perlu versi yang lebih akurat; tulis "
                "versi benar di corrected_text. Item corrected harus diperbaiki "
                "sebelum produksi."
            ),
            "numeric_tolerance": (
                "Jika angka di naskah berada dalam rentang yang didukung riset, "
                "atau merupakan pembulatan wajar, gunakan verified. Jangan "
                "menuntut angka persis jika riset memberi rentang."
            ),
            "correction_format": (
                "Untuk corrected, needs_context, atau unsupported: isi claim HANYA "
                "dengan kalimat persis dari naskah (DILARANG memasukkan komentar atau "
                "kata 'Namun, riset...' ke dalam field claim; taruh penjelasan di "
                "note), isi scene_index sesuai nomor adegannya, dan isi corrected_text "
                "dengan satu kalimat lengkap pengganti yang didukung research. "
                "Kalimat transisi/pertanyaan retoris umum yang tidak menyebut angka "
                "atau peristiwa spesifik jangan ditandai unsupported."
            ),
        },
    }


def storyboard_input(
    script: ScriptDraft, research: ResearchDossier
) -> dict[str, Any]:
    return {
        "title": script.title,
        "hook": script.hook,
        "required_scene_count": len(script.scenes),
        "scene_count_rule": (
            "Return exactly required_scene_count scenes, one storyboard scene "
            "per script scene. Do not merge, split, add, or drop scenes."
        ),
        "template_budget": {
            template.value: count
            for template, count in storyboard_template_budget(
                len(script.scenes)
            ).items()
        },
        "template_budget_rule": (
            "template_budget adalah target distribusi yang seimbang. Wajib: "
            "ketujuh template terpakai, scene 1 hook_kinetic dan scene terakhir "
            "discussion_cta masing-masing tepat satu kali, dan tidak ada template "
            f"yang muncul lebih dari {STORYBOARD_TEMPLATE_CAP} kali. Jika konten "
            "untuk sebuah template tidak tersedia, geser jatahnya ke "
            "hero_spotlight atau callout_quote."
        ),
        "visual_intent_rule": (
            "visual_intent wajib menyebut subjek konkret dan aksi yang sedang "
            "dibahas oleh narasi scene itu, baru jelaskan gerakan atau komposisi. "
            "Jangan hanya menulis 'kamera bergerak' atau visual generik yang bisa "
            "dipakai untuk topik lain."
        ),
        "scenes": [
            {
                "index": scene.index,
                "narration": scene.narration,
                "purpose": scene.purpose,
            }
            for scene in script.scenes
        ],
        "closing_question": script.closing_question,
        "available_stats": [
            {
                "value": stat.value,
                "label": stat.label,
                "context": stat.context,
            }
            for stat in research.stats
        ],
        "misconceptions": [
            {"myth": item.myth, "reality": item.reality}
            for item in research.misconceptions
        ],
        "key_facts": [fact.claim for fact in research.facts[:8]],
        "format": format_spec(),
    }


_VECTOR_LAYER_GUIDE = {
    "rect": "persegi/kotak bertepi membulat; isi x, y, width, height, rx di area 0..240",
    "circle": "lingkaran; isi cx, cy, r di area 0..240",
    "ellipse": "elips; isi cx, cy, rx, ry di area 0..240",
    "polygon": "poligon/segitiga/segi banyak; isi points='x1,y1 x2,y2 x3,y3'",
    "path": "path SVG 2D datar; isi d='M... L... Z' di viewBox 0 0 240 240",
    "line": "garis tegas; isi x1, y1, x2, y2",
}


def visual_input(
    brief: ContentBrief,
    research: ResearchDossier,
    script: ScriptDraft,
    storyboard: Storyboard,
) -> dict[str, Any]:
    return {
        "topic": brief.topic,
        "brief": brief_payload(brief),
        "research": {
            "thesis": research.thesis,
            "surprising_insight": research.surprising_insight,
            "facts": [
                {
                    "claim": fact.claim,
                    "explanation": fact.explanation,
                    "source_name": fact.source_name,
                }
                for fact in research.facts[:8]
            ],
            "stats": [
                {"value": stat.value, "label": stat.label, "context": stat.context}
                for stat in research.stats
            ],
            "misconceptions": [
                {"myth": item.myth, "reality": item.reality}
                for item in research.misconceptions
            ],
            "sources": research.sources[:5],
        },
        "script": {
            "title": script.title,
            "hook": script.hook,
            "scenes": [
                {
                    "index": scene.index,
                    "narration": scene.narration,
                    "purpose": scene.purpose,
                    "visual_note": scene.visual_note,
                }
                for scene in script.scenes
            ],
            "closing_question": script.closing_question,
        },
        "storyboard": [
            {
                "index": scene.index,
                "scene_template": scene.scene_template.value,
                "headline": scene.headline,
                "subheadline": scene.subheadline,
                "visual_intent": scene.visual_intent,
                "chapter_kicker": scene.chapter_kicker,
                "chapter_title": scene.chapter_title,
            }
            for scene in storyboard.scenes
        ],
        "scene_context_lock": {
            "source_of_truth": (
                "Narasi setiap scene adalah sumber kebenaran visual. Visual "
                "boleh menambah metafora infografis, tetapi tidak boleh mengganti "
                "subjek, aksi, tempat, atau objek yang sedang dibicarakan."
            ),
            "required_fields": {
                "context_anchor": (
                    "Salin persis 3-16 kata dari narasi scene yang sama. Anchor "
                    "harus menyebut subjek, aksi, tempat, atau objek konkret "
                    "yang menjadi pokok kalimat. Jangan memparafrase."
                ),
                "literal_visual": (
                    "Jelaskan apa yang benar-benar terlihat di frame: subjek "
                    "konkret + aksi + kartu infografis + pose presenter + prop konteks. "
                    "Minimal 5 kata. Pakai kata yang sama dari context_anchor "
                    "untuk subjek/aksi/tempat (bukan sinonim): minimal dua kata "
                    "konkret jika anchor punya banyak kata kunci, atau satu kata "
                    "jika anchor pendek. Lalu sebut objek topik yang dipakai di scene itu."
                ),
            },
            "per_scene_rule": (
                "Baca narration scene satu per satu sebelum memilih layout_mode, "
                "card_kind, presenter_pose, dan prop_mood. Jika narasi menyebut "
                "risiko/masalah/panas/bahaya, ubah presenter_pose ke surprised atau "
                "pointing dan prop_mood ke alert. Jangan memakai layout_mode "
                "yang sama berturut-turut untuk semua scene."
            ),
            "uniqueness_rule": (
                "Jangan memakai context_anchor atau literal_visual yang identik "
                "di dua scene. Setiap scene harus punya detail pembeda yang "
                "sesuai narasinya sendiri."
            ),
        },
        "topic_visual_lock": {
            "main_rule": (
                "Gaya visual adalah Flat 2D Editorial Vector Infographic dengan "
                "komposisi layar dinamis yang berubah fleksibel mengikuti alur "
                "cerita. Latar kertas terang bertekstur (#EAECE8), garis tinta "
                "tegas (#1E242B 3-4px), bayangan keras editorial (4px 4px 0px "
                "#1E242B) tanpa glow/blur."
            ),
            "dynamic_composition_rule": (
                "Variasikan layout_mode (SceneLayoutKind) di sepanjang video agar "
                "komposisi layar berubah fleksibel mengikuti cerita: hero_illustration "
                "(ilustrasi vektor besar + judul + stabilo #F4B844), character_reaction "
                "(karakter vektor 2D ekspresif + speech bubble / kartu bukti + objek), "
                "progressive_diagram (alur panah / grid angka / struk stempel bertahap), "
                "split_comparison (2 kolom perbandingan bebas tanpa hardcode MITOS/FAKTA), "
                "stat_spotlight (angka besar count-up + ikon vektor), interactive_cta "
                "(kartu kuis A/B/C penutup)."
            ),
            "motion_beat_rule": (
                "Pilih motion_beat sesuai jenis animasi adegan: enter_reveal, "
                "highlight_sweep (sapuan stabilo emas), step_stagger (muncul bertahap "
                "sinkron word timestamps), stamp_slam (hantaman stempel miring -8deg), "
                "count_up (penghitung angka naik), atau line_draw (animasi garis/panah)."
            ),
            "infographic_cards_rule": (
                "Pilih card_kind yang paling cocok dengan informasi scene dan isi "
                "datanya agar muncul bertahap (progressive reveal): receipt_stamp "
                "(struk rincian + stempel miring kontekstual), number_grid "
                "(matriks kotak angka tercentang; wajib grid_total 4-35 & "
                "grid_columns 3-7), two_column_compare (2 kolom bebas sesuai topik, "
                "JANGAN hardcode MITOS vs FAKTA), formula_flow ([Langkah 1] + "
                "[Langkah 2] -> Hasil), icon_columns (2-3 pilar ikon), stat_callout "
                "(angka kunci + progres), social_post (mockup postingan viral/klaim "
                "+ stempel cek fakta), mind_map (simpul pusat + 2-4 cabang relasi "
                "berpanah sinyal), timeline_flow (kronologi vertikal 2-4 fase "
                "bertahap), quiz_cta (pertanyaan + opsi A/B/C)."
            ),
            "chapter_persistence_rule": (
                "Kelompokkan scene berurutan dalam sub-bab yang sama dengan "
                "chapter_kicker dan chapter_title yang PERSIS sama agar banner atas "
                "tetap menempel konsisten dan hanya berganti saat berpindah bab."
            ),
            "presenter_rule": (
                "Karakter presenter 2D modular mendukung pose: neutral, explaining, "
                "surprised (kaget + butir keringat untuk data masalah/risiko), "
                "confident (kartu centang hijau), pointing (menunjuk kartu bukti/diagram), "
                "celebrating (penutup/CTA), atau none (saat layout butuh ruang penuh)."
            ),
            "action_scene_rule": (
                "WAJIB pilih action_scene dari action_scene_allowlist agar panggung "
                "memerankan adegan nyata sesuai kalimat naskah (contoh: handshake jika "
                "membahas bersalaman, greeting_wave jika menyapa/tersenyum, working_desk "
                "jika kerja di kantor, doctor_checkup untuk medis/rumah sakit, "
                "listening_empathy untuk mendengar/empati, team_discussion untuk diskusi). "
                "Gunakan 'none' hanya jika adegan murni fokus angka/grafik."
            ),
            "topic_object_rule": (
                "Rancang 2-4 topic_objects konkret sebagai prop vektor 2D datar. "
                "Pilih prop_kind dari prop_kind_allowlist yang paling sesuai, atau "
                "gunakan 'custom' dengan 4-14 VectorLayerDraft 2D di viewBox 0..240 "
                "bergaya outline tegas #1E242B. Set mood per scene: normal, alert "
                "(merah #E05246), atau success (hijau #1A9E75)."
            ),
            "palette_rule": (
                "Gunakan palet Flat 2D Editorial: background #EAECE8, surface "
                "#FAF7F0, primary #1D2B36, secondary #3B78B8, accent #F4B844, "
                "text #1E242B, success #1A9E75, danger #E05246. Selalu terang dan "
                "kontras tinggi."
            ),
            "forbidden": (
                "Dilarang keras memakai tema gelap/neon, efek glow/blur, diorama 3D, "
                "tumpukan kubus/bola/kerucut 3D primitif, label hardcode MITOS vs "
                "FAKTA jika tidak sesuai topik, atau teks filler generik."
            ),
        },
        "style_brief": {
            "format": "vertical 1080x1920",
            "render_style": "flat_2d_editorial_motion_graphics",
            "layout_mode_allowlist": [item.value for item in SceneLayoutKind],
            "motion_beat_allowlist": [item.value for item in MotionBeat],
            "card_kind_allowlist": [item.value for item in InfographicCardKind],
            "presenter_pose_allowlist": [item.value for item in CharacterPose],
            "action_scene_allowlist": [item.value for item in ActionSceneKind],
            "prop_mood_allowlist": [item.value for item in ContextPropMood],
            "prop_kind_allowlist": [item.value for item in ContextPropKind],
            "column_tone_allowlist": [item.value for item in ColumnTone],
            "canvas_tone_allowlist": [item.value for item in CanvasTone],
            "motif_allowlist": [item.value for item in Motif],
            "icon_allowlist": [icon.value for icon in IconName],
            "vector_layer_guide": _VECTOR_LAYER_GUIDE,
            "semantic_tokens": {
                "canvas_bg": "#EAECE8",
                "ink": "#1E242B",
                "header_navy": "#1D2B36",
                "card_cream": "#FAF7F0",
                "emerald_positive": "#1A9E75",
                "coral_negative": "#E05246",
                "warm_gold": "#F4B844",
                "editorial_blue": "#3B78B8",
            },
        },
    }


def visual_repair_input(
    visual: VisualDesignPlan,
    script: ScriptDraft,
    issues: list[str],
) -> dict[str, Any]:
    targets = visual_scene_repair_targets(visual, script, issues)
    return {
        "task": (
            "Perbaiki VisualDesignPlan berikut. Pertahankan palet, topic_objects, "
            "dan komposisi yang sudah baik; hanya perbaiki scene yang gagal "
            "kontrak narasi-visual. Kembalikan seluruh VisualDesignPlan yang valid."
        ),
        "failures": issues,
        "failing_scenes": targets,
        "rules": {
            "context_anchor": (
                "Salin persis 3-16 kata dari narasi scene yang sama. Jangan "
                "memparafrase dan jangan memakai anchor dari scene lain."
            ),
            "literal_visual": (
                "Tulis apa yang benar-benar terlihat: subjek konkret + aksi + "
                "kartu infografis + pose presenter + prop konteks. Wajib memakai "
                "kata yang sama dari context_anchor untuk subjek/aksi/tempat "
                "(bukan sinonim) dan menyebut objek topik yang dipakai."
            ),
            "required_words": (
                "Untuk setiap scene di failing_scenes, literal_visual wajib "
                "memuat minimal required_count kata dari required_words secara "
                "persis. Jangan memakai sinonim atau bentuk turunan."
            ),
            "visual_change": (
                "Jika scene gagal, sesuaikan layout_mode, card_kind, presenter_pose, "
                "prop_mood, atau illustration_props agar frame benar-benar "
                "menunjukkan konteks narasi."
            ),
            "uniqueness": (
                "Jangan memakai context_anchor atau literal_visual yang identik "
                "di dua scene. Setiap scene harus punya detail pembeda."
            ),
        },
        "script_scenes": [
            {"index": scene.index, "narration": scene.narration}
            for scene in script.scenes
        ],
        "previous_plan": visual.model_dump(mode="json", exclude_defaults=True),
    }


def sound_input(storyboard: Storyboard) -> dict[str, Any]:
    return {
        "total_estimated_seconds": round(
            sum(scene.estimated_seconds for scene in storyboard.scenes), 2
        ),
        "scenes": [
            {
                "index": scene.index,
                "scene_template": scene.scene_template.value,
                "estimated_seconds": scene.estimated_seconds,
                "transition_in": scene.transition_in.value,
                "transition_out": scene.transition_out.value,
            }
            for scene in storyboard.scenes
        ],
    }


def voice_input(script: ScriptDraft) -> dict[str, Any]:
    return {
        "title": script.title,
        "scenes": [
            {"index": scene.index, "narration": scene.narration}
            for scene in script.scenes
        ],
        "closing_question": script.closing_question,
        "voice": "id-ID-ArdiNeural",
    }


def qa_input(
    bundle: ProductionBundle,
    issues: list[str],
    visual: VisualDesignPlan | None = None,
) -> dict[str, Any]:
    template_counts: dict[str, int] = {}
    for scene in bundle.scenes:
        key = scene.scene_template.value
        template_counts[key] = template_counts.get(key, 0) + 1

    visual_by_index = (
        {scene.index: scene for scene in visual.scenes} if visual else {}
    )
    visual_context: list[dict[str, Any]] = []
    for scene in bundle.scenes:
        visual_scene = visual_by_index.get(scene.index)
        if visual_scene is None:
            continue
        visual_context.append(
            {
                "index": scene.index,
                "context_anchor": visual_scene.context_anchor,
                "literal_visual": visual_scene.literal_visual,
                "layout_mode": visual_scene.layout_mode.value,
                "card_kind": visual_scene.card_kind.value,
                "canvas_tone": visual_scene.canvas_tone.value,
                "motif": visual_scene.motif.value,
                "presenter_pose": visual_scene.presenter_pose.value,
                "prop_mood": visual_scene.prop_mood.value,
                "chapter_kicker": visual_scene.chapter_kicker,
                "chapter_title": visual_scene.chapter_title,
                "illustrations": [
                    {
                        "object_id": prop.object_id,
                        "mood": prop.mood.value,
                        "scale": prop.scale,
                    }
                    for prop in visual_scene.illustration_props
                ],
            }
        )

    return {
        "meta": bundle.meta.model_dump(mode="json"),
        "issues_from_normalizer": issues,
        "template_counts": template_counts,
        "scenes": [
            {
                "index": scene.index,
                "scene_template": scene.scene_template.value,
                "duration_in_frames": scene.duration_in_frames,
                "word_count": word_count(scene.narration),
                "word_timestamps": len(scene.words),
                "headline": scene.headline,
                "narration": scene.narration,
            }
            for scene in bundle.scenes
        ],
        "visual_context": visual_context,
        "first_narration": bundle.scenes[0].narration,
        "last_narration": bundle.scenes[-1].narration,
        "social": {
            "youtube_title": bundle.social.youtube_shorts.title,
            "tiktok_caption": bundle.social.tiktok.caption,
            "hashtags": bundle.social.tiktok.hashtags,
        },
    }


def social_input(
    brief: ContentBrief,
    research: ResearchDossier,
    script: ScriptDraft,
) -> dict[str, Any]:
    return {
        "topic": brief.topic,
        "target_audience": brief.target_audience,
        "tone": brief.tone,
        "title": script.title,
        "hook": script.hook,
        "key_facts": [fact.claim for fact in research.facts[:5]],
        "stats": [
            {"value": stat.value, "label": stat.label}
            for stat in research.stats[:3]
        ],
        "closing_question": script.closing_question,
        "platforms": ["youtube_shorts", "tiktok", "instagram_reels"],
    }


def script_revision_input(
    script: ScriptDraft,
    feedback: str,
    *,
    current_seconds: float | None = None,
    research: ResearchDossier | None = None,
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "previous_script": {
            "title": script.title,
            "hook": script.hook,
            "scenes": [
                {
                    "index": scene.index,
                    "word_count": word_count(scene.narration),
                    "narration": scene.narration,
                }
                for scene in script.scenes
            ],
            "closing_question": script.closing_question,
        },
        "feedback": feedback,
        "current_word_count": sum(
            word_count(scene.narration) for scene in script.scenes
        ),
        "word_count_range": [MIN_WORDS, MAX_WORDS],
        "format": format_spec(),
    }
    if research is not None:
        payload["research_facts"] = [
            {
                "claim": fact.claim,
                "explanation": fact.explanation,
                "source_name": fact.source_name,
            }
            for fact in research.facts
        ]
    if current_seconds is not None:
        payload["current_estimated_seconds"] = round(current_seconds, 2)
    return payload


def factcheck_revision_input(
    script: ScriptDraft,
    report: FactCheckReport,
    research: ResearchDossier,
) -> dict[str, Any]:
    must_fix: list[dict[str, Any]] = []
    for index, item in enumerate(report.blocking_items):
        if item.note:
            required_fix = item.note
        elif item.verdict == "needs_context":
            required_fix = "Tambahkan konteks yang membuat klaim ini akurat."
        elif item.verdict == "corrected":
            required_fix = "Terapkan versi klaim yang benar dari laporan fact-check."
        else:
            required_fix = "Ganti dengan fakta yang didukung riset atau hapus klaim ini."

        corrected_text = item.corrected_text
        if not corrected_text and index < len(report.corrected_claims):
            corrected_text = report.corrected_claims[index]

        matched_scene_index = item.scene_index
        matched_sentence = ""
        if (
            matched_scene_index is not None
            and 1 <= matched_scene_index <= len(script.scenes)
        ):
            matched_sentence = (
                _best_sentence(
                    script.scenes[matched_scene_index - 1].narration,
                    item.claim,
                )
                or ""
            )
        if not matched_sentence:
            found = _best_scene(script.scenes, item.claim)
            if found is not None:
                matched_scene_index = found[0] + 1
                matched_sentence = found[1]

        must_fix.append(
            {
                "claim": item.claim,
                "verdict": item.verdict,
                "required_fix": required_fix,
                "source": item.source,
                "scene_index": matched_scene_index,
                "matched_sentence": matched_sentence,
                "corrected_text": corrected_text,
            }
        )

    return {
        "task": (
            "Revisi naskah agar semua item must_fix selesai. Jangan menulis "
            "naskah baru dari nol. Pertahankan jumlah adegan, urutan, hook, "
            "dan pertanyaan penutup."
        ),
        "previous_script": {
            "title": script.title,
            "hook": script.hook,
            "scenes": [
                {"index": scene.index, "narration": scene.narration}
                for scene in script.scenes
            ],
            "closing_question": script.closing_question,
        },
        "fact_check": {
            "approved": report.approved,
            "items": [
                {
                    "claim": item.claim,
                    "verdict": item.verdict,
                    "note": item.note,
                    "source": item.source,
                }
                for item in report.items
            ],
            "corrected_claims": report.corrected_claims,
            "risk_flags": report.risk_flags,
            "reviewer_note": report.reviewer_note,
        },
        "must_fix": must_fix,
        "risk_flags_to_address": report.risk_flags,
        "research_facts": [
            {
                "claim": fact.claim,
                "explanation": fact.explanation,
                "source_name": fact.source_name,
                "confidence": fact.confidence,
            }
            for fact in research.facts
        ],
        "constraints": {
            "scene_count": len(script.scenes),
            "word_count_range": [MIN_WORDS, MAX_WORDS],
            "current_word_count": sum(
                word_count(scene.narration) for scene in script.scenes
            ),
            "instruction": (
                "Wajib: (1) selesaikan setiap must_fix pada scene_index / "
                "matched_sentence yang ditunjuk; (2) pertahankan jumlah adegan dan "
                f"{MIN_WORDS}-{MAX_WORDS} kata; (3) untuk needs_context, tambahkan kualifikasi dari "
                "note atau corrected_text tanpa menghapus adegan; (4) untuk "
                "unsupported atau corrected, HAPUS matched_sentence yang bermasalah "
                "dan ganti dengan fakta dari research_facts atau corrected_text "
                "(jangan hanya memparafrase klaim yang ditolak); (5) jangan "
                "menambahkan fakta baru di luar research_facts; (6) jika risk_flags "
                "meminta konteks, tambahkan konteks itu juga; (7) jika corrected_text "
                "tersedia, gunakan kalimat itu persis dan jangan memparafrase angka."
            ),
        },
        "format": format_spec(),
    }
