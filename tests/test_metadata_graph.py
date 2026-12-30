# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Tests for tools/build_metadata_graph.py and run_batch.py --metadata-rank."""
from __future__ import annotations

import csv
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import build_metadata_graph as mg
import run_batch


def test_build_graph_funnel_lineage_and_rank(tmp_path: Path) -> None:
    db = tmp_path / "meta.sqlite"
    summary = mg.build_graph(ROOT, db)
    assert db.exists()
    assert summary["schema_version"] == mg.SCHEMA_VERSION
    assert summary["fibers"] > 10_000
    assert summary["attempts"] > 10_000
    assert summary["qc_runs"] > 500
    assert summary["columns_audited"] > 50

    conn = sqlite3.connect(str(db))
    try:
        funnel = mg.compute_funnel(conn, top_primes=10, top_nearmiss=5)
        assert "covering_qc" in funnel["methods"]
        assert "t2_qc" in funnel["methods"]
        assert "cross_qc" in funnel["methods"]
        assert funnel["methods"]["covering_qc"]["closed"] > 0
        assert len(funnel["top_sieve_primes"]) > 0
        # Leaderboard is sorted non-increasing by closed count
        closed_counts = [p["closed"] for p in funnel["top_sieve_primes"]]
        assert closed_counts == sorted(closed_counts, reverse=True)

        lineage = mg.get_lineage_report(conn)
        assert lineage["total_columns"] == summary["columns_audited"]
        assert lineage["counts"].get("consumed_by_tools", 0) > 0
        assert lineage["counts"].get("join_key", 0) > 0

        r1 = mg.rank_open_fibers(conn, "cross_qc", band="101-200", skip_tried=True)
        r2 = mg.rank_open_fibers(conn, "cross_qc", band="101-200", skip_tried=True)
        assert r1 == r2
        assert len(r1) > 0
        keys = [(row["m"], row["n"]) for row in r1]
        assert len(keys) == len(set(keys))
        scores = [row["score"] for row in r1]
        assert scores == sorted(scores, reverse=True)
        # Uses measured qc_runs runtimes rather than flat 10.0s default
        assert any(row["est_seconds"] != 10.0 for row in r1)
        assert "pair_has_rank1" in r1[0]
        assert "best_pair_cond_digits" in r1[0]

        triage = mg.compute_triage(conn)
        assert "open_by_band" in triage
        assert "still_open_near_misses" in triage
        assert "recommended_commands" in triage
        assert len(triage["open_by_band"]) > 0

        out_csv = tmp_path / "ranked.csv"
        mg._write_mn_csv(out_csv, r1)
        with open(out_csv, newline="", encoding="utf-8") as f:
            rows = list(csv.reader(f))
        assert rows[0] == ["m", "n"]
        assert len(rows) == len(r1) + 1
    finally:
        conn.close()


def test_run_batch_metadata_rank_cmd(tmp_path: Path) -> None:
    jobs = tmp_path / "jobs.csv"
    cmd = run_batch.build_export_cmd(
        "cross_qc",
        jobs,
        band="101-200",
        skip_tried=True,
        metadata_rank=True,
    )
    assert "build_metadata_graph.py" in cmd[1]
    assert "--rank-open" in cmd
    assert "cross_qc" in cmd
    assert "--skip-tried" in cmd
    assert "--band" in cmd
    assert "101-200" in cmd
    assert "--write-csv" in cmd
    assert str(jobs) in cmd
