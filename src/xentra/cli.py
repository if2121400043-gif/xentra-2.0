"""Command-line entry point: ``python -m xentra --topic "..."``."""

from __future__ import annotations

import argparse
import json
import logging
from collections.abc import Sequence
from pathlib import Path

from .config import ConfigError, load_settings
from .pipeline import Pipeline, PipelineError

LOGGER = logging.getLogger("xentra")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="xentra",
        description="Xentra 2.0 — produce a vertical video from one topic.",
    )
    parser.add_argument(
        "--topic",
        "-t",
        help="Video topic. Falls back to VIDEO_TOPIC from the environment.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Use the dummy bundle and skip Azure entirely.",
    )
    parser.add_argument(
        "--skip-render",
        action="store_true",
        help="Build and validate the bundle, but do not run Remotion.",
    )
    parser.add_argument(
        "--env-file",
        type=Path,
        help="Optional .env file path.",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    try:
        settings = load_settings(env_file=args.env_file)
        result = Pipeline(settings).run(
            topic=args.topic,
            dry_run=args.dry_run or None,
            skip_render=args.skip_render or None,
        )
    except (ConfigError, PipelineError) as exc:
        LOGGER.error("%s", exc)
        return 2
    except Exception:
        LOGGER.exception("unexpected failure")
        return 1

    print(json.dumps(result.summary(), indent=2, ensure_ascii=False))
    return 0
