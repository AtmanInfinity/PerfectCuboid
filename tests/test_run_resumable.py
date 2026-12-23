"""The shared job runner: skipping, the weight budget and stopping after repeated failures."""
import csv
import time

import pytest

from fiber_curves import run_resumable

FIELDS = ["k", "v"]


def square(job):
    return {"k": job[0], "v": job[0] ** 2}


def broken(job):
    raise RuntimeError("setup is broken")


def slow(job):
    time.sleep(0.3)
    return {"k": job[0], "v": time.time()}


def rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def test_skip_drops_jobs_without_rows(tmp_path):
    out = str(tmp_path / "out.csv")
    run_resumable([(i,) for i in range(6)], ("k",), square, out, FIELDS, processes=2,
                  skip=lambda j: "odd" if j[0] % 2 else None)
    assert sorted(int(r["k"]) for r in rows(out)) == [0, 2, 4]
    run_resumable([(i,) for i in range(6)], ("k",), square, out, FIELDS, processes=2)   # resumes the rest
    assert sorted(int(r["k"]) for r in rows(out)) == list(range(6))


def test_weight_budget_runs_heavy_jobs_one_at_a_time(tmp_path):
    out = str(tmp_path / "out.csv")
    t0 = time.time()
    run_resumable([(i,) for i in range(4)], ("k",), slow, out, FIELDS, processes=4,
                  weight=lambda j: 3.0, capacity=4.0)
    assert time.time() - t0 > 4 * 0.3            # never two at once: each weighs 3, the budget is 4
    assert len(rows(out)) == 4


def test_stops_after_failures_in_a_row(tmp_path):
    out = str(tmp_path / "out.csv")
    with pytest.raises(SystemExit, match="in a row"):
        run_resumable([(i,) for i in range(30)], ("k",), broken, out, FIELDS, processes=2,
                      fail_fast=0, max_failures_in_a_row=4)


def test_census_refuses_a_second_run(tmp_path, monkeypatch):
    import lcert_census
    monkeypatch.setenv("TMPDIR", str(tmp_path))
    first = lcert_census.hold_machine_lock()
    with pytest.raises(SystemExit, match="another census run"):
        lcert_census.hold_machine_lock()
    first.close()
    lcert_census.hold_machine_lock().close()
