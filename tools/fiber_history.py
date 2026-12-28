# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Adaptive fiber-by-method history matrix and relationship graph across all bands.

Auto-discovers every per-method CSV in data/census/ and data/lvalues/, joins all
attempts per master-tuple fiber (m, n), records status (succeeded / failed /
timeout / error / withdrawn / not_tried), failure reason, runtime, detail, source
file, and commit date, and computes:
  - Per-band closure breakdown (unconditional, conditional-only, open)
  - Per-method scorecard (hit rate, timeout rate, runtime, unique closures)
  - Method × failure-reason breakdown
  - Method overlap / complementarity graph (nodes = methods, edges = shared closures)
  - Ranked next-untried-method recommendations for open and conditional-only fibers

Usage:
    python3 tools/fiber_history.py \\
        --out-json PATH --out-csv PATH --out-html PATH [--band 2-100] [--limit-html 0]
"""
from __future__ import annotations

import argparse
import csv
import glob
import html
import json
import os
import re
import statistics
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

METHODS = [
    "e3_descent",
    "e2_descent",
    "pair_descent",
    "isogeny_rank",
    "covering_census",
    "covering_qc",
    "t2_qc",
    "cross_qc",
    "h_qc",
    "theta4",
    "lcert",
    "magma_4descent",
]

METHOD_LABELS = {
    "e3_descent": "E₃ 2-descent",
    "e2_descent": "E₂ₐ/E₂ᵦ 2-descent",
    "pair_descent": "Pair 2-descent",
    "isogeny_rank": "Isogeny rank-0",
    "covering_census": "Covering census",
    "covering_qc": "Covering QC (proved)",
    "t2_qc": "T² QC + MW sieve",
    "cross_qc": "CrossQC / DualT2QC",
    "h_qc": "QC on H (E₂ₐ × E₂ᵦ)",
    "theta4": "Fisher Θ₄ rank 0",
    "lcert": "Certified L(E,1)≠0",
    "magma_4descent": "Magma 4-descent (cond.)",
}

METHOD_COLORS = {
    "e3_descent": "#4f46e5",
    "e2_descent": "#0891b2",
    "pair_descent": "#0d9488",
    "isogeny_rank": "#2563eb",
    "covering_census": "#7c3aed",
    "covering_qc": "#16a34a",
    "t2_qc": "#ca8a04",
    "cross_qc": "#ea580c",
    "h_qc": "#b45309",
    "theta4": "#0f766e",
    "lcert": "#db2777",
    "magma_4descent": "#9333ea",
}

SKIP_RE = re.compile(
    r"(^not_reproved|^open_fibers|^excluded_fibers|validation_lmfdb|^lcert_prescreen|"
    r"lvalues_ambiguous|lvalues_rank0|pair_lvalues|rootnumbers_open|parity_triage|"
    r"open_invariants|open_rank_effort3|magma_rank0_pointsearch|magma_isogenous_check|"
    r"e2b_isogeny_check|e3_rank0_.*pari_check|pari_free_2selmer)"
)


def band_of(m: int) -> str:
    if m <= 100:
        return "2-100"
    lo = ((m - 1) // 100) * 100 + 1
    return f"{lo}-{lo + 99}"


def band_sort_key(b: str) -> int:
    return int(b.split("-")[0])


def git_dates(files: list[str], repo_root: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for fp in files:
        rel = os.path.relpath(fp, repo_root)
        try:
            r = subprocess.run(
                ["git", "log", "-1", "--format=%cs", "--", rel],
                check=False,
                cwd=repo_root,
                capture_output=True,
                text=True,
                timeout=5,
            )
            dt = r.stdout.strip()
            if dt:
                out[fp] = dt
                continue
        except (OSError, subprocess.SubprocessError):
            out[fp] = ""
        try:
            import datetime as _dt
            out[fp] = _dt.datetime.fromtimestamp(os.path.getmtime(fp), tz=_dt.UTC).strftime("%Y-%m-%d")
        except OSError:
            out[fp] = ""
    return out


# Rows not counted as closures, listed as tried: the cycle-27 (e_minus, e2b) run behind (32, 15), which
# no code in src/ reproduces, and its cycle-30 rerun with src/cross_qc.py, whose root counts are not
# proved complete (truncated series; see tools/build_status.py).
UNREPRODUCED_SOURCES = {"cross_qc_e2b_c27_32_15_m2_100.csv", "cross_qc_e2b_c30_32_15_m2_100.csv"}


def classify_file(path: str) -> tuple[str | None, bool]:
    """Return (method_name, is_withdrawn) or (None, False) to skip."""
    name = os.path.basename(path)
    if SKIP_RE.search(name):
        return None, False
    if name.startswith("fiber_census_"):
        return "e3_descent", False
    if name.startswith("e2_census_"):
        return "e2_descent", False
    if name.startswith("pair_census_"):
        return "pair_descent", False
    if name.startswith("isogeny_rank_"):
        return "isogeny_rank", False
    if name.startswith("covering_qc_proved_"):
        return "covering_qc", False
    if name.startswith("covering_qc_"):
        return "covering_qc", True  # withdrawn in R-019
    if "lcert" in name and name.endswith(".csv"):
        return "lcert", False
    if name.startswith("covering_"):
        return "covering_census", False
    if name.startswith("cross_qc_"):
        return "cross_qc", False
    if name.startswith("t2_qc_"):
        return "t2_qc", False
    if name.startswith("h_qc_"):
        return "h_qc", False
    if name.startswith("fisher_theta4_") and name.endswith(".csv"):
        return "theta4", False
    if name.startswith("magma_descent_"):
        return "magma_4descent", False
    return None, False


def _f(v: str | None) -> float | None:
    if v is None or v == "":
        return None
    try:
        return float(v)
    except ValueError:
        return None


def _b(v: str | None) -> bool:
    return (v or "").strip().lower() in ("true", "1", "yes")


def parse_row(method: str, withdrawn: bool, r: dict[str, str], src: str, date: str):
    """Return (m, n, attempt_dict) or None if row is invalid."""
    try:
        m, n = int(r["m"]), int(r["n"])
    except (KeyError, TypeError, ValueError):
        return None
    sec = _f(r.get("seconds") or r.get("magma_seconds"))
    status = "failed"
    reason = ""
    detail = ""

    if method == "e3_descent":
        hi = r.get("rank_upper", "")
        lo = r.get("rank_lower", "")
        if hi == "0":
            status, reason = "succeeded", "rank0"
        elif lo not in ("", "0"):
            status, reason = "failed", f"rank>={lo}"
        else:
            status, reason = "failed", f"rank_{lo}..{hi}"
        detail = f"rk={lo}..{hi}"

    elif method == "e2_descent":
        ea = r.get("e2a_rank_upper", "")
        eb = r.get("e2b_rank_upper", "")
        if ea == "0" or eb == "0":
            status = "succeeded"
            which = "e2a" if ea == "0" else "e2b"
            reason = f"{which}_rank0"
        else:
            status = "failed"
            reason = f"e2a<={ea},e2b<={eb}"
        detail = f"e2a={r.get('e2a_rank_lower','')}..{ea} e2b={r.get('e2b_rank_lower','')}..{eb}"

    elif method == "pair_descent":
        hits = [c for c in ("uv", "uw", "vw") if r.get(f"{c}_rank_upper") == "0"]
        if hits:
            status, reason = "succeeded", f"{hits[0]}_rank0"
        else:
            status, reason = "failed", "no_rank0_pair"
        detail = " ".join(f"{c}={r.get(f'{c}_rank_lower','')}..{r.get(f'{c}_rank_upper','')}" for c in ("uv", "uw", "vw"))

    elif method == "isogeny_rank":
        if _b(r.get("rank0")):
            status, reason = "succeeded", "iso_rank0"
        else:
            status, reason = "failed", "iso_not_rank0"
        detail = f"{r.get('curve','')} [{r.get('upper_bounds','')}]"

    elif method == "covering_census":
        if src == "covering_m101_150.csv" and _b(r.get("e_tr_rank0")) and not (
            _b(r.get("e_plus_rank0")) or _b(r.get("e_minus_rank0"))
        ):
            status, reason = "withdrawn", "legacy_etr_withdrawn"
        elif _b(r.get("excluded")):
            status, reason = "succeeded", "covering_excluded"
        else:
            oc = r.get("other_classes", "")
            reason = "other_classes=0" if oc == "0" else f"other_classes={oc or '?'}"
            status = "failed"
        detail = f"selmer={r.get('selmer_dim','')} surv={r.get('survivors','')} other={r.get('other_classes','')}"

    elif method == "covering_qc":
        note = (r.get("note") or "").strip()
        if withdrawn:
            status = "withdrawn"
            reason = "r019_withdrawn" if _b(r.get("excluded")) else (note or "withdrawn_not_excl")
        elif _b(r.get("excluded")):
            status, reason = "succeeded", "excluded"
        elif "timeout" in note.lower():
            status, reason = "timeout", "timeout"
        elif "error" in note.lower() or "fail" in note.lower():
            status, reason = "error", note[:40]
        else:
            status, reason = "failed", note[:40] if note else (f"surv={r.get('final_surv','?')}")
        detail = f"{r.get('family','')} p={r.get('p','')} surv={r.get('final_surv','')}"

    elif method in ("t2_qc", "cross_qc"):
        note = (r.get("note") or "").strip()
        if src in UNREPRODUCED_SOURCES:
            status, reason = "withdrawn", "no_producing_code"
        elif _b(r.get("excluded")):
            status = "succeeded"
            reason = note if note else "excluded"
        elif note == "timeout":
            status, reason = "timeout", "timeout"
        elif note.startswith(("error", "fail")):
            status, reason = "error", note[:40]
        elif note:
            status, reason = "failed", note[:40]
        else:
            fs = r.get("final_surv", "")
            status, reason = "failed", f"surv={fs}" if fs not in ("", "-1") else "inconclusive"
        mode = r.get("mode", "")
        detail = f"{mode + ' ' if mode else ''}{r.get('pair','')} p={r.get('p','')} surv={r.get('final_surv','')}".strip()

    elif method == "lcert":
        if src == "covering_lcert_m101_150.csv" and (r.get("curve") or "").strip() == "e_tr":
            status, reason = "withdrawn", "legacy_etr_withdrawn"
        else:
            cert = r.get("certified")
            # Support schemas where certification is explicit or inferred from proved_rank0 / nonzero bound
            is_cert = _b(cert) if cert is not None else _b(r.get("proved_rank0"))
            if cert is None and not is_cert and r.get("abs_L_lower") not in (None, "", "0"):
                try:
                    is_cert = float(r["abs_L_lower"]) > 0
                except ValueError:
                    pass
            if is_cert:
                status, reason = "succeeded", "certified_L_ne_0"
            else:
                status, reason = "failed", (r.get("note") or "not_certified")[:40]
        detail = f"{r.get('curve','')} terms={r.get('terms','')}"

    elif method == "h_qc":
        note = (r.get("note") or "").strip()
        if _b(r.get("excluded")):
            status, reason = "succeeded", "excluded"
        else:
            status, reason = ("timeout", "timeout") if "timeout" in note.lower() else ("failed", note[:40] or f"surv={r.get('final_surv', '?')}")
        detail = f"p={r.get('p', '')} surv={r.get('final_surv', '')}"

    elif method == "theta4":
        ok = (r.get("status") == "ok" and r.get("theta4") == "1" and r.get("rank_bound") == "0"
              and r.get("torsion") == r.get("required_torsion"))
        status, reason = ("succeeded", "rank0_theta4") if ok else ("failed", (r.get("status") or "")[:40])
        detail = f"{r.get('curve', '')} places={r.get('places', '')}"

    elif method == "magma_4descent":
        st = (r.get("status") or "").strip().lower()
        rb = (r.get("rank_bound") or "").strip()
        if st != "ok" and st != "":
            status = "timeout" if "timeout" in st else "error"
            reason = st[:40]
        elif rb == "0":
            status, reason = "succeeded", "rank0_conditional"
        else:
            status, reason = "failed", f"rb={rb or '?'}"
        detail = f"{r.get('curve','')} bounds=[{r.get('bounds','')}]"

    rec = {
        "m_name": method,
        "status": status,
        "reason": reason,
        "detail": detail,
        "sec": round(sec, 2) if sec is not None else None,
        "src": src,
        "date": date,
    }
    return m, n, rec


def collect_data(repo_root: Path):
    paths = sorted(glob.glob(str(repo_root / "data/census/*.csv"))) + sorted(
        glob.glob(str(repo_root / "data/lvalues/*.csv"))
    )
    active: list[tuple[str, str, bool]] = []
    for p in paths:
        meth, wd = classify_file(p)
        if meth:
            active.append((p, meth, wd))
    dates = git_dates([p for p, _, _ in active], repo_root)

    # fibers[(m, n)][method] = list of attempt dicts
    fibers: dict[tuple[int, int], dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for path, meth, wd in active:
        src = os.path.basename(path)
        dt = dates.get(path, "")
        try:
            with open(path, newline="") as f:
                for row in csv.DictReader(f):
                    parsed = parse_row(meth, wd, row, src, dt)
                    if parsed is None:
                        continue
                    m, n, rec = parsed
                    fibers[(m, n)][meth].append(rec)
        except (OSError, csv.Error, ValueError, KeyError) as exc:
            print(f"warning: skipping {src}: {exc}")

    # Also ingest fiber_census_*.json (e.g., fiber_census_m2_100.json, fiber_census_m101_150.json)
    json_paths = sorted(glob.glob(str(repo_root / "data/census/fiber_census_*.json")))
    j_dates = git_dates(json_paths, repo_root)
    for jp in json_paths:
        src = os.path.basename(jp)
        dt = j_dates.get(jp, "")
        try:
            obj = json.loads(Path(jp).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            print(f"warning: skipping {src}: {exc}")
            continue
        if not isinstance(obj, dict):
            continue
        for k, vals in obj.items():
            try:
                m_str, n_str = k.split(",")
                m, n = int(m_str), int(n_str)
                tors, lo, hi = vals[0], vals[1], vals[2]
            except (ValueError, TypeError, IndexError):
                continue
            status = "succeeded" if hi == 0 else "failed"
            reason = "rank0" if hi == 0 else (f"rank>={lo}" if lo not in (0, None) else f"rank_{lo}..{hi}")
            fibers[(m, n)]["e3_descent"].append({
                "m_name": "e3_descent",
                "status": status,
                "reason": reason,
                "detail": f"tors={tors} rk={lo}..{hi}",
                "sec": None,
                "src": src,
                "date": dt,
            })

    # Attach exact run timestamps / retry counts from *.log.jsonl sidecars where present
    log_meta: dict[tuple[int, int, str], dict] = {}
    for lp in sorted(glob.glob(str(repo_root / "data/census/*.csv.log.jsonl"))):
        src_csv = os.path.basename(lp).removesuffix(".log.jsonl")
        try:
            with open(lp, encoding="utf-8") as f:
                for line in f:
                    if '"event": "job"' not in line and '"event":"job"' not in line:
                        continue
                    try:
                        ev = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    job = ev.get("job")
                    if not isinstance(job, list) or len(job) < 2:
                        continue
                    try:
                        jm, jn = int(job[0]), int(job[1])
                    except (TypeError, ValueError):
                        continue
                    key = (jm, jn, src_csv)
                    prev = log_meta.get(key)
                    retries = (prev["retries"] + 1) if prev else 0
                    log_meta[key] = {"t": ev.get("t", ""), "retries": retries, "outcome": ev.get("outcome", "")}
        except OSError:
            continue
    for (m, n), by_m in fibers.items():
        for atts in by_m.values():
            for a in atts:
                lm = log_meta.get((m, n, a["src"]))
                if lm:
                    if lm["t"]:
                        a["ts"] = lm["t"]
                        if not a["date"]:
                            a["date"] = lm["t"][:10]
                    if lm["retries"]:
                        a["retries"] = lm["retries"]

    # Attach generator provenance from generators_*.csv (informational, not an exclusion method)
    gen_paths = sorted(glob.glob(str(repo_root / "data/census/generators_*.csv")))
    g_dates = git_dates(gen_paths, repo_root)
    generators: dict[tuple[int, int], list[dict]] = defaultdict(list)
    for gp in gen_paths:
        src = os.path.basename(gp)
        dt = g_dates.get(gp, "")
        try:
            with open(gp, newline="") as f:
                for r in csv.DictReader(f):
                    try:
                        m, n = int(r["m"]), int(r["n"])
                    except (KeyError, TypeError, ValueError):
                        continue
                    generators[(m, n)].append({
                        "curve": (r.get("curve") or "")[:48],
                        "height": _f(r.get("height")),
                        "route": (r.get("route") or "")[:80],
                        "src": src,
                        "date": dt,
                    })
        except (OSError, csv.Error):
            continue

    return fibers, active + [(p, "e3_descent", False) for p in json_paths], generators


def best_status(attempts: list[dict]) -> str:
    if not attempts:
        return "not_tried"
    st = {a["status"] for a in attempts}
    if "succeeded" in st:
        return "succeeded"
    if "failed" in st:
        return "failed"
    if "timeout" in st:
        return "timeout"
    if "error" in st:
        return "error"
    if "withdrawn" in st:
        return "withdrawn"
    return "not_tried"


def _v2(x: int) -> int:
    if x == 0:
        return 0
    k = 0
    x = abs(x)
    while x % 2 == 0:
        x //= 2
        k += 1
    return k


def build_analytics(
    fibers: dict[tuple[int, int], dict[str, list[dict]]],
    generators: dict[tuple[int, int], list[dict]] | None = None,
):
    generators = generators or {}
    # Sort methods by overall hit rate later for recommendation
    method_stats = {
        meth: {
            "tried": 0, "succeeded": 0, "failed": 0, "timeout": 0, "error": 0, "withdrawn": 0,
            "unique_closures": 0, "seconds": [], "reasons": Counter(),
        }
        for meth in METHODS
    }
    feat_v2v: dict[int, dict] = defaultdict(lambda: {"total": 0, "open": 0, "timeouts": 0, "reasons": Counter()})
    feat_mpn8: dict[int, dict] = defaultdict(lambda: {"total": 0, "open": 0, "timeouts": 0, "reasons": Counter()})
    band_stats: dict[str, dict] = {}
    pair_overlap = Counter()  # (m1, m2) both succeeded
    pair_complement = Counter()  # m1 succeeded, m2 failed/timeout
    fiber_rows = []

    for (m, n), by_m in sorted(fibers.items()):
        band = band_of(m)
        bs = band_stats.setdefault(band, {
            "total": 0, "closed_uncond": 0, "closed_cond": 0, "open": 0, "multi_proof": 0,
            "tried_sum": 0,
        })
        bs["total"] += 1

        st_map: dict[str, str] = {}
        winners_uncond: list[str] = []
        winners_all: list[str] = []
        tried_count = 0

        for meth in METHODS:
            atts = by_m.get(meth, [])
            st = best_status(atts)
            st_map[meth] = st
            ms = method_stats[meth]
            if st != "not_tried":
                tried_count += 1
                ms["tried"] += 1
                ms[st] += 1
                for a in atts:
                    if a["sec"] is not None:
                        ms["seconds"].append(a["sec"])
                    if a["status"] != "succeeded" and a["reason"]:
                        ms["reasons"][a["reason"]] += 1
            if st == "succeeded":
                winners_all.append(meth)
                if meth != "magma_4descent":
                    winners_uncond.append(meth)

        if len(winners_uncond) == 1:
            method_stats[winners_uncond[0]]["unique_closures"] += 1
        elif len(winners_all) == 1 and not winners_uncond:
            method_stats[winners_all[0]]["unique_closures"] += 1

        if winners_uncond:
            overall = "closed"
            bs["closed_uncond"] += 1
        elif winners_all:
            overall = "conditional"
            bs["closed_cond"] += 1
        else:
            overall = "open"
            bs["open"] += 1

        if len(winners_uncond) >= 2:
            bs["multi_proof"] += 1
        bs["tried_sum"] += tried_count

        for i in range(len(winners_all)):
            for j in range(i + 1, len(winners_all)):
                pair_overlap[(winners_all[i], winners_all[j])] += 1
        for w in winners_all:
            for meth in METHODS:
                if meth != w and st_map[meth] in ("failed", "timeout", "error"):
                    pair_complement[(w, meth)] += 1

        # Feature-conditioned failure tracking (v2(V) and (m+n) mod 8)
        v2v = _v2(2 * m * n)
        mpn8 = (m + n) % 8
        for bucket in (feat_v2v[v2v], feat_mpn8[mpn8]):
            bucket["total"] += 1
            if overall == "open":
                bucket["open"] += 1
            for meth in METHODS:
                if st_map[meth] == "timeout":
                    bucket["timeouts"] += 1
                for a in by_m.get(meth, []):
                    if a["status"] != "succeeded" and a["reason"]:
                        bucket["reasons"][a["reason"]] += 1

        # Pick untried recommendations ordered by global effectiveness (updated below)
        untried = [meth for meth in METHODS if st_map[meth] == "not_tried" and meth != "magma_4descent"]
        fiber_rows.append({
            "m": m,
            "n": n,
            "band": band,
            "overall": overall,
            "winners": winners_all,
            "winners_uncond": winners_uncond,
            "tried": tried_count,
            "status": st_map,
            "untried": untried,
            "generators": generators.get((m, n), []),
            "attempts": {meth: by_m[meth] for meth in METHODS if meth in by_m},
        })

    # Compute hit rates and recommended ordering
    scorecard = {}
    for meth in METHODS:
        ms = method_stats[meth]
        denom = max(ms["tried"], 1)
        secs = sorted(ms["seconds"])
        scorecard[meth] = {
            "label": METHOD_LABELS[meth],
            "color": METHOD_COLORS[meth],
            "tried": ms["tried"],
            "succeeded": ms["succeeded"],
            "failed": ms["failed"],
            "timeout": ms["timeout"],
            "error": ms["error"],
            "withdrawn": ms["withdrawn"],
            "hit_rate": round(ms["succeeded"] / denom, 4),
            "timeout_rate": round(ms["timeout"] / denom, 4),
            "unique_closures": ms["unique_closures"],
            "total_seconds": round(sum(secs), 1),
            "median_seconds": round(statistics.median(secs), 2) if secs else None,
            "top_reasons": ms["reasons"].most_common(6),
        }

    # Global priority heuristic for untried recommendations (excluding magma unless last)
    rec_order = sorted(
        [m for m in METHODS if m != "magma_4descent"],
        key=lambda m: (scorecard[m]["hit_rate"], scorecard[m]["succeeded"]),
        reverse=True,
    )
    for fr in fiber_rows:
        if fr["overall"] == "closed":
            fr["recommended"] = []
        else:
            fr["recommended"] = [m for m in rec_order if fr["status"][m] == "not_tried"][:3]

    # Build graph edges
    edges = []
    for (m1, m2), cnt in sorted(pair_overlap.items(), key=lambda x: -x[1]):
        edges.append({"source": m1, "target": m2, "shared_closures": cnt})
    comp_edges = [
        {"winner": w, "loser": l, "count": cnt}
        for (w, l), cnt in sorted(pair_complement.items(), key=lambda x: -x[1])[:40]
    ]

    bands = {}
    for b in sorted(band_stats, key=band_sort_key):
        d = band_stats[b]
        t = max(d["total"], 1)
        bands[b] = {
            **d,
            "pct_closed": round(100.0 * (d["closed_uncond"] + d["closed_cond"]) / t, 2),
            "avg_tried": round(d["tried_sum"] / t, 2),
        }

    def _fmt_feat(tbl: dict[int, dict]) -> dict[str, dict]:
        out = {}
        for k in sorted(tbl):
            d = tbl[k]
            t = max(d["total"], 1)
            out[str(k)] = {
                "total": d["total"],
                "open": d["open"],
                "open_pct": round(100.0 * d["open"] / t, 2),
                "timeouts": d["timeouts"],
                "top_reasons": d["reasons"].most_common(4),
            }
        return out

    return {
        "total_fibers": len(fiber_rows),
        "bands": bands,
        "methods": scorecard,
        "edges": edges,
        "complement_edges": comp_edges,
        "failure_features": {
            "v2_V": _fmt_feat(feat_v2v),
            "m_plus_n_mod8": _fmt_feat(feat_mpn8),
        },
        "fibers": fiber_rows,
    }


def write_csv(out_csv: Path, data: dict):
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "m", "n", "band", "overall_status", "n_succeeded", "n_tried",
        "winning_methods", "recommended_next",
    ] + METHODS
    with open(out_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for fr in data["fibers"]:
            row = {
                "m": fr["m"],
                "n": fr["n"],
                "band": fr["band"],
                "overall_status": fr["overall"],
                "n_succeeded": len(fr["winners"]),
                "n_tried": fr["tried"],
                "winning_methods": " ".join(fr["winners"]),
                "recommended_next": " ".join(fr["recommended"]),
            }
            for meth in METHODS:
                row[meth] = fr["status"][meth]
            w.writerow(row)


def write_html(out_html: Path, data: dict, band_filter: str | None = None):
    out_html.parent.mkdir(parents=True, exist_ok=True)
    # Compact payload: keep full attempt lists for open/conditional + 2-100, and concise status for huge bands
    compact_fibers = []
    for fr in data["fibers"]:
        if band_filter and fr["band"] != band_filter:
            continue
        compact_att = {}
        if fr["overall"] != "closed" or fr["band"] == "2-100":
            for meth, atts in fr["attempts"].items():
                compact_att[meth] = [
                    [a["status"], a["reason"], a["detail"], a["sec"], a["src"], a["date"]]
                    for a in atts
                ]
        else:
            for meth, atts in fr["attempts"].items():
                a = atts[-1]
                compact_att[meth] = [[a["status"], a["reason"], a["detail"], a["sec"], a["src"], a["date"]]]
        compact_fibers.append({
            "m": fr["m"],
            "n": fr["n"],
            "b": fr["band"],
            "o": fr["overall"],
            "w": fr["winners"],
            "s": [fr["status"][meth] for meth in METHODS],
            "r": fr["recommended"],
            "a": compact_att,
        })

    payload = {
        "methods": METHODS,
        "labels": METHOD_LABELS,
        "colors": METHOD_COLORS,
        "bands": data["bands"],
        "scorecard": data["methods"],
        "edges": data["edges"],
        "complement": data["complement_edges"][:20],
        "fibers": compact_fibers,
    }
    raw_json = json.dumps(payload, separators=(",", ":")).replace("</", "<\\/")

    total = data["total_fibers"]
    uncond = sum(b["closed_uncond"] for b in data["bands"].values())
    cond = sum(b["closed_cond"] for b in data["bands"].values())
    opn = sum(b["open"] for b in data["bands"].values())
    multi = sum(b["multi_proof"] for b in data["bands"].values())
    title = html.escape("Perfect Cuboid — Fiber × Method Relationship Graph")

    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<style>
  :root {{
    --bg: #f8fafc; --card: #ffffff; --border: #e2e8f0; --text: #0f172a; --muted: #64748b;
    --ok: #16a34a; --fail: #dc2626; --to: #d97706; --wd: #6b7280; --cond: #9333ea; --nt: #e2e8f0;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: system-ui, -apple-system, sans-serif; background: var(--bg); color: var(--text); line-height: 1.4; }}
  header {{ padding: 18px 24px; background: #0f172a; color: #f8fafc; }}
  header h1 {{ margin: 0; font-size: 1.25rem; font-weight: 650; }}
  header p {{ margin: 4px 0 0; font-size: 0.85rem; color: #cbd5e1; }}
  main {{ max-width: 1400px; margin: 0 auto; padding: 18px 20px 40px; display: grid; gap: 16px; }}
  .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; }}
  .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 14px 16px; }}
  .kpi-val {{ font-size: 1.5rem; font-weight: 700; }}
  .kpi-lbl {{ font-size: 0.78rem; color: var(--muted); text-transform: uppercase; letter-spacing: .04em; }}
  h2 {{ margin: 0 0 10px; font-size: 1rem; font-weight: 650; }}
  .grid2 {{ display: grid; grid-template-columns: 1.15fr 0.85fr; gap: 16px; }}
  @media (max-width: 980px) {{ .grid2 {{ grid-template-columns: 1fr; }} }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.82rem; }}
  th, td {{ padding: 6px 8px; border-bottom: 1px solid var(--border); text-align: left; white-space: nowrap; }}
  th {{ background: #f1f5f9; font-weight: 600; position: sticky; top: 0; }}
  td.num, th.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  .bar {{ height: 8px; border-radius: 4px; background: #e2e8f0; overflow: hidden; min-width: 90px; }}
  .bar > span {{ display: block; height: 100%; }}
  .controls {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 10px; font-size: 0.82rem; }}
  select, input, button {{ padding: 5px 8px; border: 1px solid var(--border); border-radius: 6px; background: #fff; font-size: 0.82rem; }}
  button {{ cursor: pointer; }}
  button:hover {{ background: #f1f5f9; }}
  .pill {{ display: inline-block; padding: 1px 6px; border-radius: 999px; font-size: 0.72rem; font-weight: 600; }}
  .st-succeeded {{ background: #dcfce7; color: #166534; }}
  .st-failed {{ background: #fee2e2; color: #991b1b; }}
  .st-timeout {{ background: #fef3c7; color: #92400e; }}
  .st-error {{ background: #fce7f3; color: #9d174d; }}
  .st-withdrawn {{ background: #e5e7eb; color: #374151; }}
  .st-not_tried {{ background: #f1f5f9; color: #94a3b8; }}
  .ov-closed {{ background: #dcfce7; color: #166534; }}
  .ov-conditional {{ background: #f3e8ff; color: #6b21a8; }}
  .ov-open {{ background: #fee2e2; color: #991b1b; }}
  .cell {{ display: inline-block; width: 16px; height: 16px; border-radius: 3px; text-align: center; line-height: 16px; font-size: 10px; font-weight: 700; color: #fff; }}
  .cell.not_tried {{ background: #e2e8f0; color: #94a3b8; }}
  .cell.succeeded {{ background: var(--ok); }}
  .cell.failed {{ background: var(--fail); }}
  .cell.timeout {{ background: var(--to); }}
  .cell.error {{ background: #be185d; }}
  .cell.withdrawn {{ background: var(--wd); }}
  .scroll {{ max-height: 460px; overflow: auto; border: 1px solid var(--border); border-radius: 8px; }}
  tr.clickable {{ cursor: pointer; }}
  tr.clickable:hover {{ background: #f8fafc; }}
  .legend {{ display: flex; flex-wrap: wrap; gap: 10px; font-size: 0.78rem; color: var(--muted); margin-bottom: 8px; }}
  .detail-box {{ margin-top: 12px; padding: 12px; background: #f8fafc; border: 1px solid var(--border); border-radius: 8px; font-size: 0.82rem; }}
  svg.graph {{ width: 100%; height: 340px; background: #f8fafc; border: 1px solid var(--border); border-radius: 8px; }}
</style>
</head>
<body>
<header>
  <h1>Perfect Cuboid — Fiber × Method Relationship Graph</h1>
  <p>Adaptive across all discovered bands &amp; CSVs in <code>data/census/</code> and <code>data/lvalues/</code>. Click any fiber row to inspect its full attempt history.</p>
</header>
<main>
  <section class="kpis">
    <div class="card"><div class="kpi-val">{total:,}</div><div class="kpi-lbl">Total fibers</div></div>
    <div class="card"><div class="kpi-val" style="color:var(--ok)">{uncond:,}</div><div class="kpi-lbl">Uncond. closed</div></div>
    <div class="card"><div class="kpi-val" style="color:var(--cond)">{cond:,}</div><div class="kpi-lbl">Conditional only</div></div>
    <div class="card"><div class="kpi-val" style="color:var(--fail)">{opn:,}</div><div class="kpi-lbl">Open</div></div>
    <div class="card"><div class="kpi-val">{multi:,}</div><div class="kpi-lbl">Double-confirmed (≥2)</div></div>
    <div class="card"><div class="kpi-val">{len(METHODS)}</div><div class="kpi-lbl">Method families</div></div>
  </section>

  <section class="card">
    <h2>Band progress</h2>
    <table id="bandTable"><thead><tr>
      <th>Band</th><th class="num">Total</th><th class="num">Uncond.</th><th class="num">Cond.</th><th class="num">Open</th><th class="num">≥2 proofs</th><th class="num">% closed</th><th>Progress</th><th class="num">Avg tried</th>
    </tr></thead><tbody></tbody></table>
  </section>

  <section class="grid2">
    <div class="card">
      <h2>Method relationship graph (shared closures)</h2>
      <p style="margin:0 0 8px;font-size:.78rem;color:var(--muted)">Node size = succeeded fibers; edge thickness = fibers closed by both methods. Hover a node to highlight its links.</p>
      <svg id="relGraph" class="graph" viewBox="0 0 640 340"></svg>
    </div>
    <div class="card">
      <h2>Method scorecard &amp; top failure reasons</h2>
      <div class="scroll" style="max-height:340px">
        <table id="methodTable"><thead><tr>
          <th>Method</th><th class="num">Tried</th><th class="num">Hit</th><th class="num">Fail</th><th class="num">TO</th><th class="num">Uniq</th><th class="num">Hit%</th><th class="num">Med s</th><th>Top non-hit reason</th>
        </tr></thead><tbody></tbody></table>
      </div>
    </div>
  </section>

  <section class="card">
    <h2>Fiber × Method Explorer</h2>
    <div class="legend">
      <span><span class="cell succeeded">✓</span> succeeded</span>
      <span><span class="cell failed">×</span> failed / inconclusive</span>
      <span><span class="cell timeout">T</span> timeout</span>
      <span><span class="cell error">!</span> error</span>
      <span><span class="cell withdrawn">W</span> withdrawn (R-019)</span>
      <span><span class="cell not_tried">·</span> not tried</span>
    </div>
    <div class="controls">
      <label>Band <select id="fBand"><option value="">All</option></select></label>
      <label>Overall <select id="fOverall"><option value="">All</option><option value="open">Open</option><option value="conditional">Conditional only</option><option value="closed">Closed</option><option value="multi">≥2 proofs</option></select></label>
      <label>Method <select id="fMethod"><option value="">Any</option></select></label>
      <label>Status <select id="fStatus"><option value="">Any</option><option value="succeeded">succeeded</option><option value="failed">failed</option><option value="timeout">timeout</option><option value="error">error</option><option value="withdrawn">withdrawn</option><option value="not_tried">not_tried</option></select></label>
      <label>Find m,n <input id="fSearch" placeholder="e.g. 67,20" size="10"></label>
      <span id="fCount" style="color:var(--muted);margin-left:auto"></span>
      <button id="prevBtn">‹ Prev</button><button id="nextBtn">Next ›</button>
    </div>
    <div class="scroll">
      <table id="fiberTable"><thead><tr id="fiberHead"></tr></thead><tbody></tbody></table>
    </div>
    <div id="detailBox" class="detail-box" style="display:none"></div>
  </section>
</main>
<script>
const DATA = {raw_json};
const M = DATA.methods, L = DATA.labels, C = DATA.colors;
const sym = {{succeeded:"✓",failed:"×",timeout:"T",error:"!",withdrawn:"W",not_tried:"·"}};

// Bands table
const bt = document.querySelector("#bandTable tbody");
for (const [b, d] of Object.entries(DATA.bands)) {{
  const tr = document.createElement("tr");
  tr.innerHTML = `<td><b>${{b}}</b></td><td class="num">${{d.total.toLocaleString()}}</td><td class="num">${{d.closed_uncond.toLocaleString()}}</td><td class="num">${{d.closed_cond.toLocaleString()}}</td><td class="num">${{d.open.toLocaleString()}}</td><td class="num">${{d.multi_proof.toLocaleString()}}</td><td class="num">${{d.pct_closed}}%</td><td><div class="bar"><span style="width:${{d.pct_closed}}%;background:#16a34a"></span></div></td><td class="num">${{d.avg_tried}}</td>`;
  bt.appendChild(tr);
}}

// Method table
const mt = document.querySelector("#methodTable tbody");
for (const meth of M) {{
  const d = DATA.scorecard[meth];
  const topR = d.top_reasons.length ? `${{d.top_reasons[0][0]}} (${{d.top_reasons[0][1]}})` : "—";
  const tr = document.createElement("tr");
  tr.innerHTML = `<td><span style="display:inline-block;width:9px;height:9px;border-radius:50%;background:${{d.color}};margin-right:5px"></span>${{d.label}}</td><td class="num">${{d.tried.toLocaleString()}}</td><td class="num">${{d.succeeded.toLocaleString()}}</td><td class="num">${{d.failed.toLocaleString()}}</td><td class="num">${{d.timeout.toLocaleString()}}</td><td class="num">${{d.unique_closures.toLocaleString()}}</td><td class="num">${{(d.hit_rate*100).toFixed(1)}}%</td><td class="num">${{d.median_seconds ?? "—"}}</td><td style="color:var(--muted)">${{topR}}</td>`;
  mt.appendChild(tr);
}}

// Relationship graph SVG
const svg = document.getElementById("relGraph");
const cx = 320, cy = 170, rx = 240, ry = 128;
const pos = {{}};
M.forEach((meth, i) => {{
  const a = -Math.PI/2 + 2*Math.PI*i/M.length;
  pos[meth] = [cx + rx*Math.cos(a), cy + ry*Math.sin(a)];
}});
const maxEdge = Math.max(1, ...DATA.edges.map(e => e.shared_closures));
const ns = "http://www.w3.org/2000/svg";
const el = (t, attrs) => {{ const e = document.createElementNS(ns, t); for (const [k,v] of Object.entries(attrs)) e.setAttribute(k,v); return e; }};
const edgeEls = [];
for (const e of DATA.edges) {{
  const [x1,y1] = pos[e.source], [x2,y2] = pos[e.target];
  const w = 1 + 6 * Math.sqrt(e.shared_closures / maxEdge);
  const line = el("line", {{x1,y1,x2,y2,stroke:"#94a3b8","stroke-opacity":"0.45","stroke-width":w.toFixed(1)}});
  line.appendChild(el("title", {{}})).textContent = `${{L[e.source]}} ↔ ${{L[e.target]}}: ${{e.shared_closures}} shared closures`;
  svg.appendChild(line);
  edgeEls.push([e.source, e.target, line]);
}}
const maxNode = Math.max(1, ...M.map(m => DATA.scorecard[m].succeeded));
for (const meth of M) {{
  const [x,y] = pos[meth];
  const r = 8 + 18 * Math.sqrt(DATA.scorecard[meth].succeeded / maxNode);
  const g = el("g", {{style:"cursor:pointer"}});
  const circ = el("circle", {{cx:x,cy:y,r:r.toFixed(1),fill:C[meth],stroke:"#fff","stroke-width":"2"}});
  circ.appendChild(el("title", {{}})).textContent = `${{L[meth]}}: ${{DATA.scorecard[meth].succeeded}} closed / ${{DATA.scorecard[meth].tried}} tried`;
  const lbl = el("text", {{x:x, y:y+(y<cy ? -r-6 : r+13), "text-anchor":"middle", "font-size":"10.5", fill:"#0f172a"}});
  lbl.textContent = L[meth];
  g.appendChild(circ); g.appendChild(lbl);
  g.addEventListener("mouseenter", () => edgeEls.forEach(([s,t,ln]) => ln.setAttribute("stroke-opacity", (s===meth||t===meth) ? "0.95" : "0.08")));
  g.addEventListener("mouseleave", () => edgeEls.forEach(([, ,ln]) => ln.setAttribute("stroke-opacity", "0.45")));
  g.addEventListener("click", () => {{ document.getElementById("fMethod").value = meth; document.getElementById("fStatus").value = "succeeded"; page = 0; render(); }});
  svg.appendChild(g);
}}

// Explorer filters
const fBand = document.getElementById("fBand");
for (const b of Object.keys(DATA.bands)) {{ const o = document.createElement("option"); o.value=b; o.textContent=b; fBand.appendChild(o); }}
const fMethod = document.getElementById("fMethod");
for (const meth of M) {{ const o = document.createElement("option"); o.value=meth; o.textContent=L[meth]; fMethod.appendChild(o); }}
const fh = document.getElementById("fiberHead");
fh.innerHTML = `<th>(m, n)</th><th>Band</th><th>Status</th>` + M.map(m => `<th title="${{L[m]}}" style="text-align:center">${{L[m].split(" ")[0]}}</th>`).join("") + `<th>Next untried</th>`;

let page = 0, PAGE = 60, filtered = [];
function applyFilter() {{
  const b = fBand.value, ov = document.getElementById("fOverall").value;
  const fm = fMethod.value, fs = document.getElementById("fStatus").value;
  const q = document.getElementById("fSearch").value.trim().replace(/[()\\s]+/g, ",");
  const mi = fm ? M.indexOf(fm) : -1;
  filtered = DATA.fibers.filter(f => {{
    if (b && f.b !== b) return false;
    if (ov === "multi" ? f.w.length < 2 : (ov && f.o !== ov)) return false;
    if (mi >= 0 && fs && f.s[mi] !== fs) return false;
    if (mi >= 0 && !fs && f.s[mi] === "not_tried") return false;
    if (mi < 0 && fs && !f.s.includes(fs)) return false;
    if (q) {{
      const key = `${{f.m}},${{f.n}}`;
      if (!key.includes(q.replace(/^,|,$/g, ""))) return false;
    }}
    return true;
  }});
}}
function showDetail(f) {{
  const box = document.getElementById("detailBox");
  box.style.display = "block";
  let rows = "";
  for (const meth of M) {{
    const atts = f.a[meth];
    if (!atts) continue;
    for (const [st, reason, detail, sec, src, dt] of atts) {{
      rows += `<tr><td>${{L[meth]}}</td><td><span class="pill st-${{st}}">${{st}}</span></td><td>${{reason||"—"}}</td><td>${{detail||"—"}}</td><td class="num">${{sec ?? "—"}}</td><td>${{dt||"—"}}</td><td style="color:var(--muted)">${{src}}</td></tr>`;
    }}
  }}
  const rec = f.r.length ? f.r.map(x => L[x]).join(", ") : "—";
  box.innerHTML = `<b>Fiber (${{f.m}}, ${{f.n}})</b> · Band ${{f.b}} · <span class="pill ov-${{f.o}}">${{f.o}}</span> · Recommended next: <b>${{rec}}</b><table style="margin-top:8px"><thead><tr><th>Method</th><th>Status</th><th>Reason</th><th>Detail</th><th class="num">Sec</th><th>Date</th><th>Source CSV</th></tr></thead><tbody>${{rows || '<tr><td colspan="7">No recorded attempts</td></tr>'}}</tbody></table>`;
}}
function render() {{
  applyFilter();
  const maxP = Math.max(0, Math.ceil(filtered.length / PAGE) - 1);
  if (page > maxP) page = maxP;
  document.getElementById("fCount").textContent = `${{filtered.length.toLocaleString()}} fibers · page ${{page+1}}/${{maxP+1}}`;
  const tb = document.querySelector("#fiberTable tbody");
  tb.innerHTML = "";
  for (const f of filtered.slice(page*PAGE, (page+1)*PAGE)) {{
    const tr = document.createElement("tr");
    tr.className = "clickable";
    const cells = f.s.map((st,i) => `<td style="text-align:center" title="${{L[M[i]]}}: ${{st}}"><span class="cell ${{st}}">${{sym[st]}}</span></td>`).join("");
    const rec = f.r.slice(0,2).map(x => L[x].split(" ")[0]).join(", ");
    tr.innerHTML = `<td><b>(${{f.m}}, ${{f.n}})</b></td><td>${{f.b}}</td><td><span class="pill ov-${{f.o}}">${{f.o}}</span></td>${{cells}}<td style="color:var(--muted)">${{rec||"—"}}</td>`;
    tr.addEventListener("click", () => showDetail(f));
    tb.appendChild(tr);
  }}
}}
for (const id of ["fBand","fOverall","fMethod","fStatus","fSearch"]) {{
  document.getElementById(id).addEventListener("input", () => {{ page = 0; render(); }});
}}
document.getElementById("prevBtn").addEventListener("click", () => {{ if (page > 0) {{ page--; render(); }} }});
document.getElementById("nextBtn").addEventListener("click", () => {{ page++; render(); }});
// Default to showing open fibers first so the explorer is immediately actionable
document.getElementById("fOverall").value = "open";
render();
</script>
</body>
</html>
"""
    out_html.write_text(page, encoding="utf-8")


def _write_mn_csv(path: Path, rows: list[tuple[int, int]], *, preserve_order: bool = False):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["m", "n"])
        w.writerows(rows if preserve_order else sorted(rows))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo-root", default=".", help="repository root (default: .)")
    ap.add_argument("--out-json", help="write full JSON summary + graph + history")
    ap.add_argument("--summary-json", help="write compact git-friendly summary JSON (no per-fiber rows)")
    ap.add_argument("--out-csv", help="write wide fiber × method matrix CSV")
    ap.add_argument("--out-html", help="write self-contained interactive HTML dashboard")
    ap.add_argument("--write-open", help="write open (m,n) fibers CSV (compatible with pipeline --open)")
    ap.add_argument("--write-conditional", help="write conditional-only (m,n) fibers CSV needing confirmation")
    ap.add_argument(
        "--write-jobs",
        nargs=2,
        metavar=("METHOD", "PATH"),
        help="write open (m,n) fibers CSV targeted for METHOD",
    )
    ap.add_argument(
        "--skip-tried",
        action="store_true",
        help="with --write-jobs, omit fibers where METHOD already has an attempt",
    )
    ap.add_argument(
        "--only-status",
        choices=["not_tried", "failed", "timeout", "error", "withdrawn", "succeeded"],
        help="with --write-jobs, keep only fibers with this status for METHOD",
    )
    ap.add_argument(
        "--cheapest-first",
        action="store_true",
        help="with --write-jobs, sort fibers by (v2(2*m*n), m^2+n^2) so pinned scripts run cheapest first",
    )
    ap.add_argument("--band", help="restrict HTML/open/conditional/jobs exports to a single band (e.g. 2-100)")
    ap.add_argument("--top-failures", type=int, default=6, help="top failure reasons per method (default: 6)")
    ap.add_argument("--json", action="store_true", help="emit compact summary JSON to stdout")
    args = ap.parse_args()

    repo_root = Path(args.repo_root).resolve()
    fibers, active, generators = collect_data(repo_root)
    data = build_analytics(fibers, generators=generators)
    for ms in data["methods"].values():
        ms["top_reasons"] = ms["top_reasons"][: max(0, args.top_failures)]

    summary = {
        "sources": len(active),
        "total_fibers": data["total_fibers"],
        "bands": data["bands"],
        "methods": data["methods"],
        "edges": data["edges"],
        "complement_edges": data["complement_edges"],
        "failure_features": data["failure_features"],
    }

    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(f"Scanned {len(active)} sources across {data['total_fibers']:,} fibers ({len(data['bands'])} bands):")
        for b, d in data["bands"].items():
            print(
                f"  {b:>8}: total={d['total']:5d} uncond={d['closed_uncond']:5d} "
                f"cond={d['closed_cond']:3d} open={d['open']:4d} multi={d['multi_proof']:5d} "
                f"({d['pct_closed']:.2f}%)"
            )

    if args.summary_json:
        p = Path(args.summary_json)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        if not args.json:
            print(f"Wrote summary JSON: {p}")
    if args.out_json:
        p = Path(args.out_json)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(data, indent=1), encoding="utf-8")
        if not args.json:
            print(f"Wrote JSON: {p}")
    if args.out_csv:
        write_csv(Path(args.out_csv), data)
        if not args.json:
            print(f"Wrote CSV:  {args.out_csv}")
    if args.out_html:
        write_html(Path(args.out_html), data, band_filter=args.band)
        if not args.json:
            print(f"Wrote HTML: {args.out_html}")
    if args.write_open:
        rows = [
            (fr["m"], fr["n"]) for fr in data["fibers"]
            if fr["overall"] == "open" and (not args.band or fr["band"] == args.band)
        ]
        _write_mn_csv(Path(args.write_open), rows)
        if not args.json:
            print(f"Wrote open CSV ({len(rows)} fibers): {args.write_open}")
    if args.write_conditional:
        rows = [
            (fr["m"], fr["n"]) for fr in data["fibers"]
            if fr["overall"] == "conditional" and (not args.band or fr["band"] == args.band)
        ]
        _write_mn_csv(Path(args.write_conditional), rows)
        if not args.json:
            print(f"Wrote conditional CSV ({len(rows)} fibers): {args.write_conditional}")
    if args.write_jobs:
        meth, out_path = args.write_jobs
        if meth not in METHODS:
            raise ValueError(f"unknown method {meth!r}; choose from {METHODS}")
        rows = []
        for fr in data["fibers"]:
            if fr["overall"] != "open":
                continue
            if args.band and fr["band"] != args.band:
                continue
            st = fr["status"][meth]
            if args.skip_tried and st != "not_tried":
                continue
            if args.only_status and st != args.only_status:
                continue
            rows.append((fr["m"], fr["n"]))
        if args.cheapest_first:
            rows.sort(key=lambda mn: ((2 * mn[0] * mn[1] & -2 * mn[0] * mn[1]).bit_length() - 1,
                                      mn[0] * mn[0] + mn[1] * mn[1]))
        _write_mn_csv(Path(out_path), rows, preserve_order=args.cheapest_first)
        if not args.json:
            print(f"Wrote jobs CSV for {meth} ({len(rows)} fibers): {out_path}")


if __name__ == "__main__":
    main()
