# Xentra 2D Cartoon Engine — Technical Implementation Plan

**Branch:** `feat/2d-cartoon-engine`  
**Status:** Architecture proposal / first migration slice  
**Visual direction:** Adaptive character + premium 2D vector explainer  
**Non-goal:** Replacing the Python production pipeline, AI role order, fact-checking, TTS, timing, or social metadata flow.

## 1. Current-state findings

The current production contract is a strict `ProductionBundle` mirrored between Pydantic and TypeScript. The Python pipeline creates that bundle and Remotion renders it. The seven scene templates are `hook_kinetic`, `hero_spotlight`, `data_counter`, `split_compare`, `process_flow`, `callout_quote`, and `discussion_cta`.

The current visual system is explicitly 3D-oriented:
- `employees/06_nadia_visual.md` asks Nadia for low-poly topic objects and diorama configuration, and prohibits cartoon characters.
- `remotion_project/src/components/diorama/DioramaStage.tsx` owns the Three.js canvas.
- `DioramaWorld.tsx`, `DioramaEnvironment.tsx`, and `DioramaProps.tsx` render the world behind DOM scene templates.
- `Video.tsx` composes the diorama, scene templates, karaoke subtitles, audio mixer, and progress header.

The seven scene templates and the AI-to-JSON-to-Remotion boundary are valuable and should be retained. The migration should replace the visual model and renderer in controlled steps, not rewrite the whole factory.

## 2. Target experience

Produce a premium 2D cartoon explainer:
- Clean vector shapes, expressive faces, controlled outlines, soft layered shading, subtle texture, and polished motion.
- A topic-adaptive lead character: appearance and professional role may change with the topic, but one character identity remains visually consistent throughout a single video.
- Character poses, facial expressions, gestures, props, and backgrounds must directly reflect each scene's narration.
- Supporting illustrations and infographic cards share the same art direction.
- Preserve vertical 1080x1920, 60 FPS, 110–120 second duration, Indonesian narration, and word-synchronised karaoke subtitles.

### Adaptive character policy

"Adaptive" means choose one character profile per video, not a different protagonist per scene. Nadia selects a semantic archetype from a curated library (for example: educator, researcher, clinician, field_explorer, engineer, analyst, artisan) based on the subject and narrative. The renderer applies a topic-specific palette, outfit variant, accessories, hair/face options, and role props. The chosen profile is frozen in the video-level visual bible and reused across all scenes. Avoid stereotypes and do not imply real credentials; a clinician/researcher archetype is an illustrative narrator, not a claim about a real person.

## 3. Target architecture

```
Existing Python orchestration (unchanged)
  Zulfi → Rina → Bima → Sinta → Ayu/TTS → Dimas → Nadia → Raka → Kevin → Fajar
                                      │
                                      ▼
                           VisualDesignPlan (extended)
                                      │
                         normalizer / bundle_builder
                                      │
                                      ▼
                           ProductionBundle vNext
                                      │
                                      ▼
                         Remotion XentraVideo
                   ┌──────────────────┴──────────────────┐
                   │                                     │
          CartoonStage (2D SVG)                 SceneRenderer (7 templates)
                   │                                     │
          CharacterRig + Props                  Infographic / text blocks
                   └──────────────────┬──────────────────┘
                                      ▼
                         KaraokeSubtitle + AudioMixer
                                      ▼
                              final_video.mp4
```

The 3D diorama becomes a legacy/optional renderer during migration. It must not be deleted until the 2D renderer passes parity and regression tests.

## 4. Contract design

Introduce a versioned 2D visual contract rather than overloading 3D fields.

### Video-level `cartoon_style`

- `style_id`: fixed identifier such as `premium_vector_explainer_v1`.
- `art_direction`: outline weight, corner language, shading mode, texture intensity, and depth treatment.
- `palette`: existing theme palette remains authoritative.
- `character_profile`: archetype, silhouette, face traits, hair, outfit, role accessories, and accent colors.
- `character_consistency_key`: deterministic identifier derived from the profile; same across all scenes in a render.

### Scene-level `cartoon_scene`

- `setting_id` and `background_layers`: curated 2D environments and foreground/midground/background elements.
- `character_pose`: allowlisted pose such as `explaining`, `pointing_left`, `pointing_right`, `thinking`, `surprised`, `walking`, `holding_prop`, `listening`, `celebrating`.
- `expression`: allowlisted face state such as `neutral`, `curious`, `happy`, `concerned`, `surprised`, `focused`.
- `character_action`: semantic action with a small allowlisted parameter set; no executable code or arbitrary SVG/JSX from the model.
- `props`: typed illustration IDs with position, scale, rotation, entrance/exit cue, and optional emphasis.
- `composition`: safe zones for title, character, infographic, and subtitles.
- `motion`: named presets and bounded values (duration, delay, amplitude); no arbitrary keyframe code.
- `context_anchor` and `literal_visual`: retained as narrative-to-visual grounding checks.

### Contract compatibility

1. Keep existing `ProductionBundle` fields valid during migration.
2. Add optional `cartoon_style` and `cartoon_scene` fields with deterministic normalizer defaults.
3. Mirror every field and enum exactly in Python and TypeScript (snake_case).
4. Bump `SCHEMA_VERSION` only when the new contract is introduced; preserve a legacy renderer mode for old bundles.
5. Reject unknown archetypes, poses, expressions, prop IDs, and motion presets. Never accept generated code, URLs, or arbitrary SVG markup from AI output.
6. Use a bundle-level `visual_mode` enum (`legacy_diorama`, `cartoon_2d`) during rollout; make `cartoon_2d` the default only after E2E acceptance.

## 5. Remotion component design

Suggested module layout:

```
remotion_project/src/cartoon/
  CartoonStage.tsx
  CharacterRig.tsx
  CharacterParts.tsx
  characterCatalog.ts
  environments/
    EnvironmentRenderer.tsx
    environmentCatalog.ts
  props/
    IllustrationRenderer.tsx
    illustrationCatalog.ts
  motion/
    presets.ts
    useSceneMotion.ts
  layout/
    composition.ts
    safeAreas.ts
```

- **CharacterRig:** deterministic SVG rig assembled from approved vector parts; pose and expression are data-driven.
- **CharacterParts:** reusable head, eyes, brows, mouth, torso, arms, hands, and legs with named attachment points. A small rig with a curated pose set is preferable to generating new art per frame.
- **CharacterCatalog:** curated archetypes and variant tokens. The model chooses IDs and style tokens; it does not draw arbitrary SVG code.
- **EnvironmentRenderer:** layered 2D vector backgrounds with parallax depth (no WebGL dependency).
- **IllustrationRenderer:** approved topic props and infographic illustrations with a consistent stroke/shadow system.
- **Motion presets:** spring/pop, slide, float, blink, head-turn, hand-gesture, reveal, count-up, draw-on, and subtle parallax. All timing derives from Remotion frame values.
- **Scene templates:** preserve all seven templates, but replace 3D-specific assumptions with 2D composition primitives. Templates remain responsible for information hierarchy; CartoonStage supplies character and environment.

Prefer SVG and CSS transforms rendered by Remotion. Avoid a runtime image-generation dependency. If bespoke artwork is needed later, generate assets offline, review them, and add them to a versioned asset catalog.

## 6. AI employee changes

### Dimas — Director
Dimas continues selecting the seven existing templates and scene order. Extend storyboard intent with the desired character action, emotional beat, and interaction with the information/prop. Do not ask Dimas to author coordinates, SVG, CSS, or code.

### Nadia — Visual Designer
Replace diorama-only planning with a `CartoonVisualPlan`. Nadia chooses:
- One video-level adaptive character profile.
- A consistent art-direction and palette.
- One 2D setting and composition per scene.
- Character pose/expression/action for every scene.
- Topic-relevant props and infographic motifs.
- Bounded motion presets and explicit safe zones.
- Context anchors copied from each scene's narration.

Nadia must not invent factual visual claims; research/script remain the source of truth. No arbitrary asset paths, raw SVG, JSX, CSS, or code.

### Other roles
Keep Rina, Bima, Sinta, Ayu, Raka, Kevin, and Fajar responsibilities unchanged. Fajar gains visual QA checks for profile consistency, scene/narration relevance, subtitle-safe areas, and missing asset IDs.

## 7. Migration plan

### Phase 0 — Contract and design freeze
- Approve archetype catalog, pose/expression vocabulary, style tokens, scene safe areas, and asset naming.
- Add this plan and update Nadia's SOP (this branch's initial migration slice).

### Phase 1 — 2D renderer foundation
- Add Pydantic and TypeScript contracts with defaults.
- Add normalizer and bundle-builder support.
- Implement CartoonStage, CharacterRig, catalog, and deterministic motion presets.
- Add unit tests for enums, defaults, clamping, and profile consistency.
- Render a deterministic fixture without Azure.

### Phase 2 — Template conversion
- Convert the seven existing templates to 2D compositions.
- Implement topic illustration catalog and layered environments.
- Keep subtitle, audio, progress, and timing components intact.
- Maintain a feature flag for legacy diorama rendering.

### Phase 3 — AI integration
- Update Nadia prompt/schema and Dimas storyboard schema.
- Add repair guidance for invalid IDs and missing visual fields.
- Ensure the model only selects from allowlists; no generated source code.

### Phase 4 — Visual QA and acceptance
- Add snapshot/render tests for all seven templates.
- Add a 15–18 scene fixture covering at least three archetypes and multiple environments.
- Verify 1080x1920, 60 FPS, 110–120 seconds, subtitle safe area, no clipped character/props, and consistent character identity.
- Human-review a representative full video for art quality and narration alignment.

### Phase 5 — Default switch
- Set `visual_mode=cartoon_2d` only after all gates pass.
- Keep legacy mode for old bundles and rollback.
- Remove Three.js dependencies and diorama code only in a separate cleanup after a stable release.

## 8. Test strategy

**Python**
- Pydantic contract round-trip and strict production validation.
- Normalizer defaults for missing/invalid cartoon fields.
- Enum rejection and bounded numeric values.
- Character consistency key stable across scenes.
- Old bundle compatibility.

**TypeScript/Remotion**
- Type check for Python/TS contract parity.
- Unit tests for catalog resolution and motion presets.
- Render each template with a deterministic fixture.
- Snapshot frames at start/mid/end of representative scenes.
- E2E render with silent placeholder audio; no Azure required.

**Visual acceptance**
- One protagonist per video; no accidental redesign between scenes.
- Character role is topically relevant without caricature.
- Premium vector style is consistent across character, props, and backgrounds.
- Scene visuals literally represent the narration's subject/action.
- Clear hierarchy: headline, character/illustration, infographic, subtitle.
- No important content inside subtitle/title safe areas.

## 9. Risks and mitigations

| Risk | Mitigation |
|---|---|
| AI returns inconsistent character designs | One video-level profile, allowlisted catalog, deterministic renderer |
| AI invents arbitrary art instructions | Strict enums and bounded parameters; no code or raw SVG |
| Visuals do not match narration | Required context anchors and literal visual descriptions; Fajar QA |
| Contract drift between Python and TS | Mirrored types, parity tests, schema versioning |
| Existing videos break | Optional fields, legacy mode, deterministic defaults |
| Too much asset work before first render | Build a small polished archetype/pose set first, expand by demand |
| Motion makes render slow or jittery | SVG/CSS transforms, frame-deterministic animation, bounded effects |

## 10. Definition of done

The migration is ready for default use when a topic can pass through the existing pipeline and produce a complete 2D cartoon video with one adaptive but consistent protagonist, narration-specific scene illustrations, premium motion, synchronised subtitles/audio, and a passing E2E verification—without changing the pipeline's core orchestration or publishing to `main`.


## Implementation progress

### Phase 1 — renderer foundation (in progress)

The first implementation slice now exists on `feat/2d-cartoon-engine`:
- Python final-contract models for `CartoonCharacterProfile`, `CartoonStyle`, and `CartoonSceneVisual`.
- Additive `ProductionBundle.visual_mode`, `cartoon_character`, and `cartoon_style` fields; each scene has optional `cartoon_visual`.
- Legacy bundles default to `visual_mode=legacy_diorama`. Selecting `cartoon_2d` requires one video-level character profile and a visual plan on every scene.
- TypeScript mirrors and a Remotion runtime guard enforce the same contract.
- `CharacterRig` provides a reusable SVG character with allowlisted expression, pose and accessory variants.
- `CartoonStage` adds layered 2D backgrounds and frame-deterministic entrance/idle motion.
- `Video.tsx` switches between legacy DioramaStage and the optional CartoonStage without changing audio, subtitles, timeline, or the seven scene templates.

This slice deliberately does **not** switch the production default, change the AI role orchestration, or remove Three.js. Nadia's AI prompt and bundle-builder mapping are a subsequent integration step after the renderer contract is proven.


### Integration audit — 6 December 2026

A repository-level audit after the renderer slice identified the remaining production wiring:
- Pipeline still asks Nadia for the legacy VisualDesignPlan; the new cartoon profile and per-scene visual contract are not yet part of that role output.
- bundle_builder.build_bundle still emits only the diorama scene block and does not set visual_mode=cartoon_2d, cartoon_character, or cartoon_visual.
- prompts.GLOBAL_RULES still contains the legacy instruction forbidding cartoon characters. This must be made mode-aware before Nadia can produce the new visual plan.
- The renderer foundation is therefore opt-in by contract only; a normal pipeline run continues to produce legacy diorama output.
- The SVG character rig was refined with distinct pointing, thinking, walking, celebrating, and expression variants. This is source-level work only; visual rendering has not yet been reviewed.

**Verification status:** GitHub does not currently report a workflow run for the latest branch commit. Neither pytest nor Remotion typecheck has been executed in this environment. Do not treat Phase 1 as complete until those checks and a deterministic render pass.

**Next implementation order:** (1) extend Nadia's Pydantic output contract with a video-level profile and per-scene cartoon visuals, (2) add mode-aware visual prompt instructions, (3) map those fields into ProductionBundle in bundle_builder, (4) add unit tests and a silent render fixture, then (5) convert the seven templates to compositions that respect the cartoon stage and text/subtitle safe areas.


### Opt-in Nadia-to-bundle wiring
- `VisualDesignPlan` now carries an optional video-level `character_profile` and per-scene `cartoon_scenes`, while retaining the legacy visual fields for backward compatibility.
- Nadia receives an explicit `cartoon_mode.enabled` instruction from the pipeline.
- `XENTRA_CARTOON_2D=true` opts into the cartoon bundle; the default remains legacy diorama. The bundle builder requires one valid profile and a scene visual for every storyboard scene before enabling the renderer.
- The TypeScript contract now checks that each cartoon visual index matches its parent scene.
- This wiring has not yet been verified by pytest, typecheck, or an actual Remotion render. The flag must remain off for production until those checks pass.
