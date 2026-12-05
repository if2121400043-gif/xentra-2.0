"""Small, dependency-free helpers used across Xentra modules."""

from .audio import (
    AudioError,
    audio_duration_ms,
    concat_wavs,
    convert_to_mp3,
    wav_duration_ms,
    write_silence_wav,
)
from .frames import (
    clamp,
    cumulative_starts,
    distribute_evenly,
    fit_durations,
    frames_to_ms,
    frames_to_seconds,
    ms_to_frames,
    seconds_to_frames,
)
from .json_io import (
    dump_model,
    load_model,
    make_run_id,
    read_json,
    utc_now_iso,
    write_json,
    write_text,
)
from .text import (
    normalize_tts_text,
    remove_artificial_hyphens,
    slugify,
    split_sentences,
    strip_markup,
    truncate_words,
)
from .timecode import (
    format_duration,
    format_srt_timestamp,
    format_timecode,
    format_vtt_timestamp,
)

__all__ = [
    "AudioError",
    "audio_duration_ms",
    "concat_wavs",
    "convert_to_mp3",
    "wav_duration_ms",
    "write_silence_wav",
    "clamp",
    "cumulative_starts",
    "distribute_evenly",
    "fit_durations",
    "frames_to_ms",
    "frames_to_seconds",
    "ms_to_frames",
    "seconds_to_frames",
    "dump_model",
    "load_model",
    "make_run_id",
    "read_json",
    "utc_now_iso",
    "write_json",
    "write_text",
    "normalize_tts_text",
    "remove_artificial_hyphens",
    "slugify",
    "split_sentences",
    "strip_markup",
    "truncate_words",
    "format_duration",
    "format_srt_timestamp",
    "format_timecode",
    "format_vtt_timestamp",
]
