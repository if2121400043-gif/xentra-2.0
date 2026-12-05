"""Verify that a production run produced a usable video and metadata package."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from xentra.schemas import ProductionBundle, SocialMetadata


class VerificationError(RuntimeError):
    """Raised when the output package is incomplete or inconsistent."""


def _load_json(path: Path) -> object:
    if not path.exists():
        raise VerificationError(f"missing file: {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise VerificationError(f"invalid JSON in {path}: {exc}") from exc


def _ffprobe_duration(path: Path, ffprobe_bin: str) -> float | None:
    if shutil.which(ffprobe_bin) is None:
        return None
    command = [
        ffprobe_bin,
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(path),
    ]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise VerificationError(
            f"ffprobe failed for {path}: {result.stderr.strip()}"
        )
    try:
        return float(result.stdout.strip())
    except ValueError as exc:
        raise VerificationError(
            f"ffprobe returned a non-numeric duration: {result.stdout!r}"
        ) from exc


def _ffprobe_dimensions(path: Path, ffprobe_bin: str) -> tuple[int, int] | None:
    if shutil.which(ffprobe_bin) is None:
        return None
    command = [
        ffprobe_bin,
        "-v",
        "error",
        "-select_streams",
        "v:0",
        "-show_entries",
        "stream=width,height",
        "-of",
        "csv=s=x:p=0",
        str(path),
    ]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise VerificationError(
            f"ffprobe failed for {path}: {result.stderr.strip()}"
        )
    raw = result.stdout.strip()
    parts = [part for part in raw.split("x") if part]
    if len(parts) != 2:
        raise VerificationError(f"unexpected ffprobe dimensions: {raw!r}")
    width_text, height_text = parts
    try:
        return int(width_text), int(height_text)
    except ValueError as exc:
        raise VerificationError(f"unexpected ffprobe dimensions: {raw!r}") from exc


def verify(output_dir: Path, ffprobe_bin: str, min_video_bytes: int) -> dict:
    bundle_raw = _load_json(output_dir / "production_bundle.json")
    bundle = ProductionBundle.model_validate(bundle_raw)
    social = SocialMetadata.model_validate(_load_json(output_dir / "social_metadata.json"))
    if social != bundle.social:
        raise VerificationError("social_metadata.json does not match the bundle")

    video = output_dir / "final_video.mp4"
    if not video.exists():
        raise VerificationError(f"missing video: {video}")
    size = video.stat().st_size
    if size < min_video_bytes:
        raise VerificationError(
            f"video is too small ({size} bytes); expected at least {min_video_bytes}"
        )

    duration = _ffprobe_duration(video, ffprobe_bin)
    if duration is not None and not 108.0 <= duration <= 122.0:
        raise VerificationError(
            f"video duration {duration:.2f}s is outside the 108-122s tolerance"
        )

    dimensions = _ffprobe_dimensions(video, ffprobe_bin)
    if dimensions is not None and dimensions != (1080, 1920):
        raise VerificationError(
            f"video dimensions {dimensions} are not 1080x1920"
        )

    return {
        "video": str(video),
        "size_bytes": size,
        "duration_seconds": duration,
        "dimensions": dimensions,
        "scenes": bundle.meta.scene_count,
        "words": bundle.meta.word_count,
        "frames": bundle.meta.total_duration_in_frames,
        "qa": "passed",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "output",
        help="Directory containing final_video.mp4 and the metadata files.",
    )
    parser.add_argument("--ffprobe-bin", default="ffprobe")
    parser.add_argument("--min-video-bytes", type=int, default=1_000_000)
    args = parser.parse_args()

    try:
        summary = verify(args.output_dir, args.ffprobe_bin, args.min_video_bytes)
    except (VerificationError, ValueError) as exc:
        print(f"verification failed: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
