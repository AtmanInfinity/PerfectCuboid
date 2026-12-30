#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Standalone runner for the public split-square C_4 benchmark suite."""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

DEFAULT_SUITE = ROOT / "data" / "benchmarks" / "c4_split_square_suite.json"


def load_suite(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("curves"), list):
        raise TypeError(f"Invalid suite format in {path}")
    return data["curves"]


def run_suite(
    suite_path: Path = DEFAULT_SUITE,
    *,
    ids: set[str] | None = None,
    bound: int = 150000,
    max_tuples: int = 4000,
    max_seconds: float = 25.0,
    processes: int = 0,
) -> list[dict]:
    from fiber_curves import new_pari
    from fisher_c4_descent import search_c4_split_square
    from fisher_four_descent_search import _short_weierstrass_to_2tors

    pari = new_pari()
    curves = load_suite(suite_path)
    results: list[dict] = []
    for entry in curves:
        cid = entry["id"]
        if ids and cid not in ids:
            continue
        if entry.get("model") == "2tors":
            a, b = int(entry["a"]), int(entry["b"])
        else:
            ab = _short_weierstrass_to_2tors(pari, entry["curve"])
            if ab is None:
                results.append({"id": cid, "found": False, "seconds": 0.0, "error": "no 2-torsion split"})
                continue
            a, b = ab
        t0 = time.time()
        pt = search_c4_split_square(
            pari,
            a,
            b,
            bound=bound,
            max_seconds=max_seconds,
            max_tuples=max_tuples,
            processes=processes,
        )
        dt = round(time.time() - t0, 3)
        rec = {
            "id": cid,
            "label": entry.get("label", cid),
            "route": entry.get("route", ""),
            "expected_c4_hit": entry.get("expected_c4_hit"),
            "found": pt is not None,
            "seconds": dt,
            "cs": list(pt.cs) if pt is not None else None,
            "log10_x": len(str(abs(pt.x.numerator))) if pt is not None else None,
            "tested_tuples": pt.tested_tuples if pt is not None else None,
        }
        results.append(rec)
    return results


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--suite", type=Path, default=DEFAULT_SUITE)
    ap.add_argument("--id", dest="ids", action="append", default=None, help="Filter curve id(s)")
    ap.add_argument("--bound", type=int, default=150000)
    ap.add_argument("--max-tuples", type=int, default=4000)
    ap.add_argument("--max-seconds", type=float, default=25.0)
    ap.add_argument("--processes", type=int, default=0, help="Worker count (0 = auto)")
    ap.add_argument("--json", action="store_true", help="Emit JSON summary")
    args = ap.parse_args(argv)

    results = run_suite(
        args.suite,
        ids=set(args.ids) if args.ids else None,
        bound=args.bound,
        max_tuples=args.max_tuples,
        max_seconds=args.max_seconds,
        processes=args.processes,
    )
    if args.json:
        print(json.dumps(results, indent=2))
        return 0
    hits = sum(1 for r in results if r.get("found"))
    for r in results:
        if r.get("error"):
            tag = f"error ({r['error']})"
        elif r["found"]:
            tag = f"HIT ({r['seconds']:.2f}s, log10|x|={r['log10_x']}, cs={r['cs']})"
        else:
            tag = f"miss ({r.get('seconds', 0.0):.2f}s)"
        print(f"{r['id']}: {tag}")
    print(f"\nSummary: {hits}/{len(results)} found locally (zero Magma/GRH)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
