# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Tests for tools/shared_queue.py."""
from __future__ import annotations

import json
import os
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



def _one_job(tmp_path: Path, method: str = "h_qc", m: int = 151, n: int = 112) -> dict:
    job = {"id": "jx", "method": method, "m": m, "n": n, "setting": "p=19", "priority": 1.0,
           "family": "X_pm", "p": 11}
    (tmp_path / "queue.json").write_text(json.dumps([job]), encoding="utf-8")
    return job


def test_stale_claim_taken_over_is_not_released_by_old_worker(tmp_path: Path) -> None:
    """A worker whose stale claim was taken over must not remove the new worker's claim."""
    _one_job(tmp_path)
    old = sq.claim_next_job(tmp_path, "core-0", stale_claim_s=14400.0)
    assert old is not None
    claim = tmp_path / "claims" / "jx.claim"
    stale = time.time() - 20000
    os.utime(claim, (stale, stale))                       # the old claim goes stale
    new = sq.claim_next_job(tmp_path, "core-0", stale_claim_s=14400.0)   # same worker id, new claim
    assert new is not None and new["_claim"] != old["_claim"]
    sq.mark_job_done(tmp_path, "core-0", old, status="not_closed", closed=False, seconds=1.0)
    assert claim.is_file() and claim.read_text(encoding="utf-8").split()[-1] == new["_claim"]
    assert not (tmp_path / "claims" / "done" / "jx").exists()
    ev = [json.loads(x) for x in (tmp_path / "events.jsonl").read_text(encoding="utf-8").splitlines()]
    assert ev[-1]["event"] == "done" and ev[-1]["claim_lost"] is True
    sq.mark_job_done(tmp_path, "core-0", new, status="not_closed", closed=False, seconds=1.0)
    assert not claim.exists() and (tmp_path / "claims" / "done" / "jx").is_file()


def test_failed_command_does_not_accept_a_stale_out_csv(tmp_path: Path, monkeypatch) -> None:
    """An out.csv left by an earlier run is removed, and a failed command is an error, not a closure."""
    job = _one_job(tmp_path)
    work = tmp_path / "work" / "jx"
    work.mkdir(parents=True)
    # An old successful row, for another fiber, left in the job's work folder.
    (work / "out.csv").write_text("m,n,p,excluded,final_surv\n299,50,19,True,0\n", encoding="utf-8")

    class Done:
        returncode = 1
    monkeypatch.setattr(sq.subprocess, "run", lambda *a, **k: Done())
    status, closed, _, note = sq._execute_job(tmp_path, job, generators_csv=None, deadline=5, nice=0)
    assert (status, closed) == ("error", False) and note == "exit 1"
    assert not (work / "out.csv").exists()
    assert not (tmp_path / "closures_h_qc.csv").exists()


def test_rows_for_another_fiber_are_ignored(tmp_path: Path, monkeypatch) -> None:
    """Even after a clean exit, only rows about the job's own fiber can close it."""
    job = _one_job(tmp_path)
    work = tmp_path / "work" / "jx"

    class Done:
        returncode = 0

    def fake_run(*a, **k):
        (work / "out.csv").write_text("m,n,p,excluded,final_surv\n299,50,19,True,0\n", encoding="utf-8")
        return Done()
    monkeypatch.setattr(sq.subprocess, "run", fake_run)
    status, closed, _, _ = sq._execute_job(tmp_path, job, generators_csv=None, deadline=5, nice=0)
    assert (status, closed) == ("not_closed", False)

    def fake_run_mine(*a, **k):
        (work / "out.csv").write_text("m,n,p,excluded,final_surv\n151,112,19,True,0\n", encoding="utf-8")
        return Done()
    monkeypatch.setattr(sq.subprocess, "run", fake_run_mine)
    status, closed, _, _ = sq._execute_job(tmp_path, job, generators_csv=None, deadline=5, nice=0)
    assert (status, closed) == ("ok", True)
