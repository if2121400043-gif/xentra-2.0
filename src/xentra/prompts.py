"""Prompt construction and token-lean projections between roles.

Each downstream role receives only the slice of upstream data it needs. This is
the main defence against Azure OpenAI TPM 429s: the full ProductionBundle is
never sent back through the model.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .roles import RoleSpec, load_role_sop
from .schemas import (
    MAX_WORDS,
    MIN_WORDS,
    STORYBOARD_TEMPLATE_CAP,
    ContentBrief,
    DioramaCamera,
    DioramaEnvironment,
    DioramaGround,
    DioramaLighting,
    DioramaPropKind,
    FactCheckReport,
    IconName,
    PrimitiveKind,
    ProductionBundle,
    ResearchDossier,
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
- 100% tanpa maskot, tanpa karakter kartun, tanpa cio_intro.
- Tidak ada adegan perkenalan. Scene 1 adalah hook tajam yang langsung bicara di detik 0.
- Scene terakhir wajib berisi pertanyaan diskusi untuk memancing komentar.
- Target 110-120 detik, 15-18 adegan, 280-310 kata, 1080x1920, 60 FPS.
- Fakta harus spesifik dan bisa dipertanggungjawabkan. Jangan mengarang sumber.
- Output hanya JSON sesuai kontrak. Jangan menulis kode, markdown, atau komentar.
""".strip()


def format_spec() -> dict[str, Any]:
    return {
        "language": "id-ID",
        "resolution": [1080, 1920],
        "fps": 60,
        "duration_seconds": [110, 120],
        "total_frames": [6600, 7200],
        "scene_count": [15, 18],
        "word_count": [280, 310],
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
                "Untuk corrected atau needs_context, isi corrected_text dengan "
                "satu kalimat lengkap pengganti, isi claim dengan kalimat lengkap "
                "dari naskah, dan isi scene_index jika tahu adegannya. Urutkan "
                "corrected_claims sejajar dengan item corrected/needs_context."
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


_PRIMITIVE_GUIDE = {
    "box": "balok/kubus; scale = lebar, tinggi, kedalaman",
    "sphere": "bola; scale = diameter",
    "cone": "kerucut/piramida; scale = lebar, tinggi, kedalaman",
    "cylinder": "tabung/silinder; scale = diameter, tinggi, diameter",
    "torus": "cincin/donat; scale = diameter luar, tinggi, diameter luar",
    "capsule": "kapsul/organik membulat; scale = lebar, tinggi, kedalaman",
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
                {"claim": fact.claim, "explanation": fact.explanation}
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
            }
            for scene in storyboard.scenes
        ],
        "scene_context_lock": {
            "source_of_truth": (
                "Narasi setiap scene adalah sumber kebenaran visual. Visual "
                "boleh menambah metafora, tetapi tidak boleh mengganti subjek, "
                "aksi, tempat, atau objek yang sedang dibicarakan."
            ),
            "required_fields": {
                "context_anchor": (
                    "Salin persis 3-16 kata dari narasi scene yang sama. Anchor "
                    "harus menyebut subjek, aksi, tempat, atau objek konkret "
                    "yang menjadi pokok kalimat. Jangan memparafrase."
                ),
                "literal_visual": (
                    "Jelaskan apa yang benar-benar terlihat di frame: subjek "
                    "konkret + aksi + objek pendukung + tempat. Minimal 5 kata. "
                    "Pakai kata yang sama dari context_anchor untuk subjek/aksi/"
                    "tempat (bukan sinonim): minimal dua kata konkret jika "
                    "anchor punya banyak kata kunci, atau satu kata jika anchor "
                    "pendek. Lalu sebut objek topik yang dipakai di scene itu."
                ),
            },
            "per_scene_rule": (
                "Baca narration scene satu per satu sebelum memilih props. Jika "
                "narasi menyebut 'mencium bangkai', frame harus memperlihatkan "
                "komodo dan bangkai/aroma, bukan komodo generik di savana. Jika "
                "narasi menyebut laboratorium, kamar, laut, atau jalan, "
                "environment dan ground harus mengikuti tempat itu. Jangan "
                "memakai satu komposisi topik yang sama untuk semua scene."
            ),
            "example": {
                "narration": (
                    "Komodo bisa mencium bangkai dari jarak sepuluh kilometer."
                ),
                "context_anchor": (
                    "mencium bangkai dari jarak sepuluh kilometer"
                ),
                "literal_visual": (
                    "Komodo di savana mengangkat kepala, gelombang bau menuju "
                    "bangkai yang tergeletak di kejauhan."
                ),
            },
            "failure_rule": (
                "Jika literal_visual bisa dipakai untuk scene lain tanpa "
                "mengubah satu kata pun, visual itu terlalu generik. Tulis "
                "ulang dengan detail yang hanya benar untuk scene ini."
            ),
            "uniqueness_rule": (
                "Jangan memakai context_anchor atau literal_visual yang identik "
                "di dua scene. Setiap scene harus punya detail pembeda yang "
                "sesuai narasinya sendiri."
            ),
        },
        "topic_visual_lock": {
            "main_rule": (
                "Semua yang tampil harus lahir dari topik ini: subjek, latar, "
                "bentuk, ikon, properti, warna, dan suasana. Jika topiknya A, "
                "penonton harus bisa menebak A tanpa membaca judul. Jangan pakai "
                "template visual generik yang bisa dipakai untuk topik lain."
            ),
            "visual_bible_rule": (
                "Isi visual_bible lebih dulu, lalu turunkan semua scene dari "
                "sana. subject = objek/fenomena konkret yang dibahas. setting = "
                "lokasi fisik yang paling tepat. atmosphere = suhu, cahaya, dan "
                "emosi tempat itu. motifs = 3-6 detail khas yang harus berulang. "
                "icon_story = urutan ikon yang menceritakan alur video."
            ),
            "topic_object_rule": (
                "Rancang 2-3 topic_objects low-poly yang benar-benar menyerupai "
                "subjek topik, bukan bentuk abstrak. Setiap objek adalah gabungan "
                "4-12 primitif dan harus dikenali dari siluetnya. Objek boleh "
                "dipakai ulang di banyak scene. Setiap scene wajib memakai minimal "
                "satu prop kind='custom' dengan object_id yang valid dan "
                "emphasis=true. Props generik hanya pelengkap, bukan pengganti "
                "objek topik."
            ),
            "primitive_space": (
                "Primitif memakai ruang lokal objek. +Y ke atas, +Z menghadap "
                "kamera. Bangun objek dari bawah: alas berada di y=0, lalu naik. "
                "Posisi -4..4, y 0..5, z -4..4. Rotasi dalam derajat. Warna tiap "
                "primitif harus warna nyata subjek (mis. sisik cokelat, batu "
                "kelabu, lava oranye), bukan warna acak. Pusatkan objek di x=0 "
                "dan z=0; ukuran total yang aman adalah 1-3 unit lebar dan 1-3 "
                "unit tinggi agar pas di frame bersama teks. Jangan membuat objek "
                "raksasa yang memenuhi layar."
            ),
            "silhouette_recipes": {
                "hewan": (
                    "Badan capsule/box memanjang di X + kepala box/cone di ujung "
                    "+X + 4 kaki cylinder + ekor cone di ujung -X + detail khas "
                    "(cula, tanduk, sirip, sayap). Contoh komodo: badan capsule, "
                    "kepala box, 4 kaki cylinder, ekor cone panjang, lidah "
                    "bercabang."
                ),
                "gunung/landscape": (
                    "Kerucut besar sebagai badan + kerucut terpotong/box sebagai "
                    "kawah + asap sphere kecil + batu dodecahedron di kaki."
                ),
                "organ tubuh": (
                    "Dua belahan sphere + beberapa lobus sphere kecil di permukaan "
                    "+ pembuluh capsule/cylinder. Jangan hanya satu bola."
                ),
                "mesin/teknologi": (
                    "Badan box + panel box tipis + layar box/plane + kaki cylinder "
                    "+ antena cylinder + lampu sphere kecil emissive."
                ),
                "tumbuhan": (
                    "Batang cylinder + 3-5 daun cone/sphere pipih + buah sphere "
                    "kecil. Arahkan daun keluar dari batang."
                ),
                "makanan": (
                    "Bentuk dasar sphere/cylinder + lapisan box tipis + topping "
                    "sphere kecil. Warna harus warna makanan asli."
                ),
                "bangunan/tempat": (
                    "Badan box + atap cone/box + pintu box tipis + jendela box "
                    "emissive + elemen khas (kubah, menara, papan nama)."
                ),
            },
            "silhouette_rule": (
                "Objektif: dari siluet saja, orang harus bisa menebak subjeknya. "
                "Gunakan minimal 4 primitif dan maksimal 12. Jangan memakai torus "
                "atau bola sebagai hiasan tanpa makna. Detail kecil harus punya "
                "peran: mata, cula, daun, roda, jendela, atau lapisan. Untuk "
                "hewan, kendaraan, dan benda memanjang, bentangkan sumbu "
                "terpanjang di X (kiri-kanan) agar profilnya terbaca dari kamera; "
                "jangan menghadap kamera."
            ),
            "composition_rule": (
                "Subjek topik harus menjadi fokus utama setiap scene. Letakkan "
                "di area 45-70% tinggi frame, sisakan 0-40% untuk headline dan "
                "72-82% untuk subtitle. Jangan menaruh objek topik di belakang "
                "teks utama. Objek yang lebar atau tinggi (lebih dari 2 unit) "
                "sebaiknya memakai z -1..-2.5 agar tidak membesar di depan kamera; "
                "hindari z > 0.6 karena objek akan menutupi subtitle atau tombol "
                "CTA. Pada template discussion_cta, sisakan area 58-80% untuk "
                "pertanyaan dan tombol."
            ),
            "environment_rule": (
                "Pilih environment yang paling dekat dengan setting topik. Jika "
                "tidak ada yang persis, pilih yang paling mendekati lalu ubah "
                "ground, lighting, dan palet agar terasa seperti tempat itu. "
                "Jangan memakai environment yang bertentangan dengan topik."
            ),
            "palette_rule": (
                "Ambil palet dari dunia topik: warna tanah, air, langit, batu, "
                "kulit, daun, logam, atau cahaya khas subjek. Palet harus berbeda "
                "secara nyata antar topik. Jangan default ke navy-teal-pasir jika "
                "topik tidak berada di laut. Teks harus tetap kontras tinggi: "
                "background gelap dengan text terang, atau sebaliknya."
            ),
            "mood_rule": (
                "Suasana harus mengikuti topik: panas/kering, lembap/gelap, "
                "dingin/bersih, ramai/industrial, sunyi/angkasa, dan seterusnya. "
                "Gunakan lighting, fog, warna langit, dan kecepatan kamera untuk "
                "membangun suasana itu."
            ),
            "icon_rule": (
                "Ikon dipilih dari icon_allowlist dan harus mewakili konsep nyata "
                "di topik. Jangan memakai ikon generik jika ada ikon topik yang "
                "lebih tepat. Gunakan minimal 5 ikon berbeda."
            ),
            "background_rule": (
                "background_variant adalah lapisan pendukung. Pilih yang selaras "
                "dengan suasana: waves untuk air, particles untuk debu/salju, "
                "grid untuk teknologi, nebula untuk angkasa, spotlight untuk "
                "panggung, orb untuk energi, aurora untuk cahaya magis. Jangan "
                "memilih varian yang bertentangan dengan topik."
            ),
            "forbidden": (
                "Tanpa maskot, tanpa karakter kartun, tanpa manusia, tanpa teks "
                "di dalam dunia 3D, tanpa bentuk acak yang tidak terkait topik."
            ),
        },
        "style_brief": {
            "format": "vertical 1080x1920",
            "mood": (
                "3D low-poly cinematic diorama yang spesifik untuk topik, "
                "premium, high contrast, tidak ramai"
            ),
            "render_style": "diorama",
            "no_mascot": True,
            "no_people": True,
            "no_text_inside_3d": True,
            "icon_allowlist_only": True,
            "coordinates": {
                "x": "-7..7 (kiri ke kanan)",
                "y": "0..4 (0 = menyentuh tanah)",
                "z": "-6..6 (jauh ke dekat)",
                "scale": "0.3..3",
                "rotation_y": "-180..180 derajat",
            },
            "prop_rule": (
                "Isi 2-4 props per scene. Wajib ada minimal satu custom topic "
                "object. Pilih props pendukung yang menjelaskan ide, bukan "
                "dekorasi acak. Tandai maksimal satu prop dengan emphasis=true."
            ),
            "composition": (
                "Letakkan subjek utama di area 45-70% tinggi frame, di tengah "
                "atau sedikit ke samping. Sisakan bagian atas untuk headline dan "
                "area 72-82% untuk subtitle. Objek yang berdiri di tanah memakai "
                "y=0; y>0 hanya untuk objek yang memang melayang."
            ),
            "icon_allowlist": [icon.value for icon in IconName],
            "environment_allowlist": [
                item.value for item in DioramaEnvironment
            ],
            "camera_allowlist": [item.value for item in DioramaCamera],
            "lighting_allowlist": [item.value for item in DioramaLighting],
            "ground_allowlist": [item.value for item in DioramaGround],
            "prop_allowlist": [
                item.value
                for item in DioramaPropKind
                if item is not DioramaPropKind.CUSTOM
            ],
            "primitive_allowlist": [
                item.value for item in PrimitiveKind
            ],
            "primitive_guide": _PRIMITIVE_GUIDE,
            "topic_object_limits": {
                "objects": "2-3",
                "primitives_per_object": "4-12",
                "every_scene_needs_custom_object": True,
                "custom_prop_example": {
                    "kind": "custom",
                    "object_id": "komodo",
                    "x": 0.0,
                    "y": 0.0,
                    "z": -1.2,
                    "scale": 1.1,
                    "rotation_y": -22.0,
                    "emphasis": True,
                },
                "topic_object_example": {
                    "id": "komodo",
                    "label": "Komodo",
                    "description": (
                        "Kadal raksasa: badan berat, kepala memanjang, empat kaki "
                        "pendek, ekor panjang, sisik cokelat."
                    ),
                    "primitives": [
                        {
                            "shape": "capsule",
                            "position": [0, 0.55, 0],
                            "scale": [1.7, 0.5, 0.85],
                            "color": "#6B5A45",
                        },
                        {
                            "shape": "box",
                            "position": [1.1, 0.62, 0],
                            "scale": [0.62, 0.4, 0.5],
                            "color": "#7A664D",
                        },
                        {
                            "shape": "box",
                            "position": [1.5, 0.54, 0],
                            "scale": [0.38, 0.26, 0.36],
                            "color": "#8A7558",
                        },
                        {
                            "shape": "cone",
                            "position": [-1.05, 0.42, 0],
                            "scale": [0.42, 1.1, 0.42],
                            "rotation": [0, 0, 90],
                            "color": "#5F4F3C",
                        },
                        {
                            "shape": "cylinder",
                            "position": [-0.55, 0.18, 0.3],
                            "scale": [0.2, 0.36, 0.2],
                            "color": "#5A4A38",
                        },
                        {
                            "shape": "cylinder",
                            "position": [0.55, 0.18, 0.3],
                            "scale": [0.2, 0.36, 0.2],
                            "color": "#5A4A38",
                        },
                        {
                            "shape": "cylinder",
                            "position": [-0.55, 0.18, -0.3],
                            "scale": [0.22, 0.38, 0.22],
                            "color": "#5A4A38",
                        },
                        {
                            "shape": "cylinder",
                            "position": [0.55, 0.18, -0.3],
                            "scale": [0.22, 0.38, 0.22],
                            "color": "#5A4A38",
                        },
                    ],
                },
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
                "objek pendukung + tempat. Wajib memakai kata yang sama dari "
                "context_anchor untuk subjek/aksi/tempat (bukan sinonim) dan "
                "menyebut objek topik yang dipakai."
            ),
            "required_words": (
                "Untuk setiap scene di failing_scenes, literal_visual wajib "
                "memuat minimal required_count kata dari required_words secara "
                "persis. Jangan memakai sinonim atau bentuk turunan."
            ),
            "visual_change": (
                "Jika scene gagal, ubah props, environment, ground, camera, atau "
                "posisi objek agar frame benar-benar menunjukkan konteks narasi. "
                "Jangan hanya mengganti teks anchor."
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
        "previous_plan": visual.model_dump(mode="json"),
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
                "environment": visual_scene.diorama_environment.value,
                "ground": visual_scene.diorama_ground.value,
                "props": [
                    {
                        "kind": prop.kind.value,
                        "object_id": prop.object_id,
                    }
                    for prop in visual_scene.diorama_props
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
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "previous_script": {
            "title": script.title,
            "hook": script.hook,
            "scenes": [
                {"index": scene.index, "narration": scene.narration}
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

        must_fix.append(
            {
                "claim": item.claim,
                "verdict": item.verdict,
                "required_fix": required_fix,
                "source": item.source,
                "scene_index": item.scene_index,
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
                "Wajib: (1) selesaikan setiap must_fix; (2) pertahankan jumlah "
                "adegan dan 280-310 kata; (3) untuk needs_context, tambahkan "
                "kualifikasi dari note atau corrected_text tanpa menghapus "
                "adegan; (4) untuk unsupported atau corrected, ganti klaim "
                "dengan fakta dari research_facts atau corrected_text; (5) "
                "jangan menambahkan fakta baru di luar research_facts; (6) jika "
                "risk_flags meminta konteks, tambahkan konteks itu juga; (7) "
                "jika corrected_text tersedia, gunakan kalimat itu persis dan "
                "jangan memparafrase angka."
            ),
        },
        "format": format_spec(),
    }
