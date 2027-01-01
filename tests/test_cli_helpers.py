# SPDX-FileCopyrightText: 2026 PerfectCuboid contributors
# SPDX-License-Identifier: Apache-2.0
"""Tests for shared CLI helpers, run-control options, and flag parity across pipeline scripts."""
import argparse
import csv
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

from fiber_curves import (
    add_curve_filter_args,
    add_run_control_args,
    apply_common_filters,
    default_processes,
    read_open_fibers,
    run_control_kwargs,
    run_resumable,
    write_open_fibers,
)

ROOT = Path(__file__).resolve().parents[1]


def _slow_echo(job):
    time.sleep(0.05)
    return {"m": job[0], "n": job[1], "status": "ok"}


def _hang_echo(job):
    time.sleep(2.0)
    return {"m": job[0], "n": job[1], "status": "ok"}


@pytest.fixture(autouse=True, scope="module")
def _restore_search_seed():
    """run_resumable sets PC_SEARCH_SEED for its workers and, with one process, seeds PARI in this one;
    put both back so later test modules see PARI's start state (seed 1), as they do when run alone."""
    import cypari2

    from fiber_curves import DEFAULT_SEED, SEED_ENV
    before = os.environ.get(SEED_ENV)
    yield
    if before is None:
        os.environ.pop(SEED_ENV, None)
    else:
        os.environ[SEED_ENV] = before
    cypari2.Pari().setrand(DEFAULT_SEED)

def test_default_processes_explicit_and_auto():
    assert default_processes(3) == 3
    auto = default_processes(0)
    assert 1 <= auto <= (os.cpu_count() or 1)


def test_read_open_fibers_both_formats(tmp_path):
    mn_csv = tmp_path / "mn.csv"
    mn_csv.write_text("m,n\n5,2\n7,4\n")
    assert read_open_fibers(mn_csv) == {(5, 2), (7, 4)}

    st_csv = tmp_path / "status.csv"
    st_csv.write_text("m,n,settled_by\n5,2,e3\n7,4,\n9,2, \n")
    assert read_open_fibers(st_csv) == {(7, 4), (9, 2)}


def test_apply_common_filters_curve_filters_and_write_open(tmp_path):
    open_csv = tmp_path / "open.csv"
    assert write_open_fibers(open_csv, [(7, 4), (5, 2), (7, 4), (11, 2)]) == 3
    jobs = [(5, 2, "uv"), (5, 2, "uw"), (6, 1, "uv"), (7, 4, "uw"), (11, 2, "uv")]
    assert apply_common_filters(jobs, open_csv=open_csv, m_range=(5, 8), only_curves=["uw"]) == [
        (5, 2, "uw"), (7, 4, "uw"),
    ]
    assert apply_common_filters(jobs, open_csv=open_csv, m_range=(5, 8), exclude_curves=["uw"], limit=1) == [
        (5, 2, "uv"),
    ]


def test_run_control_kwargs():
    ap = argparse.ArgumentParser()
    add_curve_filter_args(ap)
    add_run_control_args(ap)
    args = ap.parse_args([
        "--time-budget", "2.5", "--dry-run", "--retry-failed",
        "--retries", "3", "--fail-fast", "0", "--heartbeat", "15",
        "--stall-timeout", "90", "--shard", "1/3", "--log", "run.jsonl",
        "--json-summary", "summary.json", "--json", "--seed", "42",
        "--only-curves", "uw", "e_minus",
    ])
    kw = run_control_kwargs(args)
    assert kw == {
        "time_budget": 150.0,
        "dry_run": True,
        "retry_failed": True,
        "retries": 3,
        "fail_fast": 0,
        "heartbeat": 15,
        "stall_timeout": 90,
        "shard": (1, 3),
        "log": "run.jsonl",
        "json_summary": "summary.json",
        "json_output": True,
        "seed": 42,
    }
    assert args.only_curves == ["uw", "e_minus"]


def test_parse_args_with_config_toml_and_json(tmp_path):
    from fiber_curves import parse_args_with_config

    ap = argparse.ArgumentParser()
    add_run_control_args(ap)
    toml_p = tmp_path / "preset.toml"
    toml_p.write_text('seed = 7\nshard = "0/2"\ntime-budget = 12.5\n')
    parsed = parse_args_with_config(ap, ["--config", str(toml_p), "--seed", "99"])
    assert parsed.seed == 99  # CLI overrides config
    assert parsed.shard == "0/2"
    assert parsed.time_budget == 12.5

    ap2 = argparse.ArgumentParser()
    add_run_control_args(ap2)
    json_p = tmp_path / "preset.json"
    json_p.write_text('{"seed": 11, "json-output": true}')
    parsed2 = parse_args_with_config(ap2, ["--config", str(json_p)])
    assert parsed2.seed == 11 and parsed2.json_output is True


def test_run_resumable_dry_run_retry_failed_time_budget_and_stall(tmp_path, capsys):
    import json

    out = tmp_path / "out.csv"
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["m", "n", "status"])
        w.writeheader()
        w.writerow({"m": 5, "n": 2, "status": "ok"})
        w.writerow({"m": 7, "n": 4, "status": "timeout"})

    jobs = [(5, 2), (7, 4), (9, 2)]
    run_resumable(jobs, ("m", "n"), _slow_echo, str(out), ["m", "n", "status"], dry_run=True)
    assert "2 done, 1 to do" in capsys.readouterr().out

    run_resumable(
        jobs, ("m", "n"), _slow_echo, str(out), ["m", "n", "status"],
        dry_run=True, json_output=True, seed=13,
    )
    dj = json.loads(capsys.readouterr().out)
    assert dj["dry_run"] is True and dj["todo"] == 1 and dj["seed"] == 13

    run_resumable(
        jobs, ("m", "n"), _slow_echo, str(out), ["m", "n", "status"],
        dry_run=True, retry_failed=True,
    )
    assert "1 failed to retry" in capsys.readouterr().out

    run_resumable(
        jobs, ("m", "n"), _slow_echo, str(out), ["m", "n", "status"],
        processes=1, retry_failed=True, time_budget=0.0,
    )
    with open(out, newline="") as f:
        rows = list(csv.DictReader(f))
    assert rows == [{"m": "5", "n": "2", "status": "ok"}]

    out2 = tmp_path / "stall.csv"
    run_resumable(
        [(5, 2)], ("m", "n"), _hang_echo, str(out2), ["m", "n", "status"],
        processes=1, stall_timeout=0.15, fail_fast=0,
        on_timeout=lambda j, o: {"m": j[0], "n": j[1], "status": o},
    )
    with open(out2, newline="") as f:
        rows2 = list(csv.DictReader(f))
    assert rows2 == [{"m": "5", "n": "2", "status": "timeout"}]

    out3 = tmp_path / "shard.csv"
    log3 = tmp_path / "custom.jsonl"
    sum3 = tmp_path / "summary.json"
    run_resumable(
        [(5, 2), (7, 4), (9, 2), (11, 2)], ("m", "n"), _slow_echo, str(out3),
        ["m", "n", "status"], processes=1, shard=(1, 2), log=str(log3),
        json_summary=str(sum3), seed=42,
    )
    with open(out3, newline="") as f:
        rows3 = list(csv.DictReader(f))
    assert {(int(r["m"]), int(r["n"])) for r in rows3} == {(7, 4), (11, 2)}
    assert log3.exists()
    summary = json.loads(sum3.read_text())
    assert summary["jobs"] == 2 and summary["shard"] == [1, 2] and summary["counts"]["ok"] == 2
    assert summary["seed"] == 42 and summary["interrupted"] is False


def test_pipeline_scripts_help_flags():
    ctrl = (
        "--time-budget", "--dry-run", "--retry-failed", "--m-range", "--limit",
        "--retries", "--fail-fast", "--heartbeat", "--stall-timeout",
        "--shard", "--log", "--json-summary", "--json", "--seed", "--config",
    )
    cfilt = ("--only-curves", "--exclude-curves")
    expected = {
        "isogeny_rank.py": (
            "--processes", "--deadline", "--skip-settled", "--open",
            "--write-open", "--write-settled", *cfilt, *ctrl,
        ),
        "pair_census.py": ("--processes", "--deadline", "--open", *ctrl),
        "e2_census.py": ("--processes", "--deadline", "--open", *ctrl),
        "covering_census.py": (
            "--processes", "--deadline", "--open",
            "--write-open", "--write-settled", *ctrl,
        ),
        "pair_lvalues.py": (
            "--processes", "--deadline", "--skip-settled", "--cheapest-first",
            "--max-conductor", "--open", "--prescreen", "--memory-gb", *cfilt, *ctrl,
        ),
        "e3_lvalues.py": ("--processes", "--deadline", "--max-conductor", "--open", "--prescreen", *ctrl),
        "lcert_census.py": (
            "--processes", "--deadline", "--skip-settled", "--cheapest-first",
            "--max-terms", "--plan", "--apgen-workers", "--open",
            "--prescreen", "--memory-gb", *cfilt, *ctrl,
        ),
        "parity_triage.py": ("--processes", "--deadline", "--prescreen", *cfilt, *ctrl),
        "magma_descent.py": ("--processes", "--deadline", *cfilt, *ctrl),
        "covering_qc_proved.py": ("--processes", "--deadline", "--skip-settled", "--memory-gb", *ctrl),
        "covering_qc_localsets.py": ("--processes", "--from-csv", "--limit"),
        "cross_qc.py": ("--processes", "--deadline", "--open", "--memory-gb", *ctrl),
        "open_invariants.py": ("--processes", "--deadline", "--open", *cfilt, *ctrl),
        "generator_search.py": ("--threads", "--open", "--time-budget"),
    }
    env = dict(os.environ, PYTHONPATH=str(ROOT / "src"))
    for script, flags in expected.items():
        res = subprocess.run(
            [sys.executable, str(ROOT / "src" / script), "--help"],
            env=env, capture_output=True, text=True, check=True,
        )
        for flag in flags:
            assert flag in res.stdout, f"{script} missing {flag}"
