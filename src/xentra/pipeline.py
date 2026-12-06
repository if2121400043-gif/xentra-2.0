"""End-to-end orchestration for Xentra 2.0."""

from __future__ import annotations

import logging
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from . import prompts
from .bundle_builder import BundleBuildError, BundleInputs, build_bundle
from .config import Settings
from .fact_repair import apply_factcheck_corrections
from .llm_client import AzureLLMClient, LLMResult
from .normalizer import (
    NormalizationError,
    normalization_issues,
    normalize_bundle,
)
from .roles import get_role
from .schemas import (
    FPS,
    MAX_TOTAL_FRAMES,
    MAX_VOICEOVER_FRAMES,
    MAX_WORDS,
    MIN_TOTAL_FRAMES,
    MIN_WORDS,
    TARGET_WORDS,
    ContentBrief,
    FactCheckReport,
    ProductionBundle,
    QACheck,
    QAReport,
    ResearchDossier,
    ScriptDraft,
    SocialMetadata,
    SoundDesignPlan,
    Storyboard,
    VisualDesignPlan,
    VoicePlan,
    word_count,
)
from .script_fit import fit_script_word_count, script_word_count
from .speech_align import SpeechAlignError, align_speech_to_storyboard
from .tts_azure import (
    AzureSpeechSynthesizer,
    SpeechResult,
    TTSDurationError,
    synthesize_with_revision,
)
from .utils import (
    make_run_id,
    read_json,
    utc_now_iso,
    write_json,
    write_silence_wav,
)
from .utils.text import slugify
from .visual_align import (
    repair_context_anchors,
    repair_visual_grounding,
    visual_context_issues,
)
from .voice_align import align_voice_plan
from .voice_fit import fit_voice_plan_duration

logger = logging.getLogger(__name__)

MAX_FACTCHECK_REVISIONS = 3


class PipelineError(RuntimeError):
    """Raised when a production run cannot complete safely."""


@dataclass(frozen=True, slots=True)
class PipelineResult:
    run_id: str
    run_dir: Path
    bundle: ProductionBundle
    bundle_path: Path
    social_path: Path
    qa_report: QAReport
    video_path: Path | None
    dry_run: bool

    def summary(self) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "dry_run": self.dry_run,
            "topic": self.bundle.meta.topic,
            "title": self.bundle.meta.title,
            "duration_seconds": self.bundle.meta.total_duration_seconds,
            "total_frames": self.bundle.meta.total_duration_in_frames,
            "scenes": self.bundle.meta.scene_count,
            "words": self.bundle.meta.word_count,
            "qa_approved": self.qa_report.approved,
            "bundle_path": str(self.bundle_path),
            "social_path": str(self.social_path),
            "video_path": str(self.video_path) if self.video_path else None,
            "run_dir": str(self.run_dir),
        }


class Pipeline:
    def __init__(
        self,
        settings: Settings,
        *,
        llm: AzureLLMClient | None = None,
        tts: AzureSpeechSynthesizer | None = None,
    ) -> None:
        self.settings = settings
        self.llm = llm or AzureLLMClient(settings)
        self.tts = tts or AzureSpeechSynthesizer(settings)
        self._system_prompts: dict[str, str] = {}

    def run(
        self,
        topic: str | None = None,
        *,
        dry_run: bool | None = None,
        skip_render: bool | None = None,
    ) -> PipelineResult:
        dry_run = self.settings.dry_run if dry_run is None else dry_run
        skip_render = self.settings.skip_render if skip_render is None else skip_render
        selected_topic = (topic or self.settings.video_topic).strip()

        if dry_run:
            selected_topic = selected_topic or "Fakta tidur yang jarang disadari"
        elif not selected_topic:
            raise PipelineError("a topic is required (--topic or VIDEO_TOPIC)")

        self.settings.ensure_directories()
        run_id = make_run_id(selected_topic)
        run_dir = self.settings.runs_dir / run_id
        run_dir.mkdir(parents=True, exist_ok=True)

        if dry_run:
            return self._run_dry(run_id, run_dir, selected_topic, skip_render)

        self.settings.require_azure()
        logger.info("Starting Xentra run %s for topic %r", run_id, selected_topic)

        brief = self._role(
            run_dir,
            "cio",
            {"topic": selected_topic, "format": prompts.format_spec()},
            ContentBrief,
        )
        research = self._role(
            run_dir,
            "researcher",
            prompts.research_input(brief),
            ResearchDossier,
        )
        script = self._role(
            run_dir,
            "scriptwriter",
            prompts.script_input(brief, research),
            ScriptDraft,
        )
        script = self._ensure_script_words(
            run_dir,
            script,
            stage="pre_factcheck",
            research=research,
        )
        factcheck = self._role(
            run_dir,
            "factchecker",
            prompts.factcheck_input(script, research),
            FactCheckReport,
        )

        script = self._resolve_factcheck(run_dir, script, research, factcheck)
        script = self._ensure_script_words(
            run_dir,
            script,
            stage="post_factcheck",
            research=research,
        )
        voice = self._role(
            run_dir,
            "voice",
            prompts.voice_input(script),
            VoicePlan,
        )
        voice = align_voice_plan(script, voice)
        logger.info(
            "Voice plan has %s scenes (script has %s)",
            len(voice.scenes),
            len(script.scenes),
        )

        current_script = script
        current_voice = voice
        voice_max_seconds = min(
            float(self.settings.target_max_seconds),
            MAX_VOICEOVER_FRAMES / FPS,
        )
        voice_center = (
            self.settings.target_min_seconds + voice_max_seconds
        ) / 2.0

        def revise(duration: float, attempt: int) -> tuple[ScriptDraft, VoicePlan]:
            nonlocal current_script, current_voice

            adjusted_voice = fit_voice_plan_duration(
                current_voice,
                duration_seconds=duration,
                target_seconds=voice_center,
                min_rate_multiplier=0.85,
                max_rate_multiplier=1.05,
            )
            if adjusted_voice is not None:
                logger.info(
                    "Adjusting voice rate/pauses for attempt %s (%.1fs toward "
                    "%.1fs)",
                    attempt,
                    duration,
                    voice_center,
                )
                current_voice = adjusted_voice
                return current_script, current_voice

            if duration < self.settings.target_min_seconds:
                direction = "tambahkan kata atau satu ide pendek"
            else:
                direction = "pangkas kata tanpa menghilangkan fakta utama"
            feedback = (
                f"Narasi saat ini {duration:.1f} detik. Target "
                f"{self.settings.target_min_seconds}-{voice_max_seconds:.1f} "
                f"detik. {direction}. Pertahankan jumlah adegan, urutan fakta, "
                "dan pertanyaan penutup."
            )
            current_script = self._role(
                run_dir,
                "scriptwriter",
                prompts.script_revision_input(
                    current_script,
                    feedback,
                    current_seconds=duration,
                    research=research,
                ),
                ScriptDraft,
                artifact_name=f"script_revision_{attempt}",
            )
            current_script = self._ensure_script_words(
                run_dir,
                current_script,
                stage=f"duration_{attempt}",
                research=research,
            )
            current_voice = self._role(
                run_dir,
                "voice",
                prompts.voice_input(current_script),
                VoicePlan,
                artifact_name=f"voice_revision_{attempt}",
            )
            current_voice = align_voice_plan(current_script, current_voice)
            return current_script, current_voice

        try:
            script, voice, speech = synthesize_with_revision(
                self.settings,
                script,
                voice,
                run_dir / "tts",
                revision_fn=revise,
                max_revisions=3,
                target_min_seconds=self.settings.target_min_seconds,
                target_max_seconds=self.settings.target_max_seconds,
                hard_max_seconds=voice_max_seconds,
                synthesizer=self.tts,
            )
        except TTSDurationError as exc:
            raise PipelineError(str(exc)) from exc

        storyboard = self._role(
            run_dir,
            "director",
            prompts.storyboard_input(script, research),
            Storyboard,
        )
        try:
            voice, speech = align_speech_to_storyboard(
                voice,
                speech,
                len(storyboard.scenes),
            )
        except SpeechAlignError as exc:
            raise PipelineError(f"speech alignment failed: {exc}") from exc
        visual = self._role(
            run_dir,
            "visual",
            prompts.visual_input(brief, research, script, storyboard),
            VisualDesignPlan,
        )
        visual = self._ensure_visual_context(run_dir, visual, script)
        logger.info(
            "Storyboard has %s scenes; visual plan has %s",
            len(storyboard.scenes),
            len(visual.scenes),
        )
        sound = self._role(
            run_dir,
            "sound",
            prompts.sound_input(storyboard),
            SoundDesignPlan,
        )
        social = self._role(
            run_dir,
            "social",
            prompts.social_input(brief, research, script),
            SocialMetadata,
        )

        sound = self._ensure_sound_assets(sound)

        logger.info(
            "Bundle inputs: script=%s storyboard=%s visual=%s voice=%s speech=%s",
            len(script.scenes),
            len(storyboard.scenes),
            len(visual.scenes),
            len(voice.scenes),
            len(speech.scenes),
        )
        try:
            bundle = build_bundle(
                BundleInputs(
                    topic=selected_topic,
                    brief=brief,
                    research=research,
                    script=script,
                    storyboard=storyboard,
                    visual=visual,
                    sound=sound,
                    voice=voice,
                    speech=speech,
                    social=social,
                )
            )
        except (BundleBuildError, NormalizationError) as exc:
            raise PipelineError(f"bundle assembly failed: {exc}") from exc

        issues = normalization_issues(bundle)
        qa = self._role(
            run_dir,
            "qa",
            prompts.qa_input(bundle, issues, visual),
            QAReport,
            artifact_name="qa_report",
        )
        if not qa.approved:
            raise PipelineError(
                "QA rejected the bundle: "
                + "; ".join(qa.blocking_issues or ["no blocking issue text"])
            )

        return self._finalize(
            run_id=run_id,
            run_dir=run_dir,
            bundle=bundle,
            speech=speech,
            qa=qa,
            skip_render=skip_render,
            dry_run=False,
        )

    def _resolve_factcheck(
        self,
        run_dir: Path,
        script: ScriptDraft,
        research: ResearchDossier,
        report: FactCheckReport,
    ) -> ScriptDraft:
        current_script = script
        current_report = report
        for attempt in range(1, MAX_FACTCHECK_REVISIONS + 1):
            if self._factcheck_passed(current_report):
                return self._ensure_script_words(
                    run_dir,
                    current_script,
                    stage="post_factcheck",
                    deterministic=True,
                    research=research,
                )

            repair = apply_factcheck_corrections(current_script, current_report)
            if repair.applied:
                logger.warning(
                    "Applied %s deterministic fact-check correction(s); "
                    "%s item(s) left for the scriptwriter",
                    repair.applied,
                    repair.skipped,
                )
                current_script = repair.script
                current_report = self._role(
                    run_dir,
                    "factchecker",
                    prompts.factcheck_input(current_script, research),
                    FactCheckReport,
                    artifact_name=f"factcheck_repair_{attempt}",
                )
                continue

            current_script = self._role(
                run_dir,
                "scriptwriter",
                prompts.factcheck_revision_input(
                    current_script, current_report, research
                ),
                ScriptDraft,
                artifact_name=f"script_factcheck_revision_{attempt}",
            )
            current_report = self._role(
                run_dir,
                "factchecker",
                prompts.factcheck_input(current_script, research),
                FactCheckReport,
                artifact_name=f"factcheck_revision_{attempt}",
            )

        if self._factcheck_passed(current_report):
            return self._ensure_script_words(
                run_dir,
                current_script,
                stage="post_factcheck",
                deterministic=True,
                research=research,
            )

        # A true claim that only lacks nuance or an exact number should not
        # burn the whole run. Unsupported claims still fail: those are the
        # dangerous ones.
        if current_report.only_nuance_issues:
            logger.warning(
                "Fact check still has nuance/correction items after %s revisions; "
                "accepting with advisory risk flags: %s",
                MAX_FACTCHECK_REVISIONS,
                "; ".join(current_report.risk_flags or ["no risk flags"]),
            )
            return self._ensure_script_words(
                run_dir,
                current_script,
                stage="post_factcheck",
                deterministic=True,
                research=research,
            )

        blockers = current_report.blocking_items
        details = [
            f"{item.verdict}: {item.claim}" for item in blockers[:3]
        ] or current_report.risk_flags or ["no blocking claim text"]
        raise PipelineError(
            "fact check still rejected the script after "
            f"{MAX_FACTCHECK_REVISIONS} revisions: " + "; ".join(details)
        )

    @staticmethod
    def _factcheck_passed(report: FactCheckReport) -> bool:
        """Approval is about unresolved claims; risk flags are advisory."""
        if report.approved:
            return True
        if not report.blocking_items:
            logger.warning(
                "Fact check not approved but has no blocking claims; "
                "accepting with advisory risk flags: %s",
                "; ".join(report.risk_flags or ["none"]),
            )
            return True
        return False

    def _ensure_script_words(
        self,
        run_dir: Path,
        script: ScriptDraft,
        *,
        stage: str,
        deterministic: bool = False,
        research: ResearchDossier | None = None,
    ) -> ScriptDraft:
        """Keep the draft inside 230-265 words before spending TTS quota."""
        words = script_word_count(script)
        if MIN_WORDS <= words <= MAX_WORDS:
            return script

        if words < MIN_WORDS:
            current = script
            for attempt in range(1, 4):
                words = script_word_count(current)
                if words >= MIN_WORDS:
                    break
                needed = max(MIN_WORDS - words, TARGET_WORDS - words)
                middle_sorted = sorted(
                    current.scenes[1:-1],
                    key=lambda s: word_count(s.narration),
                )
                num_to_expand = max(2, min(len(middle_sorted), (needed + 8) // 9))
                target_indices = [s.index for s in middle_sorted[:num_to_expand]]
                feedback = (
                    f"Naskah saat ini baru {words} kata, masih kurang {MIN_WORDS - words} "
                    f"kata dari batas minimal {MIN_WORDS} kata (target ideal: {TARGET_WORDS} kata). "
                    f"WAJIB perpanjang adegan nomor {target_indices} dengan menambahkan "
                    "1 kalimat baru (9-12 kata) di MASING-MASING adegan tersebut berisi "
                    "detail kronologi, angka, atau fakta konkret dari research_facts. "
                    "JANGAN memendekkan adegan lain dan DILARANG memakai kalimat klise "
                    "atau fakta di luar research_facts."
                )
                current = self._role(
                    run_dir,
                    "scriptwriter",
                    prompts.script_revision_input(
                        current, feedback, research=research
                    ),
                    ScriptDraft,
                    artifact_name=f"script_expand_{stage}_{attempt}",
                )
            final_words = script_word_count(current)
            if final_words < MIN_WORDS and research is not None:
                current = self._expand_from_research(current, research)
                final_words = script_word_count(current)
            if final_words > MAX_WORDS:
                current = fit_script_word_count(current)
                final_words = script_word_count(current)
            if MIN_WORDS <= final_words <= MAX_WORDS:
                if stage == "post_factcheck" and research is not None:
                    check = self._role(
                        run_dir,
                        "factchecker",
                        prompts.factcheck_input(current, research),
                        FactCheckReport,
                        artifact_name=f"factcheck_post_expand_{stage}",
                    )
                    if not self._factcheck_passed(check):
                        current = apply_factcheck_corrections(
                            current, check
                        ).script
                        if script_word_count(current) > MAX_WORDS:
                            current = fit_script_word_count(current)
                return current
            raise PipelineError(
                f"script {stage} stayed below {MIN_WORDS} words after "
                f"expansion; got {final_words}"
            )

        if deterministic:
            # After fact-check approval, do not ask the LLM for another rewrite:
            # dropping whole sentences cannot introduce a new claim.
            fitted = fit_script_word_count(script)
            fitted_words = script_word_count(fitted)
            if MIN_WORDS <= fitted_words <= MAX_WORDS:
                logger.warning(
                    "Script %s trimmed deterministically from %s to %s words",
                    stage,
                    words,
                    fitted_words,
                )
                return fitted
            raise PipelineError(
                f"script {stage} has {words} words and could not be trimmed into "
                f"the {MIN_WORDS}-{MAX_WORDS} range"
            )

        current = script
        for attempt in range(1, 3):
            words = script_word_count(current)
            if words <= MAX_WORDS:
                return current
            feedback = (
                f"Naskah saat ini {words} kata, melebihi batas {MAX_WORDS} kata. "
                f"Kurangi sekitar {words - MAX_WORDS} kata. "
                "Pertahankan jumlah adegan, fakta utama, urutan, dan pertanyaan "
                "penutup. Jangan menghapus fakta utama atau mengubah pertanyaan "
                "penutup."
            )
            current = self._role(
                run_dir,
                "scriptwriter",
                prompts.script_revision_input(current, feedback),
                ScriptDraft,
                artifact_name=f"script_trim_{stage}_{attempt}",
            )
            if script_word_count(current) < MIN_WORDS:
                current = fit_script_word_count(current)
                break

        fitted = fit_script_word_count(current)
        fitted_words = script_word_count(fitted)
        if MIN_WORDS <= fitted_words <= MAX_WORDS:
            logger.warning(
                "Script %s trimmed to %s words", stage, fitted_words
            )
            return fitted

        raise PipelineError(
            f"script {stage} stayed outside {MIN_WORDS}-{MAX_WORDS} words "
            f"after trimming; got {fitted_words}"
        )

    @staticmethod
    def _expand_from_research(
        script: ScriptDraft, research: ResearchDossier
    ) -> ScriptDraft:
        """Append unused factual details from research if LLM expansion stays short."""
        scenes = list(script.scenes)
        existing_lower = " ".join(s.narration.lower() for s in scenes)
        fact_pool = [
            fact.explanation.strip()
            for fact in research.facts
            if fact.explanation.strip()
            and fact.explanation.strip()[:28].lower() not in existing_lower
        ] + [
            fact.claim.strip()
            for fact in research.facts
            if fact.claim.strip()
            and fact.claim.strip()[:28].lower() not in existing_lower
        ]
        if not fact_pool:
            return script

        middle_indices = sorted(
            range(1, len(scenes) - 1),
            key=lambda idx: word_count(scenes[idx].narration),
        )
        for fact_text, scene_idx in zip(fact_pool, middle_indices, strict=False):
            if sum(word_count(s.narration) for s in scenes) >= MIN_WORDS:
                break
            base = scenes[scene_idx].narration.strip()
            sep = " " if base.endswith((".", "!", "?")) else ". "
            addition = fact_text.split(".")[0].strip()
            if addition and not addition.endswith((".", "!", "?")):
                addition += "."
            scenes[scene_idx] = scenes[scene_idx].model_copy(
                update={"narration": f"{base}{sep}{addition}"}
            )
        return script.model_copy(update={"scenes": scenes})

    def _ensure_sound_assets(self, sound: SoundDesignPlan) -> SoundDesignPlan:
        bgm_dir = self.settings.remotion_public_dir / "bgm"
        sfx_dir = self.settings.remotion_public_dir / "sfx"

        track = sound.bgm_track
        if not (bgm_dir / track).exists():
            fallback = "curious.wav"
            logger.warning(
                "BGM %s is missing; falling back to %s", track, fallback
            )
            sound = sound.model_copy(update={"bgm_track": fallback})

        existing = {
            path.stem
            for path in sfx_dir.glob("*")
            if path.suffix.lower() in {".wav", ".mp3"}
        }
        cues = [cue for cue in sound.sfx_cues if cue.sfx.value in existing]
        if len(cues) != len(sound.sfx_cues):
            logger.warning(
                "Dropped %s SFX cues with missing assets",
                len(sound.sfx_cues) - len(cues),
            )
        return sound.model_copy(update={"sfx_cues": cues})

    def _ensure_visual_context(
        self,
        run_dir: Path,
        visual: VisualDesignPlan,
        script: ScriptDraft,
    ) -> VisualDesignPlan:
        """Repair a visual plan that drifted away from the narration.

        The first pass is deliberately strict: if Nadia cannot quote the scene
        narration and describe the same concrete action, the pipeline spends one
        more visual call before the bundle is allowed to reach QA and render.
        """

        anchored = repair_context_anchors(visual, script)
        if anchored != visual:
            logger.info("Repaired paraphrased or missing visual context anchors")
            visual = anchored

        grounded = repair_visual_grounding(visual, script)
        if grounded != visual:
            logger.info("Aligned literal_visual grounding tags deterministically")
            visual = grounded

        max_repairs = 2
        for attempt in range(1, max_repairs + 1):
            issues = visual_context_issues(visual, script)
            if not issues:
                return visual

            logger.warning(
                "Visual plan drifted from narration; repair attempt %s/%s for "
                "%s scene(s): %s",
                attempt,
                max_repairs,
                len(issues),
                "; ".join(issues[:4]),
            )
            repaired = self._role(
                run_dir,
                "visual",
                prompts.visual_repair_input(visual, script, issues),
                VisualDesignPlan,
                artifact_name=f"visual_context_repair_{attempt}",
            )
            visual = repair_visual_grounding(
                repair_context_anchors(repaired, script), script
            )

        remaining = visual_context_issues(visual, script)
        if remaining:
            raise PipelineError(
                "visual context still does not match the narration after "
                f"{max_repairs} repair attempts: "
                + "; ".join(remaining[:6])
            )
        return visual

    def _role(
        self,
        run_dir: Path,
        role_key: str,
        payload: dict[str, Any] | str,
        expected_type: type[Any],
        *,
        artifact_name: str | None = None,
    ) -> Any:
        spec = get_role(role_key)
        if role_key not in self._system_prompts:
            self._system_prompts[role_key] = prompts.build_system_prompt(
                spec, self.settings.employees_dir
            )

        logger.info("Running %s", spec.display_name)
        result: LLMResult[Any] = self.llm.complete_json(
            system_prompt=self._system_prompts[role_key],
            user_payload=payload,
            schema=spec.output_model,
            max_repairs=2,
            max_output_tokens=spec.max_output_tokens,
            temperature=spec.temperature,
        )
        if not isinstance(result.model, expected_type):
            raise PipelineError(
                f"{spec.display_name} returned {type(result.model).__name__}, "
                f"expected {expected_type.__name__}"
            )

        artifact_dir = run_dir / "artifacts"
        artifact_dir.mkdir(parents=True, exist_ok=True)
        write_json(
            artifact_dir / f"{artifact_name or role_key}.json",
            result.model,
        )
        logger.info(
            "%s finished in %s attempt(s), usage=%s",
            spec.display_name,
            result.attempts,
            result.usage,
        )
        return result.model

    def _run_dry(
        self,
        run_id: str,
        run_dir: Path,
        topic: str,
        skip_render: bool,
    ) -> PipelineResult:
        fixture = self.settings.project_root / "tests" / "fixtures" / "production_bundle_dummy.json"
        if not fixture.exists():
            raise PipelineError(
                f"dry-run fixture not found: {fixture}. "
                "Run scripts/make_dummy_bundle.py first."
            )
        raw = read_json(fixture)
        raw.setdefault("meta", {})["topic"] = topic
        raw["meta"]["title"] = raw["meta"].get("title") or topic
        raw["meta"]["slug"] = slugify(raw["meta"]["title"])
        bundle = normalize_bundle(raw)

        voiceover = self.settings.remotion_public_dir / "audio" / "voiceover.wav"
        if not voiceover.exists():
            write_silence_wav(voiceover, 110_000)
            logger.info("Created silent dummy voiceover at %s", voiceover)

        issues = normalization_issues(bundle)
        qa = local_qa(bundle, issues)
        return self._finalize(
            run_id=run_id,
            run_dir=run_dir,
            bundle=bundle,
            speech=None,
            qa=qa,
            skip_render=skip_render,
            dry_run=True,
        )

    def _finalize(
        self,
        *,
        run_id: str,
        run_dir: Path,
        bundle: ProductionBundle,
        speech: SpeechResult | None,
        qa: QAReport,
        skip_render: bool,
        dry_run: bool,
    ) -> PipelineResult:
        if speech is not None:
            self._publish_voiceover(speech)

        write_json(run_dir / "production_bundle.json", bundle)
        write_json(self.settings.bundle_path, bundle)
        write_json(run_dir / "qa_report.json", qa)
        write_json(run_dir / "social_metadata.json", bundle.social)

        self.settings.output_dir.mkdir(parents=True, exist_ok=True)
        social_path = write_json(
            self.settings.output_dir / "social_metadata.json",
            bundle.social,
        )
        write_json(self.settings.output_dir / "production_bundle.json", bundle)
        write_json(self.settings.output_dir / "qa_report.json", qa)

        video_path: Path | None = None
        if not skip_render:
            video_path = self.settings.output_dir / "final_video.mp4"
            self._render(video_path)

        summary = {
            "run_id": run_id,
            "finished_at": utc_now_iso(),
            "dry_run": dry_run,
            "topic": bundle.meta.topic,
            "title": bundle.meta.title,
            "duration_seconds": bundle.meta.total_duration_seconds,
            "total_frames": bundle.meta.total_duration_in_frames,
            "scenes": bundle.meta.scene_count,
            "words": bundle.meta.word_count,
            "qa_approved": qa.approved,
            "video_path": str(video_path) if video_path else None,
        }
        write_json(run_dir / "run_summary.json", summary)
        write_json(self.settings.output_dir / "run_summary.json", summary)

        return PipelineResult(
            run_id=run_id,
            run_dir=run_dir,
            bundle=bundle,
            bundle_path=self.settings.bundle_path,
            social_path=social_path,
            qa_report=qa,
            video_path=video_path,
            dry_run=dry_run,
        )

    def _publish_voiceover(self, speech: SpeechResult) -> None:
        audio_dir = self.settings.remotion_public_dir / "audio"
        audio_dir.mkdir(parents=True, exist_ok=True)
        if speech.mp3_path and speech.mp3_path.exists():
            target = audio_dir / "voiceover.mp3"
            shutil.copy2(speech.mp3_path, target)
            logger.info("Published %s", target)
            return
        target = audio_dir / "voiceover.wav"
        shutil.copy2(speech.wav_path, target)
        logger.info("Published %s", target)

    def _render(self, output_path: Path) -> None:
        npx = shutil.which("npx")
        if npx is None:
            raise PipelineError("npx was not found on PATH")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        command = [
            npx,
            "--no-install",
            "remotion",
            "render",
            "src/index.ts",
            self.settings.composition_id,
            str(output_path),
            "--codec=h264",
            f"--crf={self.settings.remotion_crf}",
            f"--concurrency={self.settings.remotion_concurrency}",
            "--overwrite",
        ]
        logger.info("Rendering: %s", " ".join(command))
        result = subprocess.run(
            command,
            cwd=self.settings.remotion_dir,
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            raise PipelineError(
                "Remotion render failed:\n"
                f"stdout: {result.stdout[-4000:]}\n"
                f"stderr: {result.stderr[-4000:]}"
            )
        logger.info("Rendered %s", output_path)


def local_qa(bundle: ProductionBundle, issues: list[str]) -> QAReport:
    checks: list[QACheck] = []

    def check(name: str, passed: bool, detail: str = "") -> None:
        checks.append(QACheck(name=name, passed=passed, detail=detail))

    check(
        "duration",
        MIN_TOTAL_FRAMES <= bundle.meta.total_duration_in_frames <= MAX_TOTAL_FRAMES,
        f"{bundle.meta.total_duration_in_frames} frames",
    )
    check(
        "scene_count",
        15 <= bundle.meta.scene_count <= 18,
        str(bundle.meta.scene_count),
    )
    check(
        "word_count",
        MIN_WORDS <= bundle.meta.word_count <= MAX_WORDS,
        str(bundle.meta.word_count),
    )
    check(
        "hook_first",
        bundle.scenes[0].scene_template.value == "hook_kinetic",
    )
    check(
        "cta_last",
        bundle.scenes[-1].scene_template.value == "discussion_cta",
    )
    templates = {scene.scene_template.value for scene in bundle.scenes}
    check("all_templates", len(templates) == 7, ", ".join(sorted(templates)))
    check(
        "word_timestamps",
        all(scene.words for scene in bundle.scenes),
    )
    check(
        "no_mascot",
        all("maskot" not in scene.narration.lower() for scene in bundle.scenes),
    )
    check(
        "social_hashtags",
        all(
            len(platform.hashtags) >= 3
            for platform in (
                bundle.social.youtube_shorts,
                bundle.social.tiktok,
                bundle.social.instagram_reels,
            )
        ),
    )

    blocking = [issue for issue in issues]
    blocking.extend(
        f"{check_item.name}: {check_item.detail}"
        for check_item in checks
        if not check_item.passed
    )
    return QAReport(
        approved=not blocking,
        checks=checks,
        blocking_issues=blocking,
        warnings=[],
    )
