from __future__ import annotations

from xentra.schemas import (
    SceneVisual,
    ScriptDraft,
    ScriptScene,
    VisualDesignPlan,
)
from xentra.visual_align import (
    repair_context_anchors,
    repair_visual_grounding,
    visual_context_issues,
    visual_scene_repair_targets,
)


def _topic_object() -> dict:
    return {
        "id": "komodo",
        "label": "Komodo",
        "description": "Kadal raksasa dengan sisik cokelat dan ekor panjang.",
        "prop_kind": "custom",
        "layers": [
            {
                "kind": "ellipse",
                "cx": 120,
                "cy": 130,
                "rx": 65,
                "ry": 32,
                "fill": "#6B5A45",
            },
            {
                "kind": "rect",
                "x": 165,
                "y": 100,
                "width": 40,
                "height": 34,
                "fill": "#7A664D",
            },
        ],
    }


def _script() -> ScriptDraft:
    scenes = [
        ScriptScene(
            index=index,
            narration=(
                f"Komodo {index} berjalan di savana dan memeriksa batu {index}."
            ),
        )
        for index in range(1, 15)
    ]
    scenes.append(
        ScriptScene(
            index=15,
            narration=(
                "Komodo 15 berjalan di savana dan memeriksa batu 15, lalu "
                "berhenti di bawah matahari. Mengapa?"
            ),
        )
    )
    return ScriptDraft(
        title="Komodo dan Savana",
        hook="Komodo bukan sekadar kadal besar.",
        scenes=scenes,
        closing_question="Apa yang paling mengejutkan dari komodo?",
    )


_LAYOUTS = [
    "hero_stage",
    "split_editorial",
    "infographic_focus",
    "presenter_spotlight",
    "story_panel",
    "quiz_stage",
]


def _visual_plan() -> VisualDesignPlan:
    icons = ["Eye", "Brain", "Egg", "Flame", "Sparkles"] + ["Sparkles"] * 10
    scenes = [
        SceneVisual(
            index=index,
            icon=icon,
            layout_mode=_LAYOUTS[index % len(_LAYOUTS)],
            context_anchor=(
                f"berjalan di savana dan memeriksa batu {index}"
            ),
            literal_visual=(
                f"Komodo berjalan di savana, mendekati batu {index} yang "
                "ditumbuhi rumput kering."
            ),
            illustration_props=[
                {
                    "object_id": "komodo",
                    "mood": "normal",
                    "emphasis": True,
                }
            ],
        )
        for index, icon in enumerate(icons, start=1)
    ]
    return VisualDesignPlan(
        topic_objects=[_topic_object()],
        scenes=scenes,
    )


def test_visual_context_accepts_anchored_scenes() -> None:
    assert visual_context_issues(_visual_plan(), _script()) == []


def test_visual_context_rejects_missing_visual_scene() -> None:
    plan = _visual_plan()
    plan = plan.model_copy(update={"scenes": plan.scenes[:-1]})

    issues = visual_context_issues(plan, _script())

    assert any("missing a scene" in issue for issue in issues)


def test_visual_context_rejects_paraphrased_anchor() -> None:
    plan = _visual_plan()
    plan.scenes[0] = plan.scenes[0].model_copy(
        update={"context_anchor": "komodo berjalan santai di savana"}
    )

    issues = visual_context_issues(plan, _script())

    assert any("not a verbatim" in issue for issue in issues)


def test_visual_context_rejects_generic_literal_visual() -> None:
    plan = _visual_plan()
    plan.scenes[0] = plan.scenes[0].model_copy(
        update={
            "literal_visual": (
                "Ilustrasi vektor topik yang indah dengan warna lembut dan "
                "gerakan pelan."
            )
        }
    )

    issues = visual_context_issues(plan, _script())

    assert any("does not reuse" in issue for issue in issues)


def test_visual_context_rejects_literal_that_only_matches_topic_name() -> None:
    plan = _visual_plan()
    plan.scenes[0] = plan.scenes[0].model_copy(
        update={
            "literal_visual": (
                "Komodo santai di padang rumput yang luas."
            )
        }
    )

    issues = visual_context_issues(plan, _script())

    assert any("concrete action or place" in issue for issue in issues)


def test_visual_context_rejects_anchor_longer_than_sixteen_words() -> None:
    script = _script()
    long_narration = (
        "Komodo satu berjalan di savana dan memeriksa batu satu lalu "
        "berhenti di bawah matahari pagi yang sangat terang."
    )
    script.scenes[0] = script.scenes[0].model_copy(
        update={"narration": long_narration}
    )
    plan = _visual_plan()
    plan.scenes[0] = plan.scenes[0].model_copy(
        update={
            "context_anchor": long_narration.rstrip("."),
            "literal_visual": (
                "Komodo berjalan di savana dan memeriksa batu satu di "
                "bawah matahari."
            ),
        }
    )

    issues = visual_context_issues(plan, script)

    assert any("at most 16 words" in issue for issue in issues)


def test_repair_targets_name_the_missing_anchor_words() -> None:
    plan = _visual_plan()
    plan.scenes[0] = plan.scenes[0].model_copy(
        update={"literal_visual": "Komodo santai di padang rumput yang luas."}
    )
    issues = visual_context_issues(plan, _script())

    targets = visual_scene_repair_targets(plan, _script(), issues)

    target = next(item for item in targets if item["index"] == 1)
    assert target["required_words"]
    assert set(target["required_words"]) & {"berjalan", "savana", "memeriksa", "batu"}


def test_visual_context_rejects_missing_anchor_and_literal() -> None:
    plan = _visual_plan()
    plan.scenes[0] = plan.scenes[0].model_copy(
        update={"context_anchor": "", "literal_visual": ""}
    )

    issues = visual_context_issues(plan, _script())

    assert any("at least 3 words" in issue for issue in issues)
    assert any("at least 5 words" in issue for issue in issues)


def test_visual_context_rejects_duplicate_literal_visuals() -> None:
    plan = _visual_plan()
    plan.scenes[1] = plan.scenes[1].model_copy(
        update={
            "literal_visual": plan.scenes[0].literal_visual,
            "context_anchor": plan.scenes[0].context_anchor,
        }
    )

    issues = visual_context_issues(plan, _script())

    assert any("context_anchor duplicates" in issue for issue in issues)
    assert any("literal_visual duplicates" in issue for issue in issues)


def test_repair_context_anchors_replaces_paraphrase() -> None:
    plan = _visual_plan()
    plan.scenes[0] = plan.scenes[0].model_copy(
        update={"context_anchor": "komodo berjalan santai di savana"}
    )

    repaired = repair_context_anchors(plan, _script())

    anchor = repaired.scenes[0].context_anchor
    assert anchor != "komodo berjalan santai di savana"
    assert anchor in _script().scenes[0].narration
    assert visual_context_issues(repaired, _script()) == []


def test_repair_context_anchors_fills_missing_and_duplicate_anchors() -> None:
    plan = _visual_plan()
    plan.scenes[0] = plan.scenes[0].model_copy(update={"context_anchor": ""})
    plan.scenes[1] = plan.scenes[1].model_copy(
        update={"context_anchor": plan.scenes[2].context_anchor}
    )

    repaired = repair_context_anchors(plan, _script())

    anchors = [scene.context_anchor for scene in repaired.scenes]
    assert anchors[0] in _script().scenes[0].narration
    assert len(set(anchors)) == len(anchors)
    assert visual_context_issues(repaired, _script()) == []


def test_repair_visual_grounding_resolves_omitted_prop_and_focus_word() -> None:
    plan = _visual_plan()
    plan.scenes[0] = plan.scenes[0].model_copy(
        update={
            "literal_visual": (
                "Ilustrasi hewan berjalan santai di padang rumput yang luas."
            )
        }
    )
    assert visual_context_issues(plan, _script()) != []

    grounded = repair_visual_grounding(plan, _script())

    assert visual_context_issues(grounded, _script()) == []
