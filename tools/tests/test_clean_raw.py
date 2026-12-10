"""Unit tests for tools/clean_raw.py."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import clean_raw  # noqa: E402


SAMPLE_LOG = """
[18:04:12.101][I][remote.raw:041]: Received Raw: 349, -316, 699, -710, 301, -332,
[18:04:12.105][I][remote.raw:041]:   695, -8914,
[18:04:12.110][I][remote.raw:041]:   353, -714, 319, -315, 708, -706, 715, -8898,
[18:04:12.115][I][remote.raw:041]:   356, -682, 334
"""


def test_strip_and_parse_timings() -> None:
    timings = clean_raw.parse_timings(SAMPLE_LOG)
    assert timings[:4] == [349, -316, 699, -710]
    assert timings[-3:] == [356, -682, 334]


def test_drops_incomplete_trailing_frame() -> None:
    timings = clean_raw.parse_timings(SAMPLE_LOG)
    frames = clean_raw.split_frames(timings, gap_threshold=5000)
    assert len(frames) == 2
    assert frames[0][-1] == -8914
    assert frames[1][-1] == -8898


def test_keep_incomplete_trailing_frame_when_requested() -> None:
    timings = clean_raw.parse_timings(SAMPLE_LOG)
    frames = clean_raw.split_frames(
        timings, gap_threshold=5000, drop_incomplete_trailing=False
    )
    assert len(frames) == 3
    assert frames[2] == [356, -682, 334]


def test_single_frame_yaml_output() -> None:
    yaml_out = clean_raw.clean_raw_log(
        SAMPLE_LOG, single_frame=True, repeat_count=3
    )
    assert "count: 3" in yaml_out
    assert "remote_transmitter.transmit_raw:" in yaml_out
    assert "code: [349, -316, 699, -710, 301, -332, 695, -8914]" in yaml_out


def test_raw_only_multi_frame_output() -> None:
    raw_out = clean_raw.clean_raw_log(SAMPLE_LOG, raw_only=True)
    assert raw_out == (
        "[349, -316, 699, -710, 301, -332, 695, -8914, "
        "353, -714, 319, -315, 708, -706, 715, -8898]"
    )


def test_rejects_non_alternating_signs() -> None:
    bad_log = "[12:00:00.000][I][remote.raw:041]: 350, 700, -320"
    with pytest.raises(ValueError, match="Non-alternating signs"):
        clean_raw.clean_raw_log(bad_log)


def test_rejects_empty_input() -> None:
    with pytest.raises(ValueError, match="No integer timings"):
        clean_raw.clean_raw_log("[12:00:00.000][I][remote.raw:041]: Received Raw:")


def test_cli_reads_file(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    log_file = tmp_path / "capture.log"
    log_file.write_text(SAMPLE_LOG, encoding="utf-8")
    rc = clean_raw.main([str(log_file), "--single-frame", "--raw-only"])
    captured = capsys.readouterr()
    assert rc == 0
    assert captured.out.strip() == "[349, -316, 699, -710, 301, -332, 695, -8914]"
