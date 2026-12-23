"""Independent check of the census a_p: apgen (src/lcert/apgen.c) against Sagebrush and PARI.

Sagebrush (github.com/sagemathinc/sagebrush, MIT OR Apache-2.0; pip install sagebrush) has its own
a_p code, written separately from apgen. For a random sample of the curves in data/lvalues and
windows of primes, every a_p from apgen is compared with Sagebrush's, and the first primes of each
window also with PARI's ellap. Sagebrush takes coefficients below 2^63, so it gets the minimal model
reduced mod p to centred residues, which has the same a_p (a_p depends only on E mod p); a model it
still refuses is counted as skipped. This is a check, not part of
any proof: a disagreement is reported and fails the run.

    python3 src/ap_crosscheck.py --curves 20 --seed 1 [--out report.json]
"""
import argparse
import csv
import json
import random
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WINDOWS = ((10**6, 10**6 + 2 * 10**5), (10**8, 10**8 + 10**5), (2 * 10**9, 2 * 10**9 + 10**5))
PARI_PER_WINDOW = 300                      # primes per window also checked with PARI's ellap


def census_curves():
    """Every (m, n, curve) named in data/lvalues/*.csv, sorted."""
    out = set()
    for t in sorted((ROOT / "data/lvalues").glob("*.csv")):
        with open(t, newline="") as f:
            for r in csv.DictReader(f):
                if {"m", "n", "curve"} <= r.keys():
                    out.add((int(r["m"]), int(r["n"]), r["curve"]))
    return sorted(out)


def apgen_window(pari, E, lo, hi):
    """{p: a_p} from apgen for the primes lo <= p <= hi."""
    from lcert import apgen_args
    head, tail = apgen_args(pari, E, lo, hi)
    out = subprocess.run(head + [str(lo), str(hi)] + tail, capture_output=True, text=True, check=True).stdout
    ps = [int(p) for p in pari.primes([lo, hi])]
    vals = [int(a) for a in out.split()]
    if len(ps) != len(vals):
        raise ValueError(f"apgen gave {len(vals)} values for {len(ps)} primes")
    return dict(zip(ps, vals))


def check_curve(pari, sb_ap, E, windows=WINDOWS, n_pari=PARI_PER_WINDOW):
    """Counts and the first disagreements for one curve."""
    Em = pari.ellminimalmodel(E)
    a = [int(Em[i]) for i in range(5)]
    bad = {int(p) for p in pari.factor(abs(int(Em[11])))[0]}
    rec = {"primes": 0, "sagebrush_checked": 0, "sagebrush_skipped": 0, "pari_checked": 0, "disagree": []}
    for lo, hi in windows:
        got = apgen_window(pari, E, lo, hi)
        for i, (p, ap) in enumerate(got.items()):
            rec["primes"] += 1
            if p not in bad and p > 3:
                try:   # centred residues: Sagebrush refuses some models with coefficients near p
                    sb = sb_ap([x % p - p if x % p > p // 2 else x % p for x in a], p)
                except ValueError:
                    sb = None
                if sb is None:
                    rec["sagebrush_skipped"] += 1
                else:
                    rec["sagebrush_checked"] += 1
                    if sb != ap:
                        rec["disagree"].append({"p": p, "apgen": ap, "sagebrush": sb})
            if i < n_pari:
                pa = int(pari.ellap(Em, p))
                rec["pari_checked"] += 1
                if pa != ap:
                    rec["disagree"].append({"p": p, "apgen": ap, "pari": pa})
    return rec


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--curves", type=int, default=20)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out")
    args = ap.parse_args(argv)
    import importlib.metadata as md

    from sagebrush.ap import ap as sb_ap

    from fiber_curves import new_pari
    from open_invariants import curve
    pari = new_pari(10**9, 38)
    pool = census_curves()
    sample = random.Random(args.seed).sample(pool, min(args.curves, len(pool)))
    t0 = time.time()
    rows = []
    for m, n, name in sample:
        rec = check_curve(pari, sb_ap, curve(pari, m, n, name))
        rows.append({"m": m, "n": n, "curve": name, **rec})
        print(m, n, name, rec["primes"], len(rec["disagree"]), flush=True)
    report = {"sagebrush": md.version("sagebrush"), "pari": ".".join(map(str, pari.version())), "seed": args.seed,
              "pool": len(pool), "windows": [list(w) for w in WINDOWS], "seconds": round(time.time() - t0, 1),
              "curves": rows, "disagreements": sum(len(r["disagree"]) for r in rows)}
    if args.out:
        Path(args.out).write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    print("disagreements:", report["disagreements"])
    return 1 if report["disagreements"] else 0


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    sys.exit(main())
