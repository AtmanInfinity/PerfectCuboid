"""The shared job runner: skipping, the weight budget and stopping after repeated failures."""
import csv
import time
from pathlib import Path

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


def test_empty_output_file_gets_a_header(tmp_path):
    """A run killed before its first row can leave an empty CSV; the next run must still write the
    header (Cycle 18: lcert_c18_e2b_m101_150.csv was written without one)."""
    out = tmp_path / "out.csv"
    out.write_text("")
    run_resumable([(1,), (2,)], ("k",), square, str(out), FIELDS)
    assert out.read_text().splitlines()[0] == "k,v"
    assert {r["k"] for r in rows(out)} == {"1", "2"}


def test_a_torn_last_line_is_removed_and_the_job_redone(tmp_path):
    """A row cut off by a crash (no final newline) must not count as done."""
    out = tmp_path / "out.csv"
    out.write_text("k,v\n1,1\n2,")                    # the row for job 2 was cut off
    run_resumable([(1,), (2,), (3,)], ["k"], square, str(out), FIELDS, processes=1, fail_fast=0)
    assert out.read_text().splitlines() == ["k,v", "1,1", "2,4", "3,9"]
    log = (tmp_path / "out.csv.log.jsonl").read_text()
    assert '"repair"' in log and '"code"' in log


def test_a_second_writer_is_refused(tmp_path):
    import fcntl
    out = tmp_path / "out.csv"
    with open(str(out) + ".lock", "w") as held:
        fcntl.flock(held, fcntl.LOCK_EX)
        with pytest.raises(SystemExit, match="another run"):
            run_resumable([(1,)], ["k"], square, str(out), FIELDS, processes=1)


def seeded(job):
    from fiber_curves import search_seed
    return {"k": job[0], "v": search_seed()}


def test_seed_reaches_workers_and_is_reused_on_resume(tmp_path, monkeypatch):
    import json

    from fiber_curves import SEED_ENV, logged_seed
    monkeypatch.delenv(SEED_ENV, raising=False)
    out = str(tmp_path / "out.csv")
    run_resumable([(i,) for i in range(2)], ("k",), seeded, out, FIELDS, processes=2, seed=3)
    assert {r["v"] for r in rows(out)} == {"3"}
    assert logged_seed(out + ".log.jsonl") == 3
    monkeypatch.delenv(SEED_ENV, raising=False)
    run_resumable([(i,) for i in range(4)], ("k",), seeded, out, FIELDS, processes=2)   # no --seed: reuse 3
    assert {r["v"] for r in rows(out)} == {"3"}
    starts = [json.loads(line) for line in Path(out + ".log.jsonl").read_text().splitlines() if '"start"' in line]
    assert [s["seed"] for s in starts] == [3, 3]


def test_default_seed_is_one_and_a_change_is_logged(tmp_path, monkeypatch):
    from fiber_curves import SEED_ENV
    monkeypatch.delenv(SEED_ENV, raising=False)
    out = str(tmp_path / "out.csv")
    run_resumable([(0,)], ("k",), seeded, out, FIELDS)
    assert rows(out)[0]["v"] == "1"
    run_resumable([(0,), (1,)], ("k",), seeded, out, FIELDS, seed=5)
    assert rows(out)[1]["v"] == "5"
    assert '"seed_change"' in Path(out + ".log.jsonl").read_text()
