from __future__ import annotations

from collections import Counter

import pytest
from pydantic import ValidationError

from xentra.schemas import (
    STORYBOARD_TEMPLATE_CAP,
    FactCheckItem,
    FactCheckReport,
    IconName,
    ProductionBundle,
    SceneTemplate,
    SceneVisual,
    ScriptDraft,
    ScriptScene,
    Storyboard,
    VisualDesignPlan,
    storyboard_template_budget,
    word_count,
)


def _scene(index: int, narration: str) -> ScriptScene:
    return ScriptScene(index=index, narration=narration)


def _script_with(narration: str, last: str) -> ScriptDraft:
    scenes = [_scene(index, narration) for index in range(1, 15)]
    scenes.append(_scene(15, last))
    return ScriptDraft(
        title="Tidur dan Otak Manusia",
        hook="Tidur bukan waktu yang terbuang.",
        scenes=scenes,
        closing_question="Jam berapa kamu biasanya tidur?",
    )


def test_scene_visual_accepts_egg_icon() -> None:
    visual = SceneVisual(index=1, icon="Egg")

    assert visual.icon is IconName.EGG


def test_scene_visual_normalizes_icon_spelling() -> None:
    assert SceneVisual(index=1, icon="alarm clock").icon is IconName.ALARM_CLOCK
    assert SceneVisual(index=1, icon="check_circle_2").icon is IconName.CHECK_CIRCLE


def test_scene_visual_maps_common_unknown_icons() -> None:
    assert SceneVisual(index=1, icon="Dna").icon is IconName.DNA
    assert SceneVisual(index=1, icon="ruler").icon is IconName.SCALE
    assert SceneVisual(index=1, icon="PawPrint").icon is IconName.PAW_PRINT


def test_scene_visual_never_fails_on_stray_icon() -> None:
    visual = SceneVisual(index=1, icon="DefinitelyNotAnIcon")

    assert visual.icon in set(IconName)


def _topic_object(object_id: str = "sleep_brain") -> dict:
    return {
        "id": object_id,
        "label": "Otak yang sedang tidur",
        "description": "Otak dengan gelombang tidur dan memori yang mengendap.",
        "prop_kind": "brain_sleep",
        "layers": [],
    }


_LAYOUT_CYCLE = [
    "hero_illustration",
    "character_reaction",
    "progressive_diagram",
    "split_comparison",
    "stat_spotlight",
    "interactive_cta",
]


def _visual_scene(
    index: int,
    icon: str,
    object_id: str = "sleep_brain",
) -> SceneVisual:
    return SceneVisual(
        index=index,
        icon=icon,
        layout_mode=_LAYOUT_CYCLE[index % len(_LAYOUT_CYCLE)],
        illustration_props=[
            {
                "object_id": object_id,
                "mood": "normal",
                "scale": 1.0,
                "emphasis": True,
            }
        ],
    )


def test_visual_plan_accepts_egg_scenes() -> None:
    icons = ["Eye", "Brain", "Egg", "Egg", "Flame"] + ["Sparkles"] * 10
    plan = VisualDesignPlan(
        topic_objects=[_topic_object()],
        scenes=[
            _visual_scene(index, icon)
            for index, icon in enumerate(icons, start=1)
        ],
    )

    assert plan.scenes[2].icon is IconName.EGG
    assert plan.scenes[3].icon is IconName.EGG
    assert plan.topic_objects[0].id == "sleep_brain"
    assert plan.scenes[0].illustration_props[0].object_id == "sleep_brain"


def test_visual_plan_auto_injects_topic_object_in_every_scene() -> None:
    icons = ["Eye", "Brain", "Egg", "Flame", "Sparkles"] + ["Sparkles"] * 10
    scenes = [
        _visual_scene(index, icon)
        for index, icon in enumerate(icons, start=1)
    ]
    scenes[4].illustration_props = []

    plan = VisualDesignPlan(
        topic_objects=[_topic_object()],
        scenes=scenes,
    )

    assert plan.scenes[4].illustration_props[0].object_id == "sleep_brain"
    assert plan.scenes[4].illustration_props[0].emphasis is True


def test_visual_plan_repairs_unknown_topic_object_reference() -> None:
    icons = ["Eye", "Brain", "Egg", "Flame", "Sparkles"] + ["Sparkles"] * 10
    plan = VisualDesignPlan(
        topic_objects=[_topic_object()],
        scenes=[
            _visual_scene(index, icon, object_id="missing.object")
            for index, icon in enumerate(icons, start=1)
        ],
    )

    assert all(
        scene.illustration_props[0].object_id == "sleep_brain"
        for scene in plan.scenes
    )


def test_visual_plan_requires_dynamic_layout_variety() -> None:
    icons = ["Eye", "Brain", "Egg", "Flame", "Sparkles"] + ["Sparkles"] * 10
    scenes = [
        SceneVisual(
            index=index,
            icon=icon,
            layout_mode="split_editorial",
            illustration_props=[{"object_id": "sleep_brain"}],
        )
        for index, icon in enumerate(icons, start=1)
    ]

    with pytest.raises(ValidationError, match="at least 3 distinct layout_mode"):
        VisualDesignPlan(
            topic_objects=[_topic_object()],
            scenes=scenes,
        )


def test_scene_visual_normalizes_canvas_fields() -> None:
    visual = SceneVisual(
        index=1,
        canvas_tone="warm",
        motif="lines",
        presenter_pose="showing_proof",
        card_kind="receipt",
        layout_mode="hero",
        chapter_title="Asal usul",
        highlight_words=["tidur", "tidur", "otak"],
    )

    assert visual.canvas_tone.value == "paper"
    assert visual.motif.value == "grid"
    assert visual.presenter_pose.value == "pointing"
    assert visual.card_kind.value == "receipt_stamp"
    assert visual.layout_mode.value == "hero_illustration"
    assert visual.highlight_words == ["tidur", "otak"]


def test_topic_object_normalizes_id_and_vector_layers() -> None:
    from xentra.schemas import ContextPropKind, TopicObject

    obj = TopicObject.model_validate(
        {
            "id": "Komodo Dragon!",
            "label": "Komodo",
            "prop_kind": "custom",
            "layers": [
                {
                    "kind": "polygon",
                    "points": "40,160 200,160 120,60",
                    "cx": 999,
                    "stroke_width": 99,
                    "fill": "brown",
                }
            ],
        }
    )

    assert obj.id == "komodo_dragon"
    assert obj.prop_kind is ContextPropKind.CUSTOM
    layer = obj.layers[0]
    assert layer.kind == "polygon"
    assert layer.cx == 280.0
    assert layer.stroke_width == 12.0
    assert layer.fill == "#7A5236"


def test_dummy_bundle_is_valid(dummy_bundle: ProductionBundle) -> None:
    assert 15 <= len(dummy_bundle.scenes) <= 18
    assert 3300 <= dummy_bundle.meta.total_duration_in_frames <= 3600
    assert 230 <= dummy_bundle.meta.word_count <= 265
    assert dummy_bundle.scenes[0].scene_template == SceneTemplate.HOOK_KINETIC
    assert dummy_bundle.scenes[-1].scene_template == SceneTemplate.DISCUSSION_CTA
    assert len({scene.scene_template for scene in dummy_bundle.scenes}) == 7
    assert all(scene.words for scene in dummy_bundle.scenes)


def test_word_count_ignores_punctuation() -> None:
    assert word_count("Tidur, otak, dan ingatan!") == 4
    assert word_count("k-a-t-a") == 1


def test_script_rejects_greeting_opening() -> None:
    with pytest.raises(ValidationError, match="hook"):
        _script_with(
            "Halo semuanya, hari ini kita akan membahas tidur dan otak manusia "
            "dengan cara yang sederhana dan menyenangkan untuk semua orang.",
            "Tidur yang cukup membantu otak menyimpan ingatan setiap hari dan "
            "menjaga suasana hati tetap stabil. Menurutmu, jam berapa waktu "
            "tidur terbaik?",
        )


def test_script_requires_question_in_final_scene() -> None:
    with pytest.raises(ValidationError, match="question"):
        _script_with(
            "Tidur yang cukup membantu otak menyimpan ingatan dan menjaga "
            "suasana hati tetap lebih stabil setiap hari dengan baik sekali pagi.",
            "Tidur yang cukup membantu otak menyimpan ingatan dan menjaga "
            "suasana hati tetap lebih stabil setiap hari dengan baik sekali pagi.",
        )


def test_factcheck_rejects_approved_with_unsupported_claim() -> None:
    with pytest.raises(ValidationError, match="blocking claims"):
        FactCheckReport(
            approved=True,
            items=[
                FactCheckItem(
                    claim="Tidur delapan jam menyembuhkan semua penyakit.",
                    verdict="unsupported",
                )
            ],
        )


def test_factcheck_corrected_claim_blocks_approval() -> None:
    report = FactCheckReport(
        approved=False,
        items=[
            FactCheckItem(
                claim="Komodo betina selalu bertelur sendiri.",
                verdict="corrected",
                note="Hanya terjadi pada kondisi tertentu, bukan selalu.",
            )
        ],
    )

    assert len(report.blocking_items) == 1
    assert report.only_needs_context is False
    assert report.only_nuance_issues is True


def test_factcheck_blocking_items_exclude_verified_claims() -> None:
    report = FactCheckReport(
        approved=False,
        items=[
            FactCheckItem(claim="Klaim yang sudah benar.", verdict="verified"),
            FactCheckItem(
                claim="Klaim yang perlu konteks.",
                verdict="needs_context",
                note="Tambahkan kondisi khusus.",
            ),
        ],
        risk_flags=["Flag advisory saja."],
    )

    assert len(report.blocking_items) == 1
    assert report.blocking_items[0].claim == "Klaim yang perlu konteks."
    assert report.only_needs_context is True


def test_factcheck_unsupported_is_not_only_needs_context() -> None:
    report = FactCheckReport(
        approved=False,
        items=[
            FactCheckItem(claim="Klaim tanpa dasar.", verdict="unsupported"),
        ],
    )

    assert len(report.blocking_items) == 1
    assert report.only_needs_context is False
    assert report.only_nuance_issues is False


def _storyboard_scene(index: int, template: SceneTemplate) -> dict:
    scene: dict = {
        "index": index,
        "scene_template": template.value,
        "headline": f"Headline {index}",
        "subheadline": f"Subheadline {index}",
        "visual_intent": f"Visual intent untuk scene {index} yang cukup panjang.",
        "estimated_seconds": 7.0,
    }
    if template == SceneTemplate.DATA_COUNTER:
        scene.update(
            stat_value="73",
            stat_label="Angka penting",
            stat_bars=[{"label": "Angka penting", "value": 73.0}],
        )
    elif template == SceneTemplate.SPLIT_COMPARE:
        scene.update(
            compare_left_title="Sisi kiri",
            compare_left_points=["Poin kiri satu", "Poin kiri dua"],
            compare_right_title="Sisi kanan",
            compare_right_points=["Poin kanan satu", "Poin kanan dua"],
        )
    elif template == SceneTemplate.PROCESS_FLOW:
        scene["process_steps"] = [
            {"title": "Langkah satu"},
            {"title": "Langkah dua"},
        ]
    elif template == SceneTemplate.CALLOUT_QUOTE:
        scene["quote_text"] = "Kutipan penting."
    elif template == SceneTemplate.DISCUSSION_CTA:
        scene["cta_question"] = "Apa pendapatmu?"
    return scene


@pytest.mark.parametrize("scene_count", range(15, 19))
def test_storyboard_template_budget_is_legal(scene_count: int) -> None:
    budget = storyboard_template_budget(scene_count)

    assert set(budget) == set(SceneTemplate)
    assert sum(budget.values()) == scene_count
    assert budget[SceneTemplate.HOOK_KINETIC] == 1
    assert budget[SceneTemplate.DISCUSSION_CTA] == 1
    assert max(budget.values()) <= STORYBOARD_TEMPLATE_CAP


def test_storyboard_rebalances_overused_template() -> None:
    sequence = [
        SceneTemplate.HOOK_KINETIC,
        SceneTemplate.HERO_SPOTLIGHT,
        SceneTemplate.DATA_COUNTER,
        SceneTemplate.SPLIT_COMPARE,
        SceneTemplate.PROCESS_FLOW,
        SceneTemplate.CALLOUT_QUOTE,
        SceneTemplate.HERO_SPOTLIGHT,
        SceneTemplate.HERO_SPOTLIGHT,
        SceneTemplate.HERO_SPOTLIGHT,
        SceneTemplate.HERO_SPOTLIGHT,
        SceneTemplate.DATA_COUNTER,
        SceneTemplate.SPLIT_COMPARE,
        SceneTemplate.PROCESS_FLOW,
        SceneTemplate.CALLOUT_QUOTE,
        SceneTemplate.DATA_COUNTER,
        SceneTemplate.SPLIT_COMPARE,
        SceneTemplate.DISCUSSION_CTA,
    ]
    scenes = [
        _storyboard_scene(index, template)
        for index, template in enumerate(sequence, start=1)
    ]

    storyboard = Storyboard(scenes=scenes)
    counts = Counter(scene.scene_template for scene in storyboard.scenes)

    assert counts[SceneTemplate.HERO_SPOTLIGHT] == STORYBOARD_TEMPLATE_CAP
    assert counts[SceneTemplate.CALLOUT_QUOTE] == 3
    assert storyboard.scenes[9].scene_template == SceneTemplate.CALLOUT_QUOTE
    assert storyboard.scenes[9].quote_text == "Headline 10"
    assert max(counts.values()) <= STORYBOARD_TEMPLATE_CAP


def test_storyboard_keeps_legal_template_distribution() -> None:
    sequence = [
        SceneTemplate.HOOK_KINETIC,
        SceneTemplate.HERO_SPOTLIGHT,
        SceneTemplate.DATA_COUNTER,
        SceneTemplate.SPLIT_COMPARE,
        SceneTemplate.PROCESS_FLOW,
        SceneTemplate.CALLOUT_QUOTE,
        SceneTemplate.HERO_SPOTLIGHT,
        SceneTemplate.DATA_COUNTER,
        SceneTemplate.SPLIT_COMPARE,
        SceneTemplate.PROCESS_FLOW,
        SceneTemplate.CALLOUT_QUOTE,
        SceneTemplate.HERO_SPOTLIGHT,
        SceneTemplate.DATA_COUNTER,
        SceneTemplate.SPLIT_COMPARE,
        SceneTemplate.HERO_SPOTLIGHT,
        SceneTemplate.PROCESS_FLOW,
        SceneTemplate.DISCUSSION_CTA,
    ]
    scenes = [
        _storyboard_scene(index, template)
        for index, template in enumerate(sequence, start=1)
    ]

    storyboard = Storyboard(scenes=scenes)

    assert [scene.scene_template for scene in storyboard.scenes] == sequence


def test_storyboard_overuse_error_reports_counts() -> None:
    sequence = [
        SceneTemplate.HOOK_KINETIC,
        SceneTemplate.HERO_SPOTLIGHT,
        SceneTemplate.HERO_SPOTLIGHT,
        SceneTemplate.HERO_SPOTLIGHT,
        SceneTemplate.HERO_SPOTLIGHT,
        SceneTemplate.CALLOUT_QUOTE,
        SceneTemplate.CALLOUT_QUOTE,
        SceneTemplate.CALLOUT_QUOTE,
        SceneTemplate.CALLOUT_QUOTE,
        SceneTemplate.DATA_COUNTER,
        SceneTemplate.DATA_COUNTER,
        SceneTemplate.DATA_COUNTER,
        SceneTemplate.DATA_COUNTER,
        SceneTemplate.DATA_COUNTER,
        SceneTemplate.SPLIT_COMPARE,
        SceneTemplate.PROCESS_FLOW,
        SceneTemplate.DISCUSSION_CTA,
    ]
    scenes = [
        _storyboard_scene(index, template)
        for index, template in enumerate(sequence, start=1)
    ]

    with pytest.raises(ValidationError, match="data_counter=5"):
        Storyboard(scenes=scenes)


def test_scene_visual_clamps_grid_bounds_and_maps_neuron_icon() -> None:
    visual = SceneVisual(
        index=5,
        icon="Neuron",
        grid_total=2,
        grid_columns=2,
        grid_filled=99,
        speech_bubble="x" * 80,
    )

    assert visual.icon is IconName.BRAIN
    assert visual.grid_total == 4
    assert visual.grid_columns == 3
    assert visual.grid_filled == 4
    assert len(visual.speech_bubble) <= 42


def test_scene_visual_supports_social_mindmap_timeline() -> None:
    from xentra.schemas import InfographicCardKind

    social = SceneVisual(
        index=1,
        card_kind="social",
        social_handle="@cek_info",
        social_tag="VIRAL",
        social_body="Klaim viral di media sosial tentang otak.",
        stamp_text="BELUM TERBUKTI",
    )
    mindmap = SceneVisual(
        index=2,
        card_kind="mindmap",
        mind_map_center="Koneksi Otak",
        mind_map_branches=[
            {"label": "Kiri", "detail": "Bahasa", "icon": "Neuron", "tone": "neutral"},
            {"label": "Kanan", "detail": "Spasial", "icon": "Sparkles", "tone": "positive"},
        ],
    )
    timeline = SceneVisual(
        index=3,
        card_kind="timeline",
        timeline_events=[
            {"time_label": "Fase 1", "title": "Rangsangan awal", "detail": "Sinyal masuk"},
            {"time_label": "Fase 2", "title": "Respons otak", "detail": "Keputusan cepat"},
        ],
    )

    assert social.card_kind is InfographicCardKind.SOCIAL_POST
    assert mindmap.card_kind is InfographicCardKind.MIND_MAP
    assert mindmap.mind_map_branches[0].icon is IconName.BRAIN
    assert timeline.card_kind is InfographicCardKind.TIMELINE_FLOW


def test_storyboard_rescales_slightly_off_duration() -> None:
    sequence = [
        SceneTemplate.HOOK_KINETIC,
        SceneTemplate.HERO_SPOTLIGHT,
        SceneTemplate.DATA_COUNTER,
        SceneTemplate.SPLIT_COMPARE,
        SceneTemplate.PROCESS_FLOW,
        SceneTemplate.CALLOUT_QUOTE,
        SceneTemplate.HERO_SPOTLIGHT,
        SceneTemplate.DATA_COUNTER,
        SceneTemplate.SPLIT_COMPARE,
        SceneTemplate.PROCESS_FLOW,
        SceneTemplate.CALLOUT_QUOTE,
        SceneTemplate.HERO_SPOTLIGHT,
        SceneTemplate.DATA_COUNTER,
        SceneTemplate.SPLIT_COMPARE,
        SceneTemplate.PROCESS_FLOW,
        SceneTemplate.DISCUSSION_CTA,
    ]
    long_scenes = []
    for index, template in enumerate(sequence, start=1):
        item = _storyboard_scene(index, template)
        item["estimated_seconds"] = 8.0  # sum = 128.0s (> 125s)
        long_scenes.append(item)

    sb = Storyboard(scenes=long_scenes)
    total = sum(s.estimated_seconds for s in sb.scenes)
    assert 105.0 <= total <= 125.0


def test_scene_visual_coerces_action_scene_aliases() -> None:
    from xentra.schemas import ActionSceneKind

    visual = SceneVisual(index=1, action_scene="salaman")
    greet = SceneVisual(index=2, action_scene="menyapa")
    unknown = SceneVisual(index=3, action_scene="tidak_ada")

    assert visual.action_scene is ActionSceneKind.HANDSHAKE
    assert greet.action_scene is ActionSceneKind.GREETING_WAVE
    assert unknown.action_scene is ActionSceneKind.NONE


def test_storyboard_scene_clips_overlong_quote_stamp_and_maps_nature_icons() -> None:
    from xentra.schemas import StoryboardScene

    scene = _storyboard_scene(11, SceneTemplate.CALLOUT_QUOTE)
    scene["quote_stamp"] = "Ahli Ekologi, Prof. Wibowo Terpanjang"
    scene["visual_intent"] = "x" * 500
    validated = StoryboardScene.model_validate(scene)
    assert len(validated.quote_stamp) <= 24
    assert len(validated.visual_intent) <= 400

    visual = SceneVisual(index=1, icon="Nose")
    seedling = SceneVisual(index=2, icon="Seedling")
    splash = SceneVisual(index=3, icon="Splash")
    assert visual.icon is IconName.WIND
    assert seedling.icon is IconName.SPROUT
    assert splash.icon is IconName.DROPLETS


def test_storyboard_allows_narrative_data_counter_without_fake_stats() -> None:
    from xentra.schemas import StoryboardScene

    narrative_counter = StoryboardScene(
        index=2,
        scene_template=SceneTemplate.DATA_COUNTER,
        headline="Bau tanah muncul saat tetes hujan jatuh",
        visual_intent="Orang menghirup udara sejuk di halaman rumah saat hujan.",
        estimated_seconds=7.0,
    )
    assert narrative_counter.stat_value == ""
    assert narrative_counter.stat_bars == []
