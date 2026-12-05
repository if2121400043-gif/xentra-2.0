from __future__ import annotations

from collections import Counter

import pytest
from pydantic import ValidationError

from xentra.schemas import (
    STORYBOARD_TEMPLATE_CAP,
    FactCheckItem,
    FactCheckReport,
    CartoonCharacterProfile,
    CartoonSceneVisual,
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
        "primitives": [
            {
                "shape": "sphere",
                "position": [0, 1.0, 0],
                "scale": [1.6, 1.2, 1.4],
                "color": "pink",
            },
            {
                "shape": "torus",
                "position": [0, 1.9, 0],
                "scale": [0.8, 0.4, 0.8],
                "rotation": [90, 0, 0],
                "color": "#F5B942",
            },
        ],
    }


def _visual_scene(
    index: int,
    icon: str,
    object_id: str = "sleep_brain",
) -> SceneVisual:
    return SceneVisual(
        index=index,
        icon=icon,
        diorama_props=[
            {
                "kind": "custom",
                "object_id": object_id,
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
    assert plan.scenes[0].diorama_props[0].kind.value == "custom"


def test_visual_plan_auto_injects_topic_object_in_every_scene() -> None:
    icons = ["Eye", "Brain", "Egg", "Flame", "Sparkles"] + ["Sparkles"] * 10
    scenes = [
        _visual_scene(index, icon)
        for index, icon in enumerate(icons, start=1)
    ]
    scenes[4].diorama_props = []

    plan = VisualDesignPlan(
        topic_objects=[_topic_object()],
        scenes=scenes,
    )

    assert plan.scenes[4].diorama_props[0].kind.value == "custom"
    assert plan.scenes[4].diorama_props[0].object_id == "sleep_brain"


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
        scene.diorama_props[0].object_id == "sleep_brain"
        for scene in plan.scenes
    )


def test_topic_object_normalizes_id_and_primitive_values() -> None:
    from xentra.schemas import PrimitiveKind, TopicObject

    obj = TopicObject.model_validate(
        {
            "id": "Komodo Dragon!",
            "label": "Komodo",
            "primitives": [
                {
                    "shape": "pyramid",
                    "position": {"x": 99, "y": -4},
                    "scale": [0, 99, 1],
                    "rotation": [0, 0, 0],
                    "color": "brown",
                }
            ],
        }
    )

    assert obj.id == "komodo_dragon"
    primitive = obj.primitives[0]
    assert primitive.shape is PrimitiveKind.CONE
    assert primitive.position == (4.0, 0.0, 0.0)
    assert primitive.scale == (0.05, 6.0, 1.0)
    assert primitive.color == "#7A5236"


def test_dummy_bundle_is_valid(dummy_bundle: ProductionBundle) -> None:
    assert 15 <= len(dummy_bundle.scenes) <= 18
    assert 6600 <= dummy_bundle.meta.total_duration_in_frames <= 7200
    assert 280 <= dummy_bundle.meta.word_count <= 310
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


def test_cartoon_profile_is_video_level_and_uses_allowlisted_archetype() -> None:
    profile = CartoonCharacterProfile(
        archetype="researcher",
        consistency_key="science-guide",
        accessory="glasses",
    )

    assert profile.archetype.value == "researcher"
    assert profile.consistency_key == "science-guide"
    assert profile.accessory == "glasses"


def test_cartoon_scene_visual_accepts_only_allowlisted_pose_and_motion() -> None:
    visual = CartoonSceneVisual(
        index=1,
        pose="pointing_right",
        expression="curious",
        environment="laboratory",
        motion_preset="point",
        context_anchor="peneliti mengamati sampel",
    )

    assert visual.pose == "pointing_right"
    assert visual.motion_preset == "point"


def test_cartoon_scene_visual_rejects_unknown_pose() -> None:
    with pytest.raises(ValidationError):
        CartoonSceneVisual(pose="invented_pose")


def test_production_bundle_keeps_legacy_renderer_as_default(
    dummy_bundle: ProductionBundle,
) -> None:
    assert dummy_bundle.visual_mode == "legacy_diorama"
    assert dummy_bundle.cartoon_character is None
    assert dummy_bundle.cartoon_style.style_id == "premium_vector_explainer_v1"


def test_cartoon_bundle_requires_profile_and_scene_visuals(
    dummy_bundle: ProductionBundle,
) -> None:
    payload = dummy_bundle.model_dump(mode="json")
    payload["visual_mode"] = "cartoon_2d"
    payload["cartoon_character"] = CartoonCharacterProfile().model_dump(mode="json")
    with pytest.raises(ValidationError, match="cartoon_visual for every scene"):
        ProductionBundle.model_validate(payload)

    for index, scene in enumerate(payload["scenes"], start=1):
        scene["cartoon_visual"] = CartoonSceneVisual(index=index).model_dump(mode="json")
    validated = ProductionBundle.model_validate(payload)
    assert validated.visual_mode == "cartoon_2d"
    assert validated.scenes[0].cartoon_visual is not None



def test_visual_plan_accepts_video_level_cartoon_profile_and_scene_visuals() -> None:
    from xentra.schemas import CartoonCharacterProfile

    plan = VisualDesignPlan(
        topic_objects=[_topic_object()],
        scenes=[_visual_scene(index, "Brain") for index in range(1, 16)],
        character_profile=CartoonCharacterProfile(
            archetype="researcher",
            consistency_key="sleep-research-guide",
            accessory="glasses",
        ),
        cartoon_scenes=[
            CartoonSceneVisual(
                index=index,
                pose="thinking" if index % 2 else "pointing_right",
                expression="curious",
                environment="laboratory",
                motion_preset="idle",
                context_anchor="otak menyimpan ingatan",
            )
            for index in range(1, 16)
        ],
    )

    assert plan.character_profile is not None
    assert plan.character_profile.archetype.value == "researcher"
    assert len(plan.cartoon_scenes) == 15
    assert plan.cartoon_scenes[1].pose == "pointing_right"


def test_cartoon_visual_scene_indices_are_required() -> None:
    with pytest.raises(ValidationError):
        CartoonSceneVisual.model_validate({"pose": "thinking"})
