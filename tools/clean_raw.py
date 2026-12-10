#!/usr/bin/env python3
"""Clean ESPHome ``remote_receiver`` raw dump logs into transmit-ready YAML.

Usage examples:
    pbpaste | python3 tools/clean_raw.py
    python3 tools/clean_raw.py capture.log --single-frame --repeat 2
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Iterable, Sequence

ANSI_ESCAPE_RE = re.compile(r"\x1b\[[0-9;]*m")
LOG_PREFIX_RE = re.compile(
    r"^\s*(?:\[\d{2}:\d{2}:\d{2}(?:\.\d+)?\])?"
    r"(?:\[[A-Z]\])?"
    r"(?:\[[^\]]+\]:?)?\s*"
)
RECEIVED_LABEL_RE = re.compile(r"^\s*Received\s+Raw\s*:\s*", re.IGNORECASE)
INT_TOKEN_RE = re.compile(r"[+-]?\d+")


def strip_log_prefixes(text: str) -> str:
    """Remove ANSI color codes, ESPHome timestamps/tags, and 'Received Raw:' labels."""
    cleaned_lines: list[str] = []
    for raw_line in text.splitlines():
        line = ANSI_ESCAPE_RE.sub("", raw_line)
        line = LOG_PREFIX_RE.sub("", line)
        line = RECEIVED_LABEL_RE.sub("", line)
        if line.strip():
            cleaned_lines.append(line)
    return " ".join(cleaned_lines)


def parse_timings(text: str) -> list[int]:
    """Parse signed microsecond timings from cleaned or raw ESPHome log text."""
    stripped = strip_log_prefixes(text)
    timings = [int(tok) for tok in INT_TOKEN_RE.findall(stripped)]
    if not timings:
        raise ValueError("No integer timings found in input.")
    return timings


def validate_alternating_signs(timings: Sequence[int]) -> None:
    """Ensure pulse/space timings strictly alternate positive and negative signs."""
    if not timings:
        raise ValueError("Timing sequence is empty.")
    for idx, value in enumerate(timings):
        if value == 0:
            raise ValueError(f"Timing at index {idx} is zero; expected non-zero pulse/space.")
        if idx > 0:
            prev = timings[idx - 1]
            if (prev > 0 and value > 0) or (prev < 0 and value < 0):
                raise ValueError(
                    f"Non-alternating signs at indices {idx - 1} and {idx}: "
                    f"{prev}, {value}"
                )


def split_frames(
    timings: Sequence[int],
    gap_threshold: int = 5000,
    drop_incomplete_trailing: bool = True,
) -> list[list[int]]:
    """Split a continuous raw capture into frames on large negative inter-frame gaps.

    Each complete frame keeps its trailing gap value (e.g., ``-8914``). When at
    least one gap-delimited frame exists and a trailing chunk lacks the gap (or
    is shorter than the complete frames), that trailing partial frame is dropped.
    """
    if gap_threshold <= 0:
        raise ValueError("gap_threshold must be positive.")

    frames: list[list[int]] = []
    current: list[int] = []

    for value in timings:
        current.append(value)
        if value <= -gap_threshold:
            frames.append(current)
            current = []

    if current:
        if drop_incomplete_trailing and frames:
            # A trailing chunk after one or more gap-terminated frames has no
            # closing gap and is almost always truncated at buffer/press end.
            pass
        else:
            frames.append(current)

    if not frames:
        raise ValueError("No frames could be extracted from timings.")

    return frames


def format_yaml_snippet(
    timings: Sequence[int],
    repeat_count: int = 2,
    raw_only: bool = False,
    indent: int = 6,
) -> str:
    """Format a timing list as either a raw `[...]` literal or ESPHome YAML block."""
    code_list = "[" + ", ".join(str(v) for v in timings) + "]"
    if raw_only:
        return code_list

    pad = " " * indent
    return (
        f"{pad}- repeat:\n"
        f"{pad}    count: {repeat_count}\n"
        f"{pad}    then:\n"
        f"{pad}      - remote_transmitter.transmit_raw:\n"
        f"{pad}          code: {code_list}"
    )


def clean_raw_log(
    text: str,
    *,
    gap_threshold: int = 5000,
    drop_incomplete_trailing: bool = True,
    single_frame: bool = False,
    repeat_count: int = 2,
    raw_only: bool = False,
    allow_non_alternating: bool = False,
) -> str:
    """End-to-end pipeline: strip log prefixes, validate, split, and format YAML."""
    timings = parse_timings(text)
    if not allow_non_alternating:
        validate_alternating_signs(timings)

    frames = split_frames(
        timings,
        gap_threshold=gap_threshold,
        drop_incomplete_trailing=drop_incomplete_trailing,
    )

    if single_frame:
        selected = frames[0]
    else:
        selected = [value for frame in frames for value in frame]

    return format_yaml_snippet(
        selected,
        repeat_count=repeat_count,
        raw_only=raw_only,
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Clean ESPHome remote_receiver raw dump logs into YAML."
    )
    parser.add_argument(
        "input",
        nargs="?",
        default="-",
        help="Path to raw log file, or '-' to read from stdin (default).",
    )
    parser.add_argument(
        "--gap-threshold",
        type=int,
        default=5000,
        help="Minimum negative gap magnitude (us) used to split frames (default: 5000).",
    )
    parser.add_argument(
        "--keep-incomplete",
        action="store_true",
        help="Keep trailing partial frame even if it lacks a closing gap.",
    )
    parser.add_argument(
        "--single-frame",
        action="store_true",
        help="Output only the first complete frame instead of all complete frames.",
    )
    parser.add_argument(
        "--repeat",
        type=int,
        default=2,
        help="Repeat count to emit in the YAML snippet (default: 2).",
    )
    parser.add_argument(
        "--raw-only",
        action="store_true",
        help="Print only the `[...]` integer list without YAML wrapper.",
    )
    parser.add_argument(
        "--allow-non-alternating",
        action="store_true",
        help="Skip alternating-sign validation.",
    )
    return parser


def main(argv: Iterable[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)

    if args.input == "-":
        raw_text = sys.stdin.read()
    else:
        raw_text = Path(args.input).read_text(encoding="utf-8")

    try:
        output = clean_raw_log(
            raw_text,
            gap_threshold=args.gap_threshold,
            drop_incomplete_trailing=not args.keep_incomplete,
            single_frame=args.single_frame,
            repeat_count=args.repeat,
            raw_only=args.raw_only,
            allow_non_alternating=args.allow_non_alternating,
        )
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
