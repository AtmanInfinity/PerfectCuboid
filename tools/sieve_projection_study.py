# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Five computational experiments testing whether cuboid sieves act as projections ("shadows").

Implements:
  1. Projection information loss: compare independent affine pairs on (E_uv, E_uw)
     sharing X = T^2 vs. pairs lifting jointly to the genus-5 fiber curve over F_p.
  2. Lift-level survival funnel (A-E) across bands 2-100, 101-200, and 201-300.
  3. Cross-method obstruction overlap & complementarity using tools/fiber_history.py.
  4. Empirical local/archimedean height-term comparison between closed and open fibers.
  5. Congruence-skew discovery on 101-200 tested on held-out band 201-300.

Usage:
    python3 tools/sieve_projection_study.py --out-json /tmp/sieve_projection_study.json
"""
from __future__ import annotations

import argparse
import json
import math
import sqlite3
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import build_metadata_graph as mg
import fiber_history as fh


def _legendre(a: int, p: int) -> int:
    v = pow(a % p, (p - 1) // 2, p)
    return -1 if v == p - 1 else v


def _sqrt_count(a: int, p: int) -> int:
    r = a % p
    if r == 0:
        return 1
    return 2 if _legendre(r, p) == 1 else 0


def _sqrts_mod(a: int, p: int) -> list[int]:
    r = a % p
    if r == 0:
        return [0]
    if _legendre(r, p) != 1:
        return []
    return [y for y in range(1, p) if (y * y) % p == r]


def exp1_single_fiber(u: int, v: int, w: int, p: int) -> dict[str, Any]:
    """Compare independent matched-X affine pairs on (E_uv, E_uw) vs. joint genus-5 lifts mod p.

    Models:
      E_uv: Y1^2 = X(X + U^2)(X + V^2)   (X = T^2, Y1 = T y_U y_V)
      E_uw: Y2^2 = X(X + U^2)(X + W^2)   (X = T^2, Y2 = T y_U y_W)
      C:    y_U^2 = T^2 + U^2, y_V^2 = T^2 + V^2, y_W^2 = T^2 + W^2
    """
    indep = 0
    for x in range(p):
        c1 = _sqrt_count(x * (x + u * u) * (x + v * v), p)
        c2 = _sqrt_count(x * (x + u * u) * (x + w * w), p)
        indep += c1 * c2

    joint_imgs: set[tuple[int, int, int]] = set()
    for t in range(p):
        x = (t * t) % p
        yu_list = _sqrts_mod(x + u * u, p)
        if not yu_list:
            continue
        yv_list = _sqrts_mod(x + v * v, p)
        if not yv_list:
            continue
        yw_list = _sqrts_mod(x + w * w, p)
        if not yw_list:
            continue
        for yu in yu_list:
            for yv in yv_list:
                y1 = (t * yu * yv) % p
                for yw in yw_list:
                    y2 = (t * yu * yw) % p
                    joint_imgs.add((x, y1, y2))

    joint = len(joint_imgs)
    ratio = (joint / indep) if indep else 0.0
    bits_lost = math.log2(indep / joint) if indep > 0 and joint > 0 else None
    return {
        "u": u,
        "v": v,
        "w": w,
        "p": p,
        "indep_pairs": indep,
        "common_lifts": joint,
        "retention_ratio": round(ratio, 4),
        "bits_lost": round(bits_lost, 3) if bits_lost is not None else None,
    }


def exp1_projection_loss(open_fibers: list[tuple[int, int]]) -> dict[str, Any]:
    bench_345 = exp1_single_fiber(3, 4, 5, 13)
    sample = open_fibers[:12]
    primes = (13, 17, 19, 29, 31, 41, 43)
    records: list[dict[str, Any]] = []
    for m, n in sample:
        u, v, w = m * m - n * n, 2 * m * n, m * m + n * n
        for p in primes:
            if (u * v * w) % p == 0:
                continue
            rec = exp1_single_fiber(u, v, w, p)
            rec["m"] = m
            rec["n"] = n
            records.append(rec)
    ratios = [r["retention_ratio"] for r in records if r["indep_pairs"] > 0]
    bits = [r["bits_lost"] for r in records if r["bits_lost"] is not None]
    return {
        "benchmark_3_4_5_mod_13": bench_345,
        "sample_fibers": len(sample),
        "measurements": len(records),
        "median_retention_ratio": round(statistics.median(ratios), 4) if ratios else None,
        "median_bits_lost": round(statistics.median(bits), 3) if bits else None,
        "min_retention_ratio": round(min(ratios), 4) if ratios else None,
        "max_retention_ratio": round(max(ratios), 4) if ratios else None,
    }


def exp2_lift_levels(conn: sqlite3.Connection) -> dict[str, Any]:
    """Count fibers surviving progressively richer lift levels A-E by band."""
    levels: list[tuple[str, set[str]]] = [
        ("A_single_quotient_descent", {"e3_descent", "e2_descent", "pair_descent", "isogeny_rank"}),
        ("B_plus_covering_descent", {"e3_descent", "e2_descent", "pair_descent", "isogeny_rank", "covering_census"}),
        ("C_plus_lvalues", {"e3_descent", "e2_descent", "pair_descent", "isogeny_rank", "covering_census", "lcert"}),
        ("D_plus_qc_heights", {"e3_descent", "e2_descent", "pair_descent", "isogeny_rank", "covering_census", "lcert", "covering_qc", "t2_qc", "cross_qc"}),
        ("E_plus_higher_descent_status", {"e3_descent", "e2_descent", "pair_descent", "isogeny_rank", "covering_census", "lcert", "covering_qc", "t2_qc", "cross_qc", "magma_4descent"}),
    ]
    fibers = conn.execute("SELECT m, n, band, overall FROM fibers").fetchall()
    succ_map: dict[tuple[int, int], set[str]] = defaultdict(set)
    for m, n, meth, st in conn.execute("SELECT m, n, method, status FROM fiber_status WHERE status = 'succeeded'").fetchall():
        succ_map[(m, n)].add(meth)

    out: dict[str, Any] = {}
    for band in ("2-100", "101-200", "201-300"):
        bf = [(m, n, ov) for m, n, b, ov in fibers if b == band]
        band_out: dict[str, Any] = {"total": len(bf), "currently_open": sum(1 for _, _, ov in bf if ov == "open")}
        for lname, meths in levels:
            surv = sum(1 for m, n, _ in bf if not (succ_map[(m, n)] & meths))
            band_out[lname] = surv
        out[band] = band_out
    return out


def exp3_method_overlap(repo_root: Path) -> dict[str, Any]:
    fibers, _active, generators = fh.collect_data(repo_root)
    data = fh.build_analytics(fibers, generators=generators)
    focus = {"covering_qc", "t2_qc", "cross_qc", "isogeny_rank", "covering_census"}
    uniques = {
        m: {"succeeded": d["succeeded"], "unique_closures": d["unique_closures"], "hit_rate": d["hit_rate"]}
        for m, d in data["methods"].items()
        if m in focus
    }
    edges = [
        e for e in data["edges"]
        if e["source"] in focus and e["target"] in focus
    ]
    edges.sort(key=lambda e: -e["shared_closures"])
    return {"methods": uniques, "shared_edges": edges[:12]}


def exp4_height_terms(conn: sqlite3.Connection) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for band in ("101-200", "201-300"):
        rows = conn.execute(
            "SELECT overall, v2_2mn, height_proxy, e3_conductor, best_pair_conductor, selmer_dim "
            "FROM fibers WHERE band = ?",
            (band,),
        ).fetchall()
        bstats: dict[str, Any] = {}
        for status in ("closed", "open"):
            sub = [r for r in rows if r[0] == status]
            v2s = [r[1] for r in sub if r[1] is not None]
            hps = [math.log10(max(1, r[2])) for r in sub if r[2] is not None]
            e3d = [len(str(r[3])) for r in sub if r[3]]
            p_d = [len(str(r[4])) for r in sub if r[4]]
            sds = [r[5] for r in sub if r[5] is not None]
            bstats[status] = {
                "count": len(sub),
                "med_v2_2mn": round(statistics.median(v2s), 2) if v2s else None,
                "med_log10_m2_n2": round(statistics.median(hps), 3) if hps else None,
                "med_e3_cond_digits": round(statistics.median(e3d), 1) if e3d else None,
                "med_best_pair_cond_digits": round(statistics.median(p_d), 1) if p_d else None,
                "med_selmer_dim": round(statistics.median(sds), 1) if sds else None,
            }
        out[band] = bstats
    return out


def exp5_congruence_scan(conn: sqlite3.Connection) -> dict[str, Any]:
    disc = conn.execute("SELECT m, n, overall FROM fibers WHERE band = '101-200'").fetchall()
    held = conn.execute("SELECT m, n, overall FROM fibers WHERE band = '201-300'").fetchall()
    if not disc or not held:
        return {"top_skews": []}

    d_base = sum(1 for _, _, ov in disc if ov == "open") / len(disc)
    h_base = sum(1 for _, _, ov in held if ov == "open") / len(held)
    exprs = {
        "m": lambda m, n: m,
        "n": lambda m, n: n,
        "m-n": lambda m, n: m - n,
        "m+n": lambda m, n: m + n,
    }
    findings: list[dict[str, Any]] = []
    for q in (3, 4, 5, 7, 8, 9, 11, 13, 17, 19):
        for ename, fn in exprs.items():
            d_tot: Counter[int] = Counter()
            d_op: Counter[int] = Counter()
            for m, n, ov in disc:
                r = fn(m, n) % q
                d_tot[r] += 1
                if ov == "open":
                    d_op[r] += 1
            h_tot: Counter[int] = Counter()
            h_op: Counter[int] = Counter()
            for m, n, ov in held:
                r = fn(m, n) % q
                h_tot[r] += 1
                if ov == "open":
                    h_op[r] += 1
            for r, n_d in d_tot.items():
                if n_d < 100 or h_tot[r] < 100:
                    continue
                p_d = d_op[r] / n_d
                se_d = math.sqrt(max(d_base * (1.0 - d_base) / n_d, 1e-12))
                z_d = (p_d - d_base) / se_d
                p_h = h_op[r] / h_tot[r]
                se_h = math.sqrt(max(h_base * (1.0 - h_base) / h_tot[r], 1e-12))
                z_h = (p_h - h_base) / se_h
                if abs(z_d) >= 2.5:
                    replicates = (z_d > 0 and z_h > 1.5) or (z_d < 0 and z_h < -1.5)
                    findings.append(
                        {
                            "expr": f"{ename} == {r} (mod {q})",
                            "disc_open_pct": round(100.0 * p_d, 2),
                            "disc_z": round(z_d, 2),
                            "held_open_pct": round(100.0 * p_h, 2),
                            "held_z": round(z_h, 2),
                            "replicates_held_out": replicates,
                        }
                    )
    findings.sort(key=lambda x: -abs(x["disc_z"]))
    return {
        "disc_band": "101-200",
        "disc_base_open_pct": round(100.0 * d_base, 2),
        "held_band": "201-300",
        "held_base_open_pct": round(100.0 * h_base, 2),
        "top_skews": findings[:15],
        "replicated_count": sum(1 for f in findings if f["replicates_held_out"]),
    }


def run_study(repo_root: Path, db_path: Path) -> dict[str, Any]:
    mg.build_graph(repo_root, db_path)
    conn = sqlite3.connect(str(db_path))
    try:
        open_101_200 = [
            (m, n)
            for m, n in conn.execute(
                "SELECT m, n FROM fibers WHERE band = '101-200' AND overall = 'open' ORDER BY m, n"
            ).fetchall()
        ]
        # Fall back to build_status open list if metadata graph predates a fold
        if not open_101_200:
            open_101_200 = [(151, 112), (154, 15)]
        report = {
            "exp1_projection_loss": exp1_projection_loss(open_101_200),
            "exp2_lift_levels": exp2_lift_levels(conn),
            "exp3_method_overlap": exp3_method_overlap(repo_root),
            "exp4_height_terms": exp4_height_terms(conn),
            "exp5_congruence_scan": exp5_congruence_scan(conn),
        }
    finally:
        conn.close()
    return report


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo-root", default=".")
    ap.add_argument("--db", default="/tmp/fiber_metadata_graph.sqlite")
    ap.add_argument("--out-json", default=None)
    args = ap.parse_args(argv)

    rep = run_study(Path(args.repo_root).resolve(), Path(args.db))
    text = json.dumps(rep, indent=2)
    if args.out_json:
        p = Path(args.out_json)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text + "\n", encoding="utf-8")
        print(f"wrote {p}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
