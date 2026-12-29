# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Derived fiber metadata graph, funnel analyzer, scheduler, and dogfooding audit.

Builds a normalized SQLite graph (never committed to git) by joining:
  - Per-fiber status and attempt history from ``tools/fiber_history.py``
  - Rich per-run QC telemetry (``t2_qc_*.csv``, ``cross_qc_*.csv``,
    ``covering_qc_*.csv``, ``covering_qc_proved_*.csv``)
  - Curve/fiber invariants (``e3_*.csv``, ``e2_census_*.csv``, ``pair_census_*.csv``,
    ``covering_*.csv``, ``generators_*.csv``, ``parity_triage_*.csv``,
    ``open_invariants_*.csv``, ``rootnumbers_open_*.csv``, ``magma_descent_*.csv``)
  - Bipartite edges ``(qc_run, sieve_prime)`` for primes used in QC sieves
  - Column-lineage dogfooding audit across ``src/`` and ``tools/``

Supports three main workflows:
  --funnel         QC survival funnel, near-miss retry queue, and sieve-prime leaderboard
  --rank-open M    Rank open fibers by empirical expected closures / second for method M
  --audit-unused   Report census CSV columns that are never consumed by pipeline tools

Usage:
    python3 tools/build_metadata_graph.py --funnel --audit-unused
    python3 tools/build_metadata_graph.py --rank-open cross_qc --band 101-200 \\
        --skip-tried --write-csv /tmp/cross_qc_ranked.csv
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import math
import os
import re
import sqlite3
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import fiber_history as fh

SCHEMA_VERSION = "1.0"
DEFAULT_DB = "/tmp/fiber_metadata_graph.sqlite"

QC_METHOD_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"^cross_qc_.*\.csv$"), "cross_qc"),
    (re.compile(r"^t2_qc_.*\.csv$"), "t2_qc"),
    (re.compile(r"^covering_qc_proved_.*\.csv$"), "covering_qc"),
    (re.compile(r"^covering_qc_.*\.csv$"), "covering_qc"),
]

# Columns treated as join keys rather than telemetry features in the dogfooding audit.
KEY_COLUMNS = {"m", "n", "pair", "curve", "family", "mode", "label"}


def _to_int(val: str | None) -> int | None:
    if val is None:
        return None
    s = str(val).strip()
    if not s:
        return None
    try:
        return int(s)
    except ValueError:
        try:
            f = float(s)
            return int(f) if math.isfinite(f) and f.is_integer() else None
        except ValueError:
            return None


def _to_float(val: str | None) -> float | None:
    if val is None:
        return None
    s = str(val).strip()
    if not s:
        return None
    try:
        f = float(s)
        return f if math.isfinite(f) else None
    except ValueError:
        return None


def _to_bool_int(val: str | None) -> int:
    if val is None:
        return 0
    return 1 if str(val).strip().lower() in ("true", "1", "yes") else 0


def _v2(x: int) -> int:
    if x <= 0:
        return 0
    return (x & -x).bit_length() - 1


def _classify_qc_csv(name: str) -> str | None:
    for pat, method in QC_METHOD_PATTERNS:
        if pat.match(name):
            return method
    return None


def _parse_sieve_primes(raw: str | None) -> list[int]:
    if not raw:
        return []
    out: list[int] = []
    for tok in re.split(r"[\s,;]+", raw.strip()):
        if tok.isdigit():
            out.append(int(tok))
    return out


def _height_bucket(m: int, n: int) -> str:
    h = m * m + n * n
    if h < 10_000:
        return "h<1e4"
    if h < 25_000:
        return "1e4<=h<2.5e4"
    if h < 50_000:
        return "2.5e4<=h<5e4"
    if h < 100_000:
        return "5e4<=h<1e5"
    return "h>=1e5"


def _v2_bucket(m: int, n: int) -> str:
    v = _v2(2 * m * n)
    if v <= 2:
        return "v2<=2"
    if v <= 4:
        return "v2=3..4"
    if v <= 6:
        return "v2=5..6"
    return "v2>=7"


def _selmer_bucket(dim: int | None) -> str:
    if dim is None:
        return "selmer:unk"
    if dim <= 2:
        return "selmer<=2"
    if dim <= 4:
        return "selmer=3..4"
    return "selmer>=5"


def _init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE meta (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );

        CREATE TABLE fibers (
            m INTEGER NOT NULL,
            n INTEGER NOT NULL,
            band TEXT NOT NULL,
            overall TEXT NOT NULL,
            num_proofs INTEGER NOT NULL,
            v2_2mn INTEGER NOT NULL,
            height_proxy INTEGER NOT NULL,
            e3_conductor TEXT,
            e3_torsion TEXT,
            e3_rank_lower INTEGER,
            e3_rank_upper INTEGER,
            selmer_dim INTEGER,
            covering_survivors INTEGER,
            other_classes INTEGER,
            has_generator INTEGER NOT NULL DEFAULT 0,
            min_gen_height REAL,
            best_pair_conductor TEXT,
            pair_has_rank1 INTEGER NOT NULL DEFAULT 0,
            e2_min_conductor TEXT,
            rootno_pos_count INTEGER,
            PRIMARY KEY (m, n)
        );

        CREATE TABLE fiber_status (
            m INTEGER NOT NULL,
            n INTEGER NOT NULL,
            method TEXT NOT NULL,
            status TEXT NOT NULL,
            PRIMARY KEY (m, n, method)
        );

        CREATE TABLE attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            m INTEGER NOT NULL,
            n INTEGER NOT NULL,
            method TEXT NOT NULL,
            status TEXT NOT NULL,
            reason TEXT,
            seconds REAL,
            source_file TEXT,
            commit_date TEXT
        );

        CREATE TABLE qc_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            m INTEGER NOT NULL,
            n INTEGER NOT NULL,
            method TEXT NOT NULL,
            source_file TEXT NOT NULL,
            target_label TEXT,
            mode TEXT,
            p INTEGER,
            prec INTEGER,
            terms INTEGER,
            sat_B INTEGER,
            effort INTEGER,
            targets INTEGER,
            raw_roots INTEGER,
            init_surv INTEGER,
            final_M1 INTEGER,
            final_M2 INTEGER,
            final_surv INTEGER,
            sieve_prime_count INTEGER NOT NULL DEFAULT 0,
            seconds REAL,
            excluded INTEGER NOT NULL DEFAULT 0,
            note TEXT
        );

        CREATE TABLE edges_sieve_prime (
            run_id INTEGER NOT NULL,
            prime INTEGER NOT NULL,
            excluded INTEGER NOT NULL,
            FOREIGN KEY (run_id) REFERENCES qc_runs(id)
        );

        CREATE TABLE curve_invariants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            m INTEGER NOT NULL,
            n INTEGER NOT NULL,
            source_kind TEXT NOT NULL,
            source_file TEXT NOT NULL,
            curve TEXT,
            conductor TEXT,
            torsion TEXT,
            rank_lower INTEGER,
            rank_upper INTEGER,
            root_number INTEGER,
            extra_json TEXT
        );

        CREATE TABLE edges_column_lineage (
            column_name TEXT PRIMARY KEY,
            csv_file_count INTEGER NOT NULL,
            sample_files TEXT NOT NULL,
            src_hits INTEGER NOT NULL,
            tools_hits INTEGER NOT NULL,
            status TEXT NOT NULL
        );

        CREATE INDEX idx_attempts_mn_method ON attempts(m, n, method);
        CREATE INDEX idx_qc_runs_method ON qc_runs(method, excluded);
        CREATE INDEX idx_qc_runs_mn ON qc_runs(m, n);
        CREATE INDEX idx_sieve_prime ON edges_sieve_prime(prime, excluded);
        CREATE INDEX idx_fiber_status_method ON fiber_status(method, status);
        """
    )


def _scan_invariants(census_dir: Path, conn: sqlite3.Connection) -> dict[tuple[int, int], dict[str, Any]]:
    """Populate curve_invariants and return per-fiber summary features."""
    fiber_feats: dict[tuple[int, int], dict[str, Any]] = defaultdict(dict)
    inv_rows: list[tuple[Any, ...]] = []

    for path_str in sorted(glob.glob(str(census_dir / "*.csv"))):
        name = os.path.basename(path_str)
        if name.startswith(("e3_", "fiber_census_", "excluded_fibers_")):
            kind = "e3"
        elif name.startswith("e2_census_"):
            kind = "e2"
        elif name.startswith("pair_census_"):
            kind = "pair"
        elif name.startswith(("covering_m", "covering_etr_")):
            kind = "covering"
        elif name.startswith("generators_"):
            kind = "generator"
        elif name.startswith("parity_triage_"):
            kind = "parity_triage"
        elif name.startswith("open_invariants_"):
            kind = "open_invariants"
        elif name.startswith("rootnumbers_open_"):
            kind = "rootnumbers"
        elif name.startswith("magma_descent_"):
            kind = "magma_descent"
        else:
            continue

        with open(path_str, newline="", errors="replace") as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames or "m" not in reader.fieldnames or "n" not in reader.fieldnames:
                continue
            for row in reader:
                m = _to_int(row.get("m"))
                n = _to_int(row.get("n"))
                if m is None or n is None:
                    continue
                mn = (m, n)
                feat = fiber_feats[mn]
                if kind == "e3":
                    cond = _to_int(row.get("conductor"))
                    cond_s = str(cond) if cond is not None else None
                    tors = (row.get("torsion") or "").strip() or None
                    rl = _to_int(row.get("rank_lower"))
                    ru = _to_int(row.get("rank_upper"))
                    if cond_s is not None:
                        feat.setdefault("e3_conductor", cond_s)
                    if tors:
                        feat.setdefault("e3_torsion", tors)
                    if rl is not None:
                        feat.setdefault("e3_rank_lower", rl)
                    if ru is not None:
                        feat.setdefault("e3_rank_upper", ru)
                    inv_rows.append((m, n, kind, name, "E3", cond_s, tors, rl, ru, None, None))
                elif kind == "pair":
                    conds = [c for c in (_to_int(row.get(k)) for k in ("uv_conductor", "uw_conductor", "vw_conductor")) if c is not None]
                    best_s: str | None = None
                    if conds:
                        best = min(conds)
                        best_s = str(best)
                        if "best_pair_conductor" not in feat or best < int(feat["best_pair_conductor"]):
                            feat["best_pair_conductor"] = best_s
                    has_r1 = any(
                        _to_int(row.get(f"{p}_rank_upper")) == 1
                        for p in ("uv", "uw", "vw")
                    )
                    if has_r1:
                        feat["pair_has_rank1"] = 1
                    extra = {k: row[k] for k in ("flag_extra_torsion", "excluded_by") if row.get(k)}
                    inv_rows.append((m, n, kind, name, "pairs", best_s, None, None, None, None, json.dumps(extra) if extra else None))
                elif kind == "e2":
                    e2c = [c for c in (_to_int(row.get(k)) for k in ("e2a_conductor", "e2b_conductor")) if c is not None]
                    if e2c:
                        best2 = min(e2c)
                        if "e2_min_conductor" not in feat or best2 < int(feat["e2_min_conductor"]):
                            feat["e2_min_conductor"] = str(best2)
                    extra = {
                        k: row[k]
                        for k in ("e2a_torsion", "e2b_torsion", "e2a_square_torsion_x", "excluded_by")
                        if row.get(k)
                    }
                    inv_rows.append((m, n, kind, name, "E2", str(min(e2c)) if e2c else None, None, None, None, None, json.dumps(extra) if extra else None))
                elif kind == "rootnumbers":
                    rns = [_to_int(row.get(k)) for k in ("uv_rootno", "uw_rootno", "vw_rootno", "e2b_rootno")]
                    rns = [x for x in rns if x is not None]
                    if rns:
                        feat["rootno_pos_count"] = sum(1 for x in rns if x == 1)
                    inv_rows.append((m, n, kind, name, "rootnumbers", None, None, None, None, feat.get("rootno_pos_count"), None))
                elif kind == "covering":
                    sd = _to_int(row.get("selmer_dim"))
                    surv = _to_int(row.get("survivors"))
                    oc = _to_int(row.get("other_classes"))
                    if sd is not None:
                        feat["selmer_dim"] = sd
                    if surv is not None:
                        feat["covering_survivors"] = surv
                    if oc is not None:
                        feat["other_classes"] = oc
                    inv_rows.append((m, n, kind, name, "covering", None, None, None, None, None, json.dumps({"selmer_dim": sd, "survivors": surv, "other_classes": oc})))
                elif kind == "generator":
                    feat["has_generator"] = 1
                    h = _to_float(row.get("height"))
                    if h is not None and ("min_gen_height" not in feat or h < feat["min_gen_height"]):
                        feat["min_gen_height"] = h
                    inv_rows.append((m, n, kind, name, row.get("curve"), None, None, None, None, None, json.dumps({"height": h, "route": row.get("route")})))
                else:
                    cond = _to_int(row.get("conductor"))
                    cond_s = str(cond) if cond is not None else None
                    tors = (row.get("torsion") or "").strip() or None
                    rl = _to_int(row.get("rank_lower"))
                    ru = _to_int(row.get("rank_upper"))
                    rn = _to_int(row.get("root_number"))
                    inv_rows.append((m, n, kind, name, row.get("curve"), cond_s, tors, rl, ru, rn, None))

    conn.executemany(
        """
        INSERT INTO curve_invariants
        (m, n, source_kind, source_file, curve, conductor, torsion, rank_lower, rank_upper, root_number, extra_json)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        inv_rows,
    )
    return fiber_feats


def _scan_qc_runs(census_dir: Path, conn: sqlite3.Connection) -> int:
    count = 0
    for path_str in sorted(glob.glob(str(census_dir / "*.csv"))):
        name = os.path.basename(path_str)
        method = _classify_qc_csv(name)
        if not method:
            continue
        with open(path_str, newline="", errors="replace") as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames or "m" not in reader.fieldnames or "n" not in reader.fieldnames:
                continue
            for row in reader:
                m = _to_int(row.get("m"))
                n = _to_int(row.get("n"))
                if m is None or n is None:
                    continue
                target_label = (row.get("pair") or row.get("family") or "").strip() or None
                mode = (row.get("mode") or "").strip() or None
                targets = _to_int(row.get("targets"))
                if targets is None:
                    ta = _to_int(row.get("targets_A"))
                    tb = _to_int(row.get("targets_B"))
                    if ta is not None or tb is not None:
                        targets = (ta or 0) + (tb or 0)
                init_surv = _to_int(row.get("init_surv"))
                if init_surv is None:
                    init_surv = _to_int(row.get("candidates"))
                final_m1 = _to_int(row.get("final_M1"))
                if final_m1 is None:
                    final_m1 = _to_int(row.get("M1"))
                final_m2 = _to_int(row.get("final_M2"))
                if final_m2 is None:
                    final_m2 = _to_int(row.get("M2"))
                sieve_primes = _parse_sieve_primes(row.get("sieve_primes"))
                excl = _to_bool_int(row.get("excluded"))
                cur = conn.execute(
                    """
                    INSERT INTO qc_runs
                    (m, n, method, source_file, target_label, mode, p, prec, terms, sat_B, effort,
                     targets, raw_roots, init_surv, final_M1, final_M2, final_surv,
                     sieve_prime_count, seconds, excluded, note)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        m,
                        n,
                        method,
                        name,
                        target_label,
                        mode,
                        _to_int(row.get("p")),
                        _to_int(row.get("prec")),
                        _to_int(row.get("terms")),
                        _to_int(row.get("sat_B")),
                        _to_int(row.get("effort")),
                        targets,
                        _to_int(row.get("raw_roots")),
                        init_surv,
                        final_m1,
                        final_m2,
                        _to_int(row.get("final_surv")),
                        len(sieve_primes),
                        _to_float(row.get("seconds")),
                        excl,
                        (row.get("note") or "").strip() or None,
                    ),
                )
                run_id = cur.lastrowid
                if sieve_primes:
                    conn.executemany(
                        "INSERT INTO edges_sieve_prime (run_id, prime, excluded) VALUES (?, ?, ?)",
                        [(run_id, pr, excl) for pr in set(sieve_primes)],
                    )
                count += 1
    return count


def _audit_column_lineage(repo_root: Path, census_dir: Path, conn: sqlite3.Connection) -> list[dict[str, Any]]:
    col_files: dict[str, set[str]] = defaultdict(set)
    for path_str in sorted(glob.glob(str(census_dir / "*.csv"))):
        name = os.path.basename(path_str)
        with open(path_str, newline="", errors="replace") as f:
            hdr = next(csv.reader(f), [])
        for col in hdr:
            col = col.strip()
            if col:
                col_files[col].add(name)

    def _read_corpus(subdir: str, exclude: set[str] | None = None) -> str:
        chunks: list[str] = []
        base = repo_root / subdir
        if not base.is_dir():
            return ""
        for p in sorted(base.rglob("*.py")):
            if exclude and p.name in exclude:
                continue
            try:
                chunks.append(p.read_text(encoding="utf-8", errors="ignore"))
            except OSError:
                continue
        return "\n".join(chunks)

    src_text = _read_corpus("src")
    # Exclude this tool itself so the audit reports genuine downstream consumption.
    tools_text = _read_corpus("tools", exclude={"build_metadata_graph.py"})

    rows: list[dict[str, Any]] = []
    db_rows: list[tuple[Any, ...]] = []
    for col, files in sorted(col_files.items()):
        pat = re.compile(rf"['\"]{re.escape(col)}['\"]")
        src_hits = len(pat.findall(src_text))
        tools_hits = len(pat.findall(tools_text))
        if col in KEY_COLUMNS:
            status = "join_key"
        elif tools_hits > 0:
            status = "consumed_by_tools"
        elif src_hits > 0:
            status = "src_only"
        else:
            status = "unused_outside_csv"
        sample = ", ".join(sorted(files)[:3])
        db_rows.append((col, len(files), sample, src_hits, tools_hits, status))
        rows.append(
            {
                "column": col,
                "csv_files": len(files),
                "sample_files": sorted(files)[:3],
                "src_hits": src_hits,
                "tools_hits": tools_hits,
                "status": status,
            }
        )

    conn.executemany(
        """
        INSERT INTO edges_column_lineage
        (column_name, csv_file_count, sample_files, src_hits, tools_hits, status)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        db_rows,
    )
    return rows


def build_graph(repo_root: Path, db_path: Path) -> dict[str, Any]:
    """Build the SQLite metadata graph from scratch and return high-level counts."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()

    census_dir = repo_root / "data" / "census"
    fibers, active, generators = fh.collect_data(repo_root)
    fh_data = fh.build_analytics(fibers, generators=generators)

    conn = sqlite3.connect(str(db_path))
    try:
        _init_schema(conn)
        fiber_feats = _scan_invariants(census_dir, conn)

        fiber_rows: list[tuple[Any, ...]] = []
        status_rows: list[tuple[Any, ...]] = []
        attempt_rows: list[tuple[Any, ...]] = []

        for fr in fh_data["fibers"]:
            m, n = int(fr["m"]), int(fr["n"])
            feat = fiber_feats.get((m, n), {})
            fiber_rows.append(
                (
                    m,
                    n,
                    fr["band"],
                    fr["overall"],
                    int(fr.get("num_proofs", 0)),
                    _v2(2 * m * n),
                    m * m + n * n,
                    feat.get("e3_conductor"),
                    feat.get("e3_torsion"),
                    feat.get("e3_rank_lower"),
                    feat.get("e3_rank_upper"),
                    feat.get("selmer_dim"),
                    feat.get("covering_survivors"),
                    feat.get("other_classes"),
                    int(feat.get("has_generator", 0)),
                    feat.get("min_gen_height"),
                    feat.get("best_pair_conductor"),
                    int(feat.get("pair_has_rank1", 0)),
                    feat.get("e2_min_conductor"),
                    feat.get("rootno_pos_count"),
                )
            )
            for meth, st in fr["status"].items():
                status_rows.append((m, n, meth, st))
            for meth, att_list in fr.get("attempts", {}).items():
                for att in att_list:
                    attempt_rows.append(
                        (
                            m,
                            n,
                            meth,
                            att.get("status", ""),
                            att.get("reason", ""),
                            _to_float(att.get("seconds")),
                            att.get("source", ""),
                            att.get("date", ""),
                        )
                    )

        conn.executemany(
            """
            INSERT INTO fibers
            (m, n, band, overall, num_proofs, v2_2mn, height_proxy, e3_conductor, e3_torsion,
             e3_rank_lower, e3_rank_upper, selmer_dim, covering_survivors, other_classes,
             has_generator, min_gen_height, best_pair_conductor, pair_has_rank1,
             e2_min_conductor, rootno_pos_count)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            fiber_rows,
        )
        conn.executemany(
            "INSERT INTO fiber_status (m, n, method, status) VALUES (?, ?, ?, ?)",
            status_rows,
        )
        conn.executemany(
            """
            INSERT INTO attempts (m, n, method, status, reason, seconds, source_file, commit_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            attempt_rows,
        )

        qc_count = _scan_qc_runs(census_dir, conn)
        lineage = _audit_column_lineage(repo_root, census_dir, conn)

        meta = {
            "schema_version": SCHEMA_VERSION,
            "sources": str(len(active)),
            "fibers": str(len(fiber_rows)),
            "attempts": str(len(attempt_rows)),
            "qc_runs": str(qc_count),
            "columns_audited": str(len(lineage)),
        }
        conn.executemany("INSERT INTO meta (key, value) VALUES (?, ?)", list(meta.items()))
        conn.commit()
    finally:
        conn.close()

    return {
        "schema_version": SCHEMA_VERSION,
        "db_path": str(db_path),
        "sources": len(active),
        "fibers": len(fiber_rows),
        "attempts": len(attempt_rows),
        "qc_runs": qc_count,
        "columns_audited": len(lineage),
    }


def compute_funnel(conn: sqlite3.Connection, top_primes: int = 15, top_nearmiss: int = 15) -> dict[str, Any]:
    by_method: dict[str, Any] = {}
    methods = [r[0] for r in conn.execute("SELECT DISTINCT method FROM qc_runs ORDER BY method")]
    for meth in methods:
        rows = conn.execute(
            "SELECT m, n, excluded, final_surv, init_surv, seconds, note, source_file "
            "FROM qc_runs WHERE method = ?",
            (meth,),
        ).fetchall()
        total = len(rows)
        closed = sum(1 for r in rows if r[2] == 1)
        timeouts = sum(1 for r in rows if (r[6] or "").lower() == "timeout")
        near = [
            {"m": r[0], "n": r[1], "final_surv": r[3], "seconds": r[5], "source_file": r[7]}
            for r in rows
            if r[2] == 0 and r[3] is not None and 0 < r[3] <= 20
        ]
        near.sort(key=lambda x: (x["final_surv"], x["m"], x["n"]))
        secs = sorted(r[5] for r in rows if r[5] is not None and r[5] >= 0)
        init_s = sorted(r[4] for r in rows if r[4] is not None and r[4] >= 0)
        by_method[meth] = {
            "runs": total,
            "closed": closed,
            "closure_rate": round(closed / total, 4) if total else 0.0,
            "timeouts": timeouts,
            "near_misses_le_20": len(near),
            "median_seconds": round(statistics.median(secs), 2) if secs else None,
            "p90_seconds": round(secs[int(0.9 * (len(secs) - 1))], 2) if secs else None,
            "median_init_surv": int(statistics.median(init_s)) if init_s else None,
            "top_near_misses": near[:top_nearmiss],
        }

    prime_rows = conn.execute(
        """
        SELECT prime, COUNT(*) AS uses, SUM(excluded) AS closed
        FROM edges_sieve_prime
        GROUP BY prime
        ORDER BY closed DESC, uses DESC, prime ASC
        LIMIT ?
        """,
        (top_primes,),
    ).fetchall()
    sieve_primes = [
        {
            "prime": p,
            "uses": u,
            "closed": c,
            "closure_rate": round(c / u, 4) if u else 0.0,
        }
        for p, u, c in prime_rows
    ]
    return {"methods": by_method, "top_sieve_primes": sieve_primes}


def rank_open_fibers(
    conn: sqlite3.Connection,
    method: str,
    *,
    band: str | None = None,
    skip_tried: bool = False,
) -> list[dict[str, Any]]:
    """Rank open fibers by empirical expected closures per second for ``method``."""
    qc_sec_rows = conn.execute(
        "SELECT m, n, seconds FROM qc_runs WHERE method = ? AND seconds IS NOT NULL AND seconds > 0",
        (method,),
    ).fetchall()
    qc_sec_map: dict[tuple[int, int], float] = {}
    qc_sec_all: list[float] = []
    for qm, qn, qsec in qc_sec_rows:
        qc_sec_all.append(qsec)
        qc_sec_map[(qm, qn)] = min(qc_sec_map[(qm, qn)], qsec) if (qm, qn) in qc_sec_map else qsec

    hist_rows = conn.execute(
        """
        SELECT f.m, f.n, f.band, f.selmer_dim, a.status, a.seconds
        FROM attempts a
        JOIN fibers f ON f.m = a.m AND f.n = a.n
        WHERE a.method = ?
        """,
        (method,),
    ).fetchall()

    # Global prior with Laplace smoothing (1 success, 2 trials)
    g_succ = sum(1 for r in hist_rows if r[4] == "succeeded")
    g_tot = len(hist_rows)
    g_rate = (g_succ + 1.0) / (g_tot + 2.0)
    g_secs = [
        r[5] if (r[5] is not None and r[5] > 0) else qc_sec_map.get((r[0], r[1]))
        for r in hist_rows
    ]
    g_secs = [s for s in g_secs if s is not None and s > 0] or qc_sec_all
    g_med_sec = statistics.median(g_secs) if g_secs else 10.0

    buckets: dict[tuple[str, str, str], list[tuple[int, float | None]]] = defaultdict(list)
    v2_buckets: dict[str, list[tuple[int, float | None]]] = defaultdict(list)
    for m, n, _b, sd, st, sec in hist_rows:
        eff_sec = sec if (sec is not None and sec > 0) else qc_sec_map.get((m, n))
        item = (1 if st == "succeeded" else 0, eff_sec)
        kb = (_v2_bucket(m, n), _height_bucket(m, n), _selmer_bucket(sd))
        buckets[kb].append(item)
        v2_buckets[_v2_bucket(m, n)].append(item)

    query = """
        SELECT f.m, f.n, f.band, f.v2_2mn, f.height_proxy, f.selmer_dim,
               f.pair_has_rank1, f.best_pair_conductor, f.rootno_pos_count, s.status
        FROM fibers f
        JOIN fiber_status s ON s.m = f.m AND s.n = f.n
        WHERE f.overall = 'open' AND s.method = ?
    """
    params: list[Any] = [method]
    if band:
        query += " AND f.band = ?"
        params.append(band)
    if skip_tried:
        query += " AND s.status = 'not_tried'"

    ranked: list[dict[str, Any]] = []
    for m, n, b, v2v, hp, sd, has_r1, bpc, rn_pos, st in conn.execute(query, params).fetchall():
        kb = (_v2_bucket(m, n), _height_bucket(m, n), _selmer_bucket(sd))
        obs = buckets.get(kb) or []
        if len(obs) >= 5:
            succ = sum(x[0] for x in obs)
            p_close = (succ + 2.0 * g_rate) / (len(obs) + 2.0)
            secs = [x[1] for x in obs if x[1] is not None]
            est_sec = statistics.median(secs) if secs else g_med_sec
            basis = f"bucket({kb[0]},{kb[1]},{kb[2]};n={len(obs)})"
        else:
            vobs = v2_buckets.get(_v2_bucket(m, n)) or []
            if len(vobs) >= 5:
                succ = sum(x[0] for x in vobs)
                p_close = (succ + 2.0 * g_rate) / (len(vobs) + 2.0)
                secs = [x[1] for x in vobs if x[1] is not None]
                est_sec = statistics.median(secs) if secs else g_med_sec
                basis = f"v2({kb[0]};n={len(vobs)})"
            else:
                p_close = g_rate
                est_sec = g_med_sec
                basis = f"global(n={g_tot})"
        cond_digits = len(bpc) if bpc else 999
        score = p_close / max(est_sec, 0.1)
        ranked.append(
            {
                "m": m,
                "n": n,
                "band": b,
                "status": st,
                "p_close": round(p_close, 4),
                "est_seconds": round(est_sec, 2),
                "score": round(score, 6),
                "pair_has_rank1": int(has_r1 or 0),
                "best_pair_cond_digits": cond_digits if bpc else None,
                "rootno_pos_count": rn_pos,
                "v2_2mn": v2v,
                "height_proxy": hp,
                "basis": basis,
            }
        )
    ranked.sort(
        key=lambda r: (
            -r["score"],
            -r["pair_has_rank1"],
            r["best_pair_cond_digits"] if r["best_pair_cond_digits"] is not None else 999,
            r["v2_2mn"],
            r["height_proxy"],
            r["m"],
            r["n"],
        )
    )
    return ranked


def compute_triage(conn: sqlite3.Connection) -> dict[str, Any]:
    """Summarize open backlog, still-open near-misses, prime-cost caps, and next commands."""
    open_by_band = [
        {"band": b, "open": c}
        for b, c in conn.execute(
            "SELECT band, COUNT(*) FROM fibers WHERE overall = 'open' GROUP BY band ORDER BY band"
        ).fetchall()
    ]
    near_misses = [
        {
            "method": r[0],
            "m": r[1],
            "n": r[2],
            "band": r[3],
            "target_label": r[4],
            "p": r[5],
            "final_surv": r[6],
            "seconds": r[7],
        }
        for r in conn.execute(
            """
            SELECT q.method, q.m, q.n, f.band, q.target_label, q.p, q.final_surv, q.seconds
            FROM qc_runs q JOIN fibers f ON f.m = q.m AND f.n = q.n
            WHERE q.excluded = 0 AND q.final_surv > 0 AND q.final_surv <= 20 AND f.overall = 'open'
            ORDER BY q.final_surv, q.method, q.m, q.n
            """
        ).fetchall()
    ]
    untried: dict[str, dict[str, int]] = defaultdict(dict)
    for meth, b, c in conn.execute(
        """
        SELECT s.method, f.band, COUNT(*)
        FROM fibers f JOIN fiber_status s ON s.m = f.m AND s.n = f.n
        WHERE f.overall = 'open' AND s.status = 'not_tried'
        GROUP BY s.method, f.band
        ORDER BY s.method, f.band
        """
    ).fetchall():
        untried[meth][b] = c

    slow_primes = [
        {"method": m, "p": p, "runs": runs, "closed": cl, "avg_seconds": avg_s}
        for m, p, runs, cl, avg_s in conn.execute(
            """
            SELECT method, p, COUNT(*) runs, SUM(excluded) closed, ROUND(AVG(seconds), 2) avg_s
            FROM qc_runs
            WHERE p IS NOT NULL AND p >= 59 AND seconds IS NOT NULL
            GROUP BY method, p
            HAVING COUNT(*) >= 5
            ORDER BY avg_s DESC
            """
        ).fetchall()
    ]
    commands = [
        f"python3 tools/run_batch.py {meth} data/census/{meth}_ranked_{b.replace('-', '_')}.csv "
        f"--band {b} --metadata-rank --deadline 30"
        for meth in ("covering_qc", "e3_descent", "cross_qc")
        for b, cnt in sorted(untried.get(meth, {}).items())
        if cnt > 0
    ]
    return {
        "open_by_band": open_by_band,
        "still_open_near_misses": near_misses,
        "untried_open": dict(untried),
        "slow_primes_ge_59": slow_primes,
        "recommended_commands": commands,
    }


def get_lineage_report(conn: sqlite3.Connection) -> dict[str, Any]:
    rows = conn.execute(
        "SELECT column_name, csv_file_count, sample_files, src_hits, tools_hits, status "
        "FROM edges_column_lineage ORDER BY status, csv_file_count DESC, column_name"
    ).fetchall()
    counts = Counter(r[5] for r in rows)
    items = [
        {
            "column": r[0],
            "csv_files": r[1],
            "sample_files": r[2],
            "src_hits": r[3],
            "tools_hits": r[4],
            "status": r[5],
        }
        for r in rows
    ]
    return {
        "counts": dict(sorted(counts.items())),
        "total_columns": len(items),
        "unused_outside_csv": [x for x in items if x["status"] == "unused_outside_csv"],
        "src_only": [x for x in items if x["status"] == "src_only"],
    }


def _write_mn_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["m", "n"])
        for r in rows:
            w.writerow([r["m"], r["n"]])


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo-root", default=".", help="repository root (default: .)")
    ap.add_argument("--db", default=DEFAULT_DB, help=f"output SQLite path (default: {DEFAULT_DB})")
    ap.add_argument("--funnel", action="store_true", help="print QC survival funnel and sieve-prime leaderboard")
    ap.add_argument("--rank-open", metavar="METHOD", help="rank open fibers for METHOD by expected closures/sec")
    ap.add_argument("--band", default=None, help="restrict --rank-open to one band (e.g. 101-200)")
    ap.add_argument("--skip-tried", action="store_true", help="with --rank-open, keep only not_tried fibers")
    ap.add_argument("--top", type=int, default=20, help="number of top rows to display (default: 20)")
    ap.add_argument("--write-csv", default=None, help="with --rank-open, write ranked (m,n) CSV to PATH")
    ap.add_argument("--audit-unused", action="store_true", help="report census CSV columns unused by tools/src")
    ap.add_argument("--triage", action="store_true", help="print open backlog, near-misses, slow primes, and next commands")
    ap.add_argument("--out-json", default=None, help="write JSON report to PATH")
    ap.add_argument("--json", action="store_true", help="emit JSON report to stdout")
    ap.add_argument("--quiet", action="store_true", help="suppress human-readable stdout")
    args = ap.parse_args(argv)

    repo_root = Path(args.repo_root).resolve()
    db_path = Path(args.db)
    summary = build_graph(repo_root, db_path)

    report: dict[str, Any] = {"graph": summary}
    conn = sqlite3.connect(str(db_path))
    try:
        if args.funnel:
            report["funnel"] = compute_funnel(conn)
        if args.rank_open:
            if args.rank_open not in fh.METHODS:
                raise ValueError(f"unknown method {args.rank_open!r}; choose from {fh.METHODS}")
            ranked = rank_open_fibers(conn, args.rank_open, band=args.band, skip_tried=args.skip_tried)
            report["rank_open"] = {
                "method": args.rank_open,
                "band": args.band,
                "skip_tried": args.skip_tried,
                "count": len(ranked),
                "top": ranked[: args.top],
            }
            if args.write_csv:
                _write_mn_csv(Path(args.write_csv), ranked)
                report["rank_open"]["csv_path"] = args.write_csv
        if args.audit_unused:
            report["lineage"] = get_lineage_report(conn)
        if args.triage:
            report["triage"] = compute_triage(conn)
    finally:
        conn.close()

    if args.out_json:
        p = Path(args.out_json)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    if args.json:
        print(json.dumps(report, indent=2))
        return 0
    if args.quiet:
        return 0

    print(
        f"Metadata graph: {summary['fibers']:,} fibers, {summary['attempts']:,} attempts, "
        f"{summary['qc_runs']:,} QC runs, {summary['columns_audited']} columns -> {summary['db_path']}"
    )
    if "funnel" in report:
        print("\nQC Survival Funnel:")
        for meth, d in report["funnel"]["methods"].items():
            print(
                f"  {meth:12s}: runs={d['runs']:4d} closed={d['closed']:4d} ({100*d['closure_rate']:5.1f}%) "
                f"near<=20={d['near_misses_le_20']:3d} timeouts={d['timeouts']:3d} "
                f"med_s={d['median_seconds']} p90_s={d['p90_seconds']}"
            )
        print("\nTop sieve primes (by closed runs):")
        for sp in report["funnel"]["top_sieve_primes"][:10]:
            print(f"  p={sp['prime']:5d}: closed={sp['closed']:4d}/{sp['uses']:4d} ({100*sp['closure_rate']:5.1f}%)")
    if "rank_open" in report:
        ro = report["rank_open"]
        print(f"\nRanked open fibers for {ro['method']} (band={ro['band'] or 'all'}, skip_tried={ro['skip_tried']}): {ro['count']}")
        for r in ro["top"][: args.top]:
            print(
                f"  ({r['m']:3d}, {r['n']:3d}) [{r['band']:7s}] score={r['score']:.5f} "
                f"p={r['p_close']:.3f} est={r['est_seconds']:6.2f}s r1={r['pair_has_rank1']} {r['basis']}"
            )
        if ro.get("csv_path"):
            print(f"Wrote ranked jobs CSV: {ro['csv_path']}")
    if "lineage" in report:
        lin = report["lineage"]
        print(f"\nColumn lineage audit ({lin['total_columns']} distinct CSV columns): {lin['counts']}")
        print(f"  src_only ({len(lin['src_only'])}): {', '.join(x['column'] for x in lin['src_only'][:20])}")
        print(f"  unused_outside_csv ({len(lin['unused_outside_csv'])}): {', '.join(x['column'] for x in lin['unused_outside_csv'][:20])}")
    if "triage" in report:
        tr = report["triage"]
        print(f"\nTriage open by band: {tr['open_by_band']}")
        print(f"Still-open near-misses (<=20): {len(tr['still_open_near_misses'])}")
        for sp in tr["slow_primes_ge_59"]:
            print(f"  slow prime: {sp['method']} p={sp['p']} {sp['closed']}/{sp['runs']} avg={sp['avg_seconds']}s")
        for cmd in tr["recommended_commands"]:
            print(f"  next: {cmd}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
