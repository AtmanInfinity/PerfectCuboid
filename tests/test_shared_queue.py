# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Tests for tools/shared_queue.py."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import shared_queue as sq


def test_claim_atomic_skip_closed_and_yield_demotion(tmp_path: Path) -> None:
    jobs = [
        {"id": "j1", "method": "slow_m", "m": 151, "n": 112, "setting": "s1", "priority": 1.0},
        {"id": "j2", "method": "fast_m", "m": 151, "n": 112, "setting": "s2", "priority": 0.5},
        {"id": "j3", "method": "fast_m", "m": 154, "n": 15, "setting": "s3", "priority": 0.5},
    ]
    (tmp_path / "queue.json").write_text(json.dumps(jobs), encoding="utf-8")

    # Simulate 2+ hours of slow_m running with zero closures so it gets demoted below fast_m.
    t0 = time.time() - 8000
    events = [
        {"event": "done", "ts": t0, "method": "slow_m", "m": 101, "n": 2, "status": "not_closed", "closed": False, "seconds": 7500.0},
    ]
    (tmp_path / "events.jsonl").write_text("\n".join(json.dumps(e) for e in events) + "\n", encoding="utf-8")

    y = sq.compute_method_yield(events, yield_window_s=7200.0, demote_factor=0.15)
    assert y["slow_m"]["demoted"] is True
    assert y["slow_m"]["multiplier"] == 0.15

    # fast_m (0.5 * 1.0 = 0.5) now beats demoted slow_m (1.0 * 0.15 = 0.15)
    first = sq.claim_next_job(tmp_path, "core-0")
    assert first is not None and first["id"] == "j2"

    # Closing (151, 112) automatically skips j1 (another method for the same fiber)
    sq.mark_job_done(tmp_path, "core-0", first, status="ok", closed=True, seconds=4.2)
    nxt = sq.claim_next_job(tmp_path, "core-1")
    assert nxt is not None and nxt["id"] == "j3"

    st = sq.get_status(tmp_path)
    assert st["closed_fibers"] == 1
    assert st["closed_list"] == [(151, 112)]
    assert st["method_yield"]["slow_m"]["demoted"] is True
    assert st["method_yield"]["fast_m"]["closed"] == 1


def test_build_queue_rejects_non_3_mod_8_covering_qc_primes(tmp_path: Path) -> None:
    import pytest

    with pytest.raises(ValueError, match="p == 3 \\(mod 8\\)"):
        sq.build_queue(tmp_path, band="201-300", methods=("covering_qc",), primes=(13, 17))


def test_all_demoted_status_and_clean_stop(tmp_path: Path) -> None:
    jobs = [
        {"id": "j1", "method": "slow_m", "m": 201, "n": 10, "setting": "s1", "priority": 1.0},
        {"id": "j2", "method": "slow_m", "m": 202, "n": 11, "setting": "s2", "priority": 0.9},
    ]
    (tmp_path / "queue.json").write_text(json.dumps(jobs), encoding="utf-8")
    events = [
        {"event": "done", "ts": time.time() - 8000, "method": "slow_m", "m": 101, "n": 2,
         "status": "not_closed", "closed": False, "seconds": 7500.0},
    ]
    (tmp_path / "events.jsonl").write_text("\n".join(json.dumps(e) for e in events) + "\n", encoding="utf-8")

    st = sq.get_status(tmp_path, yield_window_s=7200.0)
    assert st["all_demoted"] is True
    assert st["remaining_jobs"] == 2

    res = sq.run_supervisor(tmp_path, workers=2, yield_window_s=7200.0, stop_when_all_demoted=True)
    assert res["stopped_reason"] == "all_demoted"
    assert res["completed"] == 0

