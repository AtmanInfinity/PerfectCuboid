# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Tests for tools/magma_qc_watcher.py."""
from __future__ import annotations

import csv
import os
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import magma_qc_watcher as mw


def test_validate_primes_rejects_non_3_mod_8() -> None:
    mw.validate_primes((11, 19, 43, 59, 67))
    with pytest.raises(ValueError, match="p == 3 \\(mod 8\\)"):
        mw.validate_primes((11, 13, 17))


def test_stale_cache_cleared_and_excluded_fibers_skipped(tmp_path: Path) -> None:
    gens_csv = tmp_path / "gens.csv"
    with gens_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["m", "n", "curve", "x", "y", "height", "route"])
        w.writerow([247, 44, "c1", "1", "2", "1.0", "magma"])
        w.writerow([247, 48, "c2", "3", "4", "1.0", "magma"])

    excl_csv = tmp_path / "already_closed.csv"
    with excl_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["m", "n", "excluded"])
        w.writerow([247, 48, "True"])

    work_dir = tmp_path / "work"
    stale_dir = work_dir / "247_44"
    stale_dir.mkdir(parents=True)
    stale_out = stale_dir / "out.csv"
    stale_out.write_text("stale\n", encoding="utf-8")

    auto_closures = tmp_path / "auto_closures.csv"
    seen = tmp_path / "seen.txt"
    health = tmp_path / "health.json"
    calls: list[tuple[int, int, int, bool]] = []

    def fake_runner(m: int, n: int, cnt: int, _cmd: list[str], out_csv: Path) -> None:
        # Stale out.csv must already have been deleted before runner executes.
        calls.append((m, n, cnt, out_csv.exists()))
        with out_csv.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["m", "n", "family", "p", "final_surv", "excluded"])
            w.writerow([m, n, "X_pm", 43, 0 if cnt >= 2 else 1, "True" if cnt >= 2 else "False"])

    res1 = mw.run_pass(
        gens_csv=gens_csv, work_dir=work_dir, auto_closures=auto_closures,
        seen_path=seen, health_path=health, exclude_csvs=(excl_csv,), runner=fake_runner,
    )
    # (247, 48) skipped because already excluded; (247, 44) tested with stale out.csv cleared.
    assert calls == [(247, 44, 1, False)]
    assert res1["tested"] == 1
    assert res1["closed"] == 0

    # Add 2nd generator to (247, 44): must re-test and close.
    with gens_csv.open("a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([247, 44, "c3", "5", "6", "1.0", "magma"])

    res2 = mw.run_pass(
        gens_csv=gens_csv, work_dir=work_dir, auto_closures=auto_closures,
        seen_path=seen, health_path=health, exclude_csvs=(excl_csv,), runner=fake_runner,
    )
    assert calls == [(247, 44, 1, False), (247, 44, 2, False)]
    assert res2["tested"] == 1
    assert res2["closed"] == 1
    assert res2["health"]["auto_closed_count"] == 1


def test_health_stall_detection(tmp_path: Path) -> None:
    magma_log = tmp_path / "magma_log.jsonl"
    magma_log.write_text("{}\n", encoding="utf-8")
    old_ts = time.time() - 600
    os.utime(magma_log, (old_ts, old_ts))

    health = mw.write_health(
        tmp_path / "health.json",
        magma_log=magma_log,
        stall_s=480.0,
        auto_closed_count=3,
        tested_count=1,
        last_event="idle",
    )
    assert health["magma_stalled"] is True
    assert health["magma_log_age_s"] >= 599.0
