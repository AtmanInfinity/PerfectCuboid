"""Read-only congruence-stripe and clustering scan over master-tuple fiber statuses.

Checks whether any exclusion method or the set of open (undecided) fibers shows
100% purity or strong enrichment across:
  - congruence classes (m mod q, n mod q) for q in {3, 4, 5, 7, 8, 9, 12}
  - (m - n) mod q and (m + n) mod q for q in {3, 4, 5, 7, 8, 12}
  - 2-adic valuations (v2(U), v2(V), v2(W)) where U=m^2-n^2, V=2mn, W=m^2+n^2
  - ray/ratio deciles of n / m

Guardrail: a 100%-pure stripe or strong skew in a finite band is ONLY a
hypothesis generator, never a proof. Any candidate infinite-family claim still
requires an algebraic proof in docs/math/ or Lean 4.

usage:
    python3 tools/pattern_scan.py [--include-m251-300] [--min-support 20] [--top 8] [--json OUT]
"""
import argparse
import csv
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]


def v2(x):
    """Exact 2-adic valuation of a nonzero integer."""
    x = abs(x)
    if x == 0:
        return 0
    return (x & -x).bit_length() - 1


def load_canonical_status():
    """Load canonical (m, n) -> set(methods) for 2 <= m <= 250 via build_status helpers."""
    from test_r020_counts import _r020_status
    from test_r030_counts import EXTRA
    from test_r034_counts import PROVED
    from test_r042_counts import status as _status_151_250
    from test_r045_counts import status as _status_2_100

    out = {}
    for src in (
        _status_2_100(),
        _r020_status(extra_lcert=EXTRA, covering_qc_proved=PROVED),
        _status_151_250(),
    ):
        for mn, tests in src.items():
            out[mn] = set(tests)
    return out


def load_partial_m251_300(census_dir=None):
    """Load partial screen statuses for 251 <= m <= 300 from data/census/*_m251_300.csv."""
    d = Path(census_dir) if census_dir else ROOT / "data" / "census"
    status = {}
    e3_p = d / "fiber_census_m251_300.csv"
    if not e3_p.exists():
        return status
    with open(e3_p, newline="") as f:
        for r in csv.DictReader(f):
            mn = (int(r["m"]), int(r["n"]))
            tags = set()
            if int(r["torsion"]) == 4 and int(r["rank_upper"]) == 0:
                tags.add("e3")
            status[mn] = tags
    pair_p = d / "pair_census_m251_300.csv"
    if pair_p.exists():
        with open(pair_p, newline="") as f:
            for r in csv.DictReader(f):
                mn = (int(r["m"]), int(r["n"]))
                ex = r.get("excluded_by", "").strip()
                if ex:
                    status.setdefault(mn, set()).add(f"pair:{ex}")
    e2_p = d / "e2_census_m251_300.csv"
    if e2_p.exists():
        with open(e2_p, newline="") as f:
            for r in csv.DictReader(f):
                mn = (int(r["m"]), int(r["n"]))
                ex = r.get("excluded_by", "").strip()
                if ex:
                    status.setdefault(mn, set()).add(ex)
    iso_p = d / "isogeny_rank_m251_300.csv"
    if iso_p.exists():
        with open(iso_p, newline="") as f:
            for r in csv.DictReader(f):
                if r.get("rank0") in ("True", "true", "1"):
                    mn = (int(r["m"]), int(r["n"]))
                    status.setdefault(mn, set()).add(f"isogeny:{r.get('curve', '')}")
    cov_p = d / "covering_m251_300.csv"
    if cov_p.exists():
        with open(cov_p, newline="") as f:
            for r in csv.DictReader(f):
                if r.get("excluded") in ("True", "true", "1"):
                    mn = (int(r["m"]), int(r["n"]))
                    for tok in (r.get("excluded_by") or "").split():
                        status.setdefault(mn, set()).add(f"covering_{tok}")
    return status


def _primary_label(tags):
    if not tags:
        return "OPEN"
    return min(tags).split(":", 1)[0]


def _feature_families():
    fams = []
    for q in (3, 4, 5, 7, 8, 9, 12):
        fams.append((f"(m,n) mod {q}", lambda m, n, q=q: (m % q, n % q)))
    for q in (3, 4, 5, 7, 8, 12):
        fams.append((f"(m-n) mod {q}", lambda m, n, q=q: (m - n) % q))
        fams.append((f"(m+n) mod {q}", lambda m, n, q=q: (m + n) % q))
    fams.append((
        "(v2(U),v2(V),v2(W))",
        lambda m, n: (v2(m * m - n * n), min(v2(2 * m * n), 6), v2(m * m + n * n)),
    ))
    fams.append(("n/m decile", lambda m, n: min(9, int(10 * n / m))))
    return fams


def scan_status(status, min_support=20, top=8):
    """Analyze status dict {(m, n): set(tags)} and return a JSON-serializable report."""
    total = len(status)
    if total == 0:
        return {"total": 0, "open": 0, "open_rate": 0.0, "method_counts": {}, "pure_classes": [], "open_skews": [], "chi2_summary": []}
    open_count = sum(1 for tags in status.values() if not tags)
    open_rate = open_count / total
    method_counts = Counter(_primary_label(tags) for tags in status.values())

    pure_classes = []
    open_skews = []
    chi2_summary = []

    for fam_name, fn in _feature_families():
        buckets = defaultdict(list)
        for (m, n), tags in status.items():
            buckets[fn(m, n)].append(tags)

        # Chi-square on OPEN vs CLOSED across buckets with expected >= 5
        chi2 = 0.0
        df = 0
        for key, items in sorted(buckets.items(), key=lambda kv: str(kv[0])):
            cnt = len(items)
            n_open = sum(1 for t in items if not t)
            exp_open = cnt * open_rate
            exp_closed = cnt * (1.0 - open_rate)
            if exp_open >= 5.0 and exp_closed >= 5.0:
                chi2 += (n_open - exp_open) ** 2 / exp_open
                chi2 += ((cnt - n_open) - exp_closed) ** 2 / exp_closed
                df += 1
            if cnt < min_support:
                continue
            labels = Counter(_primary_label(t) for t in items)
            top_lbl, top_cnt = labels.most_common(1)[0]
            if top_cnt == cnt:
                pure_classes.append({
                    "family": fam_name,
                    "class": str(key),
                    "label": top_lbl,
                    "count": cnt,
                })
            # Check open-rate enrichment / depletion with binomial z-score
            if 0.0 < open_rate < 1.0:
                se = math.sqrt(open_rate * (1.0 - open_rate) / cnt)
                rate = n_open / cnt
                z = (rate - open_rate) / se
                open_skews.append({
                    "family": fam_name,
                    "class": str(key),
                    "open": n_open,
                    "count": cnt,
                    "open_rate": round(rate, 4),
                    "ratio_vs_overall": round(rate / open_rate, 3),
                    "z_score": round(z, 2),
                })

        if df > 1:
            chi2_summary.append({
                "family": fam_name,
                "chi2": round(chi2, 2),
                "df": df - 1,
                "chi2_per_df": round(chi2 / (df - 1), 2),
            })

    pure_classes.sort(key=lambda r: (-r["count"], r["family"], r["class"]))
    open_skews.sort(key=lambda r: -abs(r["z_score"]))
    chi2_summary.sort(key=lambda r: -r["chi2_per_df"])

    return {
        "total": total,
        "closed": total - open_count,
        "open": open_count,
        "open_rate": round(open_rate, 4),
        "min_support": min_support,
        "method_counts": dict(method_counts.most_common()),
        "pure_classes": pure_classes[:top],
        "open_skews": open_skews[:top],
        "chi2_summary": chi2_summary[:top],
    }


def print_report(rep, title):
    print(f"=== {title} ===")
    print(f"total={rep['total']}  closed={rep['closed']}  open={rep['open']} ({rep['open_rate']*100:.2f}%)")
    print(f"primary labels: {rep['method_counts']}")
    print(f"\n100%-pure classes (min_support={rep['min_support']}): {len(rep['pure_classes'])} shown")
    for r in rep["pure_classes"]:
        print(f"  {r['family']:20s} class={r['class']:14s} label={r['label']:10s} n={r['count']}")
    print("\nTop open-rate skews (|z-score|):")
    for r in rep["open_skews"]:
        print(
            f"  {r['family']:20s} class={r['class']:14s} "
            f"open={r['open']:4d}/{r['count']:4d} ({r['open_rate']*100:5.1f}%, "
            f"{r['ratio_vs_overall']:4.2f}x, z={r['z_score']:+6.2f})"
        )
    print("\nTop families by open/closed chi^2 / df:")
    for r in rep["chi2_summary"]:
        print(f"  {r['family']:20s} chi2={r['chi2']:8.2f}  df={r['df']:3d}  chi2/df={r['chi2_per_df']:5.2f}")
    print("\nNote: finite-band purity or skew is a hypothesis generator only, never a proof.")


def main():
    ap = argparse.ArgumentParser(description="Congruence-stripe and clustering scan over fiber statuses.")
    ap.add_argument("--include-m251-300", action="store_true", help="Include partial data/census/*_m251_300.csv")
    ap.add_argument("--min-support", type=int, default=20, help="Minimum bucket size for purity/skew tables")
    ap.add_argument("--top", type=int, default=8, help="Rows to show per table")
    ap.add_argument("--json", help="Optional path to write JSON report")
    args = ap.parse_args()

    status = load_canonical_status()
    title = "Canonical 2 <= m <= 250"
    if args.include_m251_300:
        extra = load_partial_m251_300()
        status.update(extra)
        title = "Canonical 2 <= m <= 250 + partial screen 251 <= m <= 300"

    rep = scan_status(status, min_support=args.min_support, top=args.top)
    print_report(rep, title)
    if args.json:
        Path(args.json).write_text(json.dumps(rep, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
