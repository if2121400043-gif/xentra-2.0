# Xentra Project 2.0

Xentra 2.0 is a cloud-only **Video-as-Code factory**. One topic goes in. A
1080x1920, 60 FPS, 110-120 second educational short comes out.

The Python pipeline runs ten specialist AI roles, validates every hand-off with
Pydantic, synthesizes Indonesian narration with Azure Speech, and writes one
strict JSON contract. The locked Remotion project renders that contract. AI
never writes `.tsx` files during production.

```
topic
  │
  ▼
Zulfi (CIO) → Rina (research) → Bima (script) → Sinta (fact check)
  │
  ▼
Ayu (voice plan) → Azure Speech (per-scene WAV + word boundaries)
  │
  ▼
Dimas (storyboard) → Nadia (visuals) → Raka (sound) → Kevin (social)
  │
  ▼
normalizer → ProductionBundle → Remotion → final_video.mp4 + social_metadata.json
  │
  ▼
Fajar (QA) → GitHub Actions artifact
```

## Non-negotiable rules

- Vertical 1080x1920, 60 FPS, 110-120 seconds, 6600-7200 frames.
- 15-18 scenes, 280-310 words, Bahasa Indonesia.
- No mascot, no cartoon character, no `cio_intro`, no introduction scene.
- Scene 1 is a kinetic hook that speaks at frame 0.
- The final scene contains a discussion question for the comments.
- Every scene uses one of seven locked templates:
  `hook_kinetic`, `hero_spotlight`, `data_counter`, `split_compare`,
  `process_flow`, `callout_quote`, `discussion_cta`.
- The diorama is a background render layer behind those templates, not an
  eighth template. Nadia only writes JSON; no role may write `.tsx`.
- The renderer only reads `remotion_project/src/production_bundle.json`.
- The final bundle is strict: `extra="forbid"` and a validated timeline.
- Word timestamps are scene-relative and aligned to 60 FPS.

## Repository layout

```
employees/                     Ten role SOPs, 01_zulfi_cio.md ... 10_kevin_social.md
src/xentra/
  schemas.py                   AI contracts + final ProductionBundle contract
  prompts.py                   Token-lean payload projections between roles
  llm_client.py                Azure OpenAI JSON mode, repair pass, 429 retry
  tts_azure.py                 Indonesian SSML, word boundaries, duration revisions
  normalizer.py                Deep fallback injection + render-safe validation
  bundle_builder.py            Deterministic assembly of role outputs + TTS timing
  pipeline.py                  End-to-end orchestration and QA gate
  cli.py                       `python -m xentra --topic "..."`
remotion_project/
  src/types/production.ts      TypeScript mirror of the final contract
  src/components/              Backdrop25D, TopProgressHeader, KaraokeSubtitle, AudioMixer
  src/components/diorama/      Persistent R3F canvas, environments, props, camera rig
  src/scenes/                  The seven scene templates
  src/production_bundle.json   The only file production changes in Remotion
  public/                      Voiceover, BGM, SFX
references/                    Derived style notes; no source footage is redistributed
tests/                         Pytest suite + deterministic dummy bundle
scripts/                       Dummy bundle, placeholder audio, E2E verification
.github/workflows/             Manual cloud production workflow
```

## Diorama background layer

Each scene carries a `diorama` block: `environment`, `camera`, `lighting`,
`ground`, `fog`, `sky_color`, `ground_color`, `accent_color`, and `props`.
Nadia proposes this block, the normalizer fills safe per-template defaults and
clamps props, and `bundle_builder` derives sky/ground colors from her palette.
The Remotion side keeps one WebGL canvas alive for the whole video and swaps the
active scene's world behind the existing templates.

- Environments: `room`, `laboratory`, `city`, `forest`, `mountain`, `savanna`,
  `desert`, `arctic`, `island`, `ocean_surface`, `ocean_floor`, `datacenter`,
  `space`, `abstract`.
- Cameras: `push_in`, `orbit`, `top_down`, `macro`, `pan_left`, `pan_right`,
  `rise`, `static`.
- Grounds: `grass`, `sand`, `seabed`, `concrete`, `water`, `snow`, `dirt`,
  `rock`, `wood`, `none`.
- Props: 24 low-poly kinds including `phone`, `package`, `router`, `tower`,
  `cable`, `repeater`, `satellite`, `server_rack`, `pixel_grid`, `palm`, `boat`,
  `data_packet`, `number_card`, `heart`, `dna`, and `custom` for AI-authored
  topic objects built from JSON primitives.

The canvas renders at half resolution behind the full-resolution DOM text to
keep CI software rendering within budget. If WebGL fails, the 2D backdrop and
all scene content remain visible as the fallback layer.

## Quick start

### 1. Install

```powershell
python -m pip install -e ".[dev]"
cd remotion_project
npm ci
cd ..
```

### 2. Configure Azure

Copy `.env.example` to `.env` and fill in:

- `AZURE_OPENAI_KEY`
- `AZURE_OPENAI_ENDPOINT`
- `AZURE_OPENAI_DEPLOYMENT` (deployment name, default `gpt-4.1-mini`)
- `AZURE_OPENAI_FALLBACK_DEPLOYMENT` (default `gpt-4o-mini`; used automatically
  if the primary deployment is missing)
- `AZURE_SPEECH_KEY`
- `AZURE_SPEECH_REGION`

The pipeline uses JSON mode plus a Pydantic repair pass. It does not depend on
strict JSON Schema, because role contracts intentionally have defaults. On a
429 it waits for the 60-second TPM window before retrying.

### 3. Dry run without Azure

```powershell
python scripts/make_dummy_bundle.py --copy-to-remotion --with-audio
python -m xentra --dry-run --skip-render --topic "Fakta tidur yang jarang disadari"
```

This validates the full Python path and writes the output package using the
deterministic fixture. It does not call Azure. Drop `--skip-render` to render
the full 110-second fixture to `output/final_video.mp4`.

### 4. Preview Remotion

```powershell
cd remotion_project
npm run dev
```

The composition is `XentraShort`. The dummy bundle is already copied into
`src/production_bundle.json` and a silent 110-second voiceover exists in
`public/audio/voiceover.wav`.

### 5. Produce a real video

```powershell
python -m xentra --topic "Fakta tidur yang jarang disadari"
```

Outputs:

```
output/final_video.mp4
output/social_metadata.json
output/production_bundle.json
output/qa_report.json
output/run_summary.json
```

## Checks

```powershell
python -m pytest
python -m ruff check .
cd remotion_project
npx tsc --noEmit
cd ..
python scripts/verify_e2e.py
```

`verify_e2e.py` checks the bundle, metadata consistency, video size, and, when
`ffprobe` is available, duration and 1080x1920 dimensions. On Windows without a
system `ffprobe`, use Remotion's bundled binary:

```powershell
python scripts/verify_e2e.py --ffprobe-bin "remotion_project\node_modules\@remotion\compositor-win32-x64-msvc\ffprobe.exe"
```

## GitHub Actions

Push this directory to a GitHub repository, then run the **Produce Xentra
Video** workflow manually. `.github/workflows/produce_video.yml` is manual
(`workflow_dispatch`) and takes one `topic` input. It:

1. Checks out the repository and installs Python 3.11, Node 20, and ffmpeg.
2. Installs Python and npm dependencies.
3. Runs `pytest` and `npx tsc --noEmit`.
4. Runs the full pipeline with the supplied topic.
5. Verifies `output/final_video.mp4` and metadata.
6. Uploads the video package as a workflow artifact.

Add these repository secrets:

- `AZURE_OPENAI_KEY`
- `AZURE_OPENAI_ENDPOINT`
- `AZURE_SPEECH_KEY`

Optional repository variables:

- `AZURE_OPENAI_API_VERSION`
- `AZURE_OPENAI_DEPLOYMENT`
- `AZURE_OPENAI_FALLBACK_DEPLOYMENT`
- `AZURE_SPEECH_REGION`

## Audio assets

The checked-in BGM and SFX files under `remotion_project/public/bgm/` and
`remotion_project/public/sfx/` are deterministic synthesized placeholders. They
are safe to use for development but should be replaced with licensed tracks
before publishing. The voiceover is generated per run and is intentionally
ignored by Git. If `ffmpeg` is unavailable, the pipeline publishes
`voiceover.wav` and the bundle references that file instead of MP3.

## Design notes

- **Two contract levels.** AI-facing models are lenient (`extra="ignore"`,
  defaults) so a model can recover with a repair pass. `ProductionBundle` is
  strict (`extra="forbid"`) and validates contiguous scene frames, IDs, word
  timestamps, SFX placement, word counts, and template order.
- **Script word-count fitting.** The AI-facing `ScriptDraft` contract does not
  hard-fail on a few missing words. After fact-check, short drafts receive
  neutral transition sentences and long drafts lose whole sentences; the final
  `ProductionBundle` still enforces the strict 280-310 word range.
- **Fact-check is claim-driven.** `approved` is decided by unresolved
  `unsupported`, `needs_context`, and `corrected` items, not by advisory
  `risk_flags`. Revisions receive the exact claims, required fixes, and matching
  research context; complete `corrected_text` sentences are applied
  deterministically. After three revisions, remaining nuance/correction items
  are accepted with a warning; `unsupported` claims still stop the run.
- **Per-scene TTS.** Each scene is synthesized separately, then concatenated.
  That makes word boundaries precise and lets the pipeline revise narration up
  to three times if the measured duration is outside 110-120 seconds. The
  accepted voiceover is capped at 119.8s so the final scene's 200ms tail always
  fits inside the 7200-frame ceiling without shifting earlier scenes.
- **Voice-plan duration fitting.** Before rewriting the script, the pipeline
  adjusts SSML rate and pauses deterministically to pull the measured duration
  toward 114.9s. Script revision is only the fallback when the rate/pause limits
  are exhausted, which prevents the 135s -> 104s -> 142s oscillation.
- **Voice scenes follow the script.** Ayu supplies prosody only. The pipeline
  rebuilds exactly one voice scene per fact-checked script scene, so a model
  that splits or merges scenes cannot break the bundle after TTS has run.
- **Storyboard condensation is absorbed.** Dimas is asked to return exactly one
  storyboard scene per script scene. If he still condenses, the pipeline merges
  adjacent synthesized scenes and their word timestamps to the storyboard count
  without re-synthesizing; the audio and total duration stay identical.
- **No `undefined` at frame 0.** The normalizer injects every nested content
  block before validation. Remotion also runs a small runtime guard on the JSON
  file so a hand-edited bundle fails with a clear message instead of crashing
  on a missing property.
- **Snake_case end-to-end.** Python JSON field names and TypeScript interfaces
  match exactly. There is no mapping layer to drift.
- **Narration-to-visual lock.** Every visual scene must quote a verbatim
  `context_anchor` from its own narration and describe a `literal_visual` that
  reuses that concrete subject/action and mentions the custom topic object on
  screen. The pipeline validates the lock, spends up to two word-level repair
  passes if it drifts, then blocks the run if the frame still describes a
  generic diorama instead of the scene being narrated.
- **Locked visual system.** AI selects from an icon allowlist and a fixed set of
  background variants. It cannot write React, CSS, or arbitrary asset names.
  A stray icon name is mapped to a safe synonym or fallback with a warning
  instead of failing a run after the expensive audio and storyboard stages.
