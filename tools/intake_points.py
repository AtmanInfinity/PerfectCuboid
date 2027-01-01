# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Turn points handed back on any Weierstrass model into verified points on the minimal model.

Agents report points on whatever model their tool used (a long or short Weierstrass form, a
non-minimal or isogenous curve). This maps each point to the reduced minimal model of its own
curve, checks that it lies there and is of infinite order, and writes the CSV that
PC_EXTRA_GENERATORS reads (min_curve,x,y, with the curve's five a-invariants space-separated).
A point that fails a check is reported and left out, never written.

Input: CSV with columns curve,x,y, where curve is five (or two, for y^2 = x^3 + a4 x + a6)
space-separated rationals and x, y are rationals. Output rows are de-duplicated, and the run
appends to an existing output, so it can be repeated as points arrive.

    python3 tools/intake_points.py IN.csv OUT.csv
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import cypari2

pari = cypari2.Pari()
_MINIMAL = pari("e -> my(v); [ellminimalmodel(e, &v), v]")  # cypari2 does not expose the pointer argument


def minimal_point(curve: str, x: str, y: str):
    a = [pari(t) for t in curve.split()]
    if len(a) == 2:
        a = [0, 0, 0, *a]
    if len(a) != 5:
        return None, "curve needs 5 (or 2) coefficients"
    e = pari.ellinit(a)
    p = [pari(x), pari(y)]
    if not pari.ellisoncurve(e, p):
        return None, "not on the stated curve"
    em, v = _MINIMAL(e)
    q = pari.ellchangepoint(p, v)
    if not pari.ellisoncurve(em, q):
        return None, "mapping to the minimal model failed"
    if pari.ellorder(em, q) != 0:
        return None, "torsion point"
    ainv = " ".join(str(em[i]) for i in range(5))
    return (ainv, str(q[0]), str(q[1])), "ok"


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    seen = set()
    if dst.exists():
        with dst.open() as f:
            seen = {(r["min_curve"], r["x"], r["y"]) for r in csv.DictReader(f)}
    new_file = not dst.exists()
    kept = bad = 0
    with src.open() as f, dst.open("a", newline="") as g:
        w = csv.writer(g)
        if new_file:
            w.writerow(["min_curve", "x", "y"])
        for n, r in enumerate(csv.DictReader(f), 2):
            try:
                row, why = minimal_point(r["curve"], r["x"], r["y"])
            except (cypari2.PariError, ValueError, KeyError) as exc:
                row, why = None, f"unreadable ({type(exc).__name__})"
            if row is None:
                bad += 1
                print(f"line {n}: left out ({why})")
            elif row not in seen:
                seen.add(row)
                w.writerow(row)
                kept += 1
    print(f"{kept} new points written, {bad} left out")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
