"""Per-fiber status: which tests settle each fiber, from all census and L-value files at once.

This is the single place where results are combined. Every count of settled or open fibers
(cycle reports, ledger records, summaries) comes from this table, not from ad hoc code.

Tests (arguments in docs/math/face-exclusion.md; curves in src/fiber_curves.py):
  e3_descent   E3 = E_VW: rank 0 by 2-descent, torsion 4 (E3 census file)
  e3_lvalue    L(E3, 1) != 0 (E3 L-value file)
  pair_<p>     pair curve E_UV, E_UW or E_VW: rank 0 by 2-descent, torsion 4 (pair census file)
  e2b_descent  E_2b: rank 0 by 2-descent (E_2 census file)
  pair_<p>_L   L(E_<p>, 1) != 0 (pair L-value files)
  pair_<p>_iso, e2b_iso   rank 0 by 2-descent on a curve isogenous to E_<p> or E_2b,
               with the torsion condition on the curve itself (isogeny-rank files, src/isogeny_rank.py)
  pair_<p>_Lcert   L(E_<p>, 1) != 0 certified by an explicit error bound (lcert files, src/lcert_census.py)
  e2b_Lcert        L(E_2b, 1) != 0 certified the same way; rank 0 of E_2b alone excludes the fiber
  covering_<c>     covering-class exclusion via 5-curve Selmer + good-prime sieve and rank-0
                   E_+, E_- (torsion 8), or 2UV-twisted E_tr / Galois anti-trace E_tr^{(-1)}
                   (torsion 4; docs/math/covering-exclusions.md). Legacy R-017/R-018/R-019
                   untwisted e_tr rows (omitting the sqfree(2UV) quadratic twist; Cycle 14
                   erratum) are excluded by default unless --include-legacy-etr is passed.
  covering_<c>_Lcert  L(E_<c>, 1) != 0 certified by src/lcert_census.py on a fiber whose covering
                   data confirms other_classes == 0 (docs/math/covering-exclusions.md)
  covering_qc_<f>  2-torsion translated bielliptic quadratic Chabauty + Mordell-Weil sieve on
                   covering curve X_pm, X_puv, or X_muv (src/covering_qc.py, guarded by
                   other_classes == 0; docs/math/covering-bielliptic-qc.md)
  covering_qc_proved_<f>  the same with proved root counts on every residue disk
                   (src/covering_qc_proved.py; docs/math/covering-qc-root-counts.md and
                   docs/math/covering-qc-local-sets.md), guarded by other_classes == 0
  t2_qc_<pair>     unified X = T^2 quadratic Chabauty + C_{U,V,W}(F_ell) Mordell-Weil sieve on a
                   rank-1 pair in {uv, uw, vw, e2a} (src/t2_qc.py, unconditional on C_{U,V,W};
                   docs/math/covering-bielliptic-qc.md)
  cross_qc_<pair>  4-translate pole-at-T=0 cross-curve quadratic Chabauty pairing E_+ or E_- with
                   E_ij (or E_2b) (src/cross_qc.py, guarded by other_classes == 0)
  dual_t2_qc_<p>   unconditional pole-at-T=0 quadratic Chabauty pairing E_ij with E_2b
                   (src/cross_qc.py, unconditional on C_{U,V,W})
  pair_<p>_magma, covering_<c>_magma   rank 0 from Magma's 2-power isogeny descent [fisher2015]
               (src/magma_descent.py), with the required torsion on the curve itself (covering
               curves also need other_classes == 0). Magma is closed source: results that rest
               on these tests are CONDITIONAL until a second system confirms them.
  pair_<p>_theta4, covering_<c>_theta4   rank 0 from Fisher's Theta_4 pairing (8-descent) checked
               exactly from a certificate by src/fisher_theta4.py [fisher2015], with the required
               torsion on the curve itself (covering curves also need other_classes == 0); unconditional

Inputs are passed as file paths; a missing file simply contributes nothing.

    PYTHONPATH=src python3 src/fiber_status.py M1 M2 OUT.csv --e3-census F --e3-lvalues F \\
        --pair-census F --e2-census F --pair-lvalues F [F ...] --isogeny-rank F [F ...] \\
        --lcert F [F ...] --covering F [F ...] --covering-qc F [F ...] --t2-qc F [F ...] \\
        --cross-qc F [F ...] --magma-descent F [F ...] --theta4 F [F ...]
"""
import argparse
import csv
import json
import os

from fiber_curves import fibers

# Historical R-018 / R-019 certified L-value CSVs whose e_tr rows used the pre-Cycle-14 untwisted model.
LEGACY_UNTWISTED_ETR_LCERT = frozenset({
    "covering_lcert_m101_150.csv",
    "covering_lcert_r019_m101_150.csv",
})


def _rows(path):
    if not path or not os.path.exists(path):
        return []
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def collect(m1, m2, e3_census=None, e3_lvalues=None, pair_census=None, e2_census=None, pair_lvalues=(),
            isogeny_rank=(), lcert=(), covering=(), covering_qc=(), t2_qc=(), cross_qc=(),
            magma_descent=(), ignore_legacy_etr=True, covering_qc_proved=(), theta4=()):
    """Map (m, n) -> sorted list of test names that settle the fiber."""
    tests = {mn: set() for mn in fibers(m1, m2)}

    def add(m, n, name):
        if (m, n) in tests:
            tests[(m, n)].add(name)

    if e3_census and os.path.exists(e3_census):
        with open(e3_census) as f:
            census = json.load(f)
        for k, (tors, lo, up, _) in census.items():
            if tors == 4 and lo == 0 and up == 0:
                add(*map(int, k.split(",")), "e3_descent")
    for r in _rows(e3_lvalues):
        if r["L1_zero"] == "False":
            add(int(r["m"]), int(r["n"]), "e3_lvalue")
    for r in _rows(pair_census):
        for p in r["excluded_by"].split():
            add(int(r["m"]), int(r["n"]), f"pair_{p}")
    for r in _rows(e2_census):
        if "e2b" in r["excluded_by"].split():
            add(int(r["m"]), int(r["n"]), "e2b_descent")
    for path in pair_lvalues:
        for r in _rows(path):
            if r["L1_zero"] == "False":
                add(int(r["m"]), int(r["n"]), f"pair_{r['pair']}_L")
    for path in isogeny_rank:
        for r in _rows(path):
            if r["rank0"] == "True":
                name = "e2b_iso" if r["curve"] == "e2b" else f"pair_{r['curve']}_iso"
                add(int(r["m"]), int(r["n"]), name)
    covering_ok = set()
    for path in covering:
        for r in _rows(path):
            mn = (int(r["m"]), int(r["n"]))
            if r.get("other_classes") == "0":
                covering_ok.add(mn)
            if r["excluded"] == "True":
                is_legacy = ignore_legacy_etr and ("e_tr_m1_torsion" not in r)
                for c in r["excluded_by"].split():
                    if is_legacy and c == "e_tr":
                        continue
                    add(mn[0], mn[1], f"covering_{c}")
    for path in lcert:
        is_legacy_lcert = ignore_legacy_etr and (os.path.basename(path) in LEGACY_UNTWISTED_ETR_LCERT)
        for r in _rows(path):
            if r["certified"] == "True":
                m, n, c = int(r["m"]), int(r["n"]), r["curve"]
                if is_legacy_lcert and c == "e_tr":
                    continue
                if c in ("e_plus", "e_minus", "e_tr", "e_tr_m1"):
                    if (m, n) in covering_ok:
                        add(m, n, f"covering_{c}_Lcert")
                elif c == "e2b":
                    add(m, n, "e2b_Lcert")
                else:
                    add(m, n, f"pair_{c}_Lcert")
    for path in covering_qc:
        for r in _rows(path):
            if r["excluded"] == "True" and r.get("family"):
                m, n = int(r["m"]), int(r["n"])
                if (m, n) in covering_ok:
                    add(m, n, f"covering_qc_{r['family']}")
    for path in covering_qc_proved:
        for r in _rows(path):
            if r["excluded"] == "True" and r["final_surv"] == "0" and (int(r["m"]), int(r["n"])) in covering_ok:
                add(int(r["m"]), int(r["n"]), f"covering_qc_proved_{r['family']}")
    for path in t2_qc:
        for r in _rows(path):
            if r["excluded"] == "True" and r.get("pair"):
                add(int(r["m"]), int(r["n"]), f"t2_qc_{r['pair']}")
    for path in cross_qc:
        for r in _rows(path):
            if r["excluded"] == "True" and r.get("mode") and r.get("pair"):
                m, n, mode, pair = int(r["m"]), int(r["n"]), r["mode"], r["pair"]
                if mode == "dual_t2":
                    add(m, n, f"dual_t2_qc_{pair}")
                elif mode in ("cross", "cross_2b") and (m, n) in covering_ok:
                    prefix = "cross_qc" if mode == "cross" else "cross_2b_qc"
                    add(m, n, f"{prefix}_{pair}")
    for path in magma_descent:
        for r in _rows(path):
            if r.get("status") != "ok" or r["rank_bound"] != "0" or r["torsion"] != r["required_torsion"]:
                continue
            m, n, c = int(r["m"]), int(r["n"]), r["curve"]
            if c in ("uv", "uw", "vw"):
                add(m, n, f"pair_{c}_magma")
            elif (m, n) in covering_ok:
                add(m, n, f"covering_{c}_magma")
    for path in theta4:
        for r in _rows(path):
            if r.get("status") != "ok" or r["theta4"] != "1" or r["rank_bound"] != "0" or r["torsion"] != r["required_torsion"]:
                continue
            m, n, c = int(r["m"]), int(r["n"]), r["curve"]
            if c in ("uv", "uw", "vw"):
                add(m, n, f"pair_{c}_theta4")
            elif (m, n) in covering_ok:
                add(m, n, f"covering_{c}_theta4")
    return {mn: sorted(t) for mn, t in tests.items()}


def summary(status):
    settled = sum(1 for t in status.values() if t)
    return {"fibers": len(status), "settled": settled, "open": len(status) - settled}


def main():
    a = argparse.ArgumentParser()
    a.add_argument("m1", type=int)
    a.add_argument("m2", type=int)
    a.add_argument("out")
    a.add_argument("--e3-census")
    a.add_argument("--e3-lvalues")
    a.add_argument("--pair-census")
    a.add_argument("--e2-census")
    a.add_argument("--pair-lvalues", nargs="*", default=[])
    a.add_argument("--isogeny-rank", nargs="*", default=[])
    a.add_argument("--lcert", nargs="*", default=[])
    a.add_argument("--covering", nargs="*", default=[])
    a.add_argument("--covering-qc", nargs="*", default=[])
    a.add_argument("--covering-qc-proved", nargs="*", default=[])
    a.add_argument("--t2-qc", nargs="*", default=[])
    a.add_argument("--cross-qc", nargs="*", default=[])
    a.add_argument("--magma-descent", nargs="*", default=[])
    a.add_argument("--theta4", nargs="*", default=[])
    a.add_argument("--include-legacy-etr", action="store_true",
                   help="Include retracted pre-Cycle-14 untwisted e_tr rows (for historical reproduction only)")
    x = a.parse_args()
    status = collect(x.m1, x.m2, x.e3_census, x.e3_lvalues, x.pair_census, x.e2_census, x.pair_lvalues,
                     x.isogeny_rank, x.lcert, x.covering, x.covering_qc, x.t2_qc, x.cross_qc,
                     magma_descent=x.magma_descent, ignore_legacy_etr=not x.include_legacy_etr,
                     covering_qc_proved=x.covering_qc_proved, theta4=x.theta4)
    with open(x.out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["m", "n", "settled_by"])
        for (m, n), t in sorted(status.items()):
            w.writerow([m, n, " ".join(t)])
    print(summary(status))


if __name__ == "__main__":
    main()
