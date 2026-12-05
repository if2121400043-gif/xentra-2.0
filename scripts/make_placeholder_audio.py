"""Generate deterministic placeholder BGM and SFX WAV files.

These are intentionally simple synthesized beds so the repository can render
end-to-end without shipping copyrighted audio. Replace them with licensed
tracks before publishing.
"""

from __future__ import annotations

import math
import random
import struct
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SAMPLE_RATE = 24_000
AMPLITUDE = 0.22


def _write_wav(path: Path, samples: list[float]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(SAMPLE_RATE)
        frames = bytearray()
        for sample in samples:
            clipped = max(-1.0, min(1.0, sample))
            frames.extend(struct.pack("<h", int(clipped * 32767)))
        handle.writeframes(bytes(frames))


def _fade(samples: list[float], fade_seconds: float = 1.2) -> list[float]:
    fade = int(SAMPLE_RATE * fade_seconds)
    total = len(samples)
    for index in range(min(fade, total)):
        gain = index / fade
        samples[index] *= gain
        samples[total - index - 1] *= gain
    return samples


def make_bgm(mood: str, root_hz: float, third_hz: float, fifth_hz: float) -> list[float]:
    duration = 20.0
    total = int(SAMPLE_RATE * duration)
    samples: list[float] = []
    for index in range(total):
        t = index / SAMPLE_RATE
        tremolo = 0.72 + 0.28 * math.sin(2 * math.pi * 0.08 * t)
        pad = (
            0.55 * math.sin(2 * math.pi * root_hz * t)
            + 0.28 * math.sin(2 * math.pi * third_hz * t + 0.4)
            + 0.18 * math.sin(2 * math.pi * fifth_hz * t + 0.9)
        )
        shimmer = 0.05 * math.sin(2 * math.pi * (fifth_hz * 2.01) * t)
        samples.append(AMPLITUDE * tremolo * (pad + shimmer))
    return _fade(samples)


def make_whoosh() -> list[float]:
    duration = 0.65
    total = int(SAMPLE_RATE * duration)
    rng = random.Random(7)
    samples: list[float] = []
    for index in range(total):
        t = index / SAMPLE_RATE
        progress = t / duration
        envelope = math.sin(math.pi * progress) ** 1.7
        noise = rng.uniform(-1.0, 1.0)
        tone = math.sin(2 * math.pi * (180 + 900 * progress) * t)
        samples.append(0.32 * envelope * (0.7 * noise + 0.3 * tone))
    return samples


def make_pop() -> list[float]:
    duration = 0.18
    total = int(SAMPLE_RATE * duration)
    samples: list[float] = []
    phase = 0.0
    for index in range(total):
        t = index / SAMPLE_RATE
        progress = t / duration
        frequency = 720 - 480 * progress
        phase += 2 * math.pi * frequency / SAMPLE_RATE
        envelope = math.exp(-9 * progress)
        samples.append(0.55 * envelope * math.sin(phase))
    return samples


def make_ding() -> list[float]:
    duration = 0.9
    total = int(SAMPLE_RATE * duration)
    samples: list[float] = []
    for index in range(total):
        t = index / SAMPLE_RATE
        envelope = math.exp(-4.5 * t)
        samples.append(
            0.3
            * envelope
            * (
                math.sin(2 * math.pi * 880 * t)
                + 0.55 * math.sin(2 * math.pi * 1320 * t)
                + 0.25 * math.sin(2 * math.pi * 1760 * t)
            )
        )
    return samples


def make_impact() -> list[float]:
    duration = 0.55
    total = int(SAMPLE_RATE * duration)
    rng = random.Random(11)
    samples: list[float] = []
    for index in range(total):
        t = index / SAMPLE_RATE
        envelope = math.exp(-6.5 * t)
        low = math.sin(2 * math.pi * 72 * t)
        noise = rng.uniform(-1.0, 1.0) * math.exp(-18 * t)
        samples.append(0.55 * envelope * (0.75 * low + 0.25 * noise))
    return samples


def main() -> int:
    bgm_dir = ROOT / "remotion_project" / "public" / "bgm"
    sfx_dir = ROOT / "remotion_project" / "public" / "sfx"

    moods = {
        "curious": (110.0, 164.81, 220.0),
        "energetic": (130.81, 196.0, 261.63),
        "calm": (98.0, 146.83, 196.0),
        "dramatic": (82.41, 123.47, 164.81),
        "warm": (130.81, 164.81, 196.0),
    }
    for mood, frequencies in moods.items():
        path = bgm_dir / f"{mood}.wav"
        _write_wav(path, make_bgm(mood, *frequencies))
        print(f"wrote {path}")

    effects = {
        "whoosh": make_whoosh,
        "pop": make_pop,
        "ding": make_ding,
        "impact": make_impact,
    }
    for name, factory in effects.items():
        path = sfx_dir / f"{name}.wav"
        _write_wav(path, factory())
        print(f"wrote {path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
