"""Which factor curves of the still-open fibers could yet be shown to have rank 0.

A curve is LIVE when its torsion condition holds (pair curves: torsion of order 4; E_2b: no torsion
point with nonzero square X), its 2-descent lower bound is 0, and its root number is +1. A numerical
L(E, 1) from PARI that is zero to working precision is recorded ("LIVE, L~0 numeric") but does not
remove the curve: only a certified sum decides (docs/math/certified-l-values.md).

Inputs: the fiber-status CSV of src/fiber_status.py (the open fibers have an empty settled_by), the
pair and E_2 censuses, root numbers, and optional numerical pair L-values. Missing root numbers are
computed. Output: one row per open fiber; src/lcert_census.py reads the LIVE columns.

    PYTHONPATH=src python3 src/triage_open.py status.csv \\
        data/census/pair_census_m101_150.csv data/census/e2_census_undecided_m101_150.csv \\
        data/census/rootnumbers_open_m101_150.csv data/lvalues/pair_lvalues_numeric_m101_150.csv out.csv
"""
import csv
import sys

from fiber_curves import e2_curve, new_pari, pair_curve

CURVES = ("uv", "uw", "vw", "e2b")


def keyed(path, *extra):
    with open(path, newline="") as f:
        return {(int(r["m"]), int(r["n"]), *(r[e] for e in extra)): r for r in csv.DictReader(f)}


def classify(pari, mn, pair, e2, rootnos, lvals):
    """{curve: reason} for one fiber; a reason starting with LIVE means the curve is still a candidate."""
    why = {}
    for c in CURVES:
        if c == "e2b":
            if e2 is None:
                why[c] = "no census"
                continue
            tors_ok, lower = not e2["e2b_square_torsion_x"], e2["e2b_rank_lower"]
        else:
            tors_ok, lower = pair[f"{c}_torsion"] == "4", pair[f"{c}_rank_lower"]
        if not tors_ok:
            why[c] = "torsion"
            continue
        if lower not in ("0", "-1"):
            why[c] = f"rank>={lower}"
            continue
        r = rootnos.get(mn, {}).get(f"{c}_rootno")
        if not r:
            E = e2_curve(pari, *mn, "e2b") if c == "e2b" else pair_curve(pari, *mn, c)
            r = str(int(pari.ellrootno(E)))
        if r == "-1":
            why[c] = "root-1"
            continue
        numeric = lvals.get((*mn, c), {}).get("L1_zero")
        why[c] = "LIVE" + {"True": ", L~0 numeric", "False": ", L!=0 numeric"}.get(numeric, "")
    return why


def main(status, pair_census, e2_census, rootnos, lvalues, out):
    with open(status, newline="") as f:
        open_fibers = [(int(r["m"]), int(r["n"])) for r in csv.DictReader(f) if not r["settled_by"]]
    pair, e2, rn = keyed(pair_census), keyed(e2_census), keyed(rootnos)
    rn = {k[:2]: v for k, v in rn.items()}
    lv = {k: v for k, v in keyed(lvalues, "pair").items()} if lvalues else {}
    pari = new_pari(2 * 10**9, 38)
    rows = []
    for mn in open_fibers:
        why = classify(pari, mn, pair[mn], e2.get(mn), rn, lv)
        rows.append({"m": mn[0], "n": mn[1], "live": " ".join(c for c in CURVES if why[c].startswith("LIVE")), **why})
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["m", "n", "live", *CURVES])
        w.writeheader()
        w.writerows(rows)
    print(f"open fibers: {len(rows)}; with no live curve: {sum(1 for r in rows if not r['live'])}")


if __name__ == "__main__":
    if len(sys.argv) != 7:
        sys.exit(__doc__)
    main(*sys.argv[1:])
