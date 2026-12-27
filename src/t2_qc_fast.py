"""Unpinned fast wrapper for unified X = T^2 QC + C_{U,V,W} MW sieve.

Subclasses the ledger-pinned `T2QC` from `src/t2_qc.py` solely to override
`_lam_log_min` using `qc_eval.eval_formal_log_qp`, which reduces exact-rational
generator parameters `t_val = -R[0]/R[1]` into Q_p mod p^(prec+4) before calling
`pari.subst(pari.truncate(L), ...)`.

This fixes the rational coefficient blowup traced on `(152, 31)` in `t2_qc.py:311`
without modifying any ledger-pinned file, and exposes full CLI parity flags
(`--processes 0`, `--open`, `--skip-settled`, `--cheapest-first`, `--memory-gb`,
`--max-consecutive-failures`).
"""

from __future__ import annotations

import argparse
import csv
import time
from pathlib import Path

from fiber_curves import read_open_fibers, run_resumable
from qc_eval import cheapest_first_key, default_worker_count, eval_formal_log_qp
from t2_qc import (
    FIELDS,
    T2_PAIRS,
    T2QC,
    _on_timeout,
    build_t2_targets,
    choose_t2_primes,
    find_saturated_generator,
    new_pari,
    psi,
    read_fibers,
    sides,
    t2_curve,
    t2_mw_sieve,
)


class T2QCFast(T2QC):
    """`T2QC` with Q_p-reduced rational parameter substitution in `_lam_log_min`."""

    def _lam_log_min(self, i: int, Pm, m_use: int | None = None):
        pari, Em = self.pari, self.Em[i]
        m = m_use if m_use is not None else int(pari.ellcard(Em, self.p))
        R = pari.ellmul(Em, Pm, m) if m > 1 else Pm
        L, G = self.S[i]
        z = eval_formal_log_qp(pari, L, -R[0] / R[1], self.p, self.prec, var="t")
        ps = (2 * Pm[1] + Em[0] * Pm[0] + Em[2]) if m == 2 else psi(pari, Em, m, Pm)
        if str(pari.type(z)) == "t_SER" and int(pari.valuation(z, "T")) > 0:
            a, b = int(pari.valuation(z, "T")), int(pari.valuation(ps, "T"))
            if a != b:
                raise ValueError(f"singular orders differ: z={a}, psi={b}")
            Ta = pari("T") ** a
            lam_r = -2 * (self._slog(z / Ta) - eval_formal_log_qp(pari, G, z, self.p, self.prec, var="z"))
            return (lam_r + 2 * self._slog(ps / Ta)) / (m * m), z / m
        lam_r = -2 * (self._slog(z) - eval_formal_log_qp(pari, G, z, self.p, self.prec, var="z"))
        return (lam_r + 2 * self._slog(ps)) / (m * m), z / m


def prove_fiber_t2_fast(
    pari,
    m: int,
    n: int,
    pairs=T2_PAIRS,
    max_effort: int = 0,
    sat_B: int = 500,
    prec: int = 14,
    terms: int = 18,
    ell_max: int = 8000,
    max_primes_try: int = 2,
):
    """Attempt to exclude fiber (m, n) via `T2QCFast` + MW sieve."""
    t0 = time.time()
    U, V, W = sides(m, n)
    curve_cache = {}
    for nm in ("uv", "uw", "vw", "e2a"):
        _, Em, ch = t2_curve(pari, U, V, W, nm)
        u, G, eff = find_saturated_generator(pari, Em, max_effort=max_effort, sat_B=sat_B)
        curve_cache[nm] = (Em, ch, u, G, eff)

    avail = []
    for nm1, nm2 in pairs:
        Em1, ch1, u1, G1, e1 = curve_cache[nm1]
        Em2, ch2, u2, G2, e2 = curve_cache[nm2]
        if u1 != 1 or G1 is None or u2 != 1 or G2 is None:
            continue
        p_cands = choose_t2_primes(pari, U, V, W, Em1, Em2, limit=250, count=max_primes_try)
        if not p_cands:
            continue
        t_est, _ = build_t2_targets(pari, U, V, W, nm1, Em1, ch1, nm2, Em2, ch2, p_cands[0], prec, True)
        avail.append((len(t_est), p_cands[0], nm1, nm2, p_cands, G1, G2, max(e1, e2)))
    avail.sort(key=lambda x: (x[0], x[1]))

    best_row = None
    for _, _, nm1, nm2, p_cands, G1, G2, effort_used in avail:
        for p in p_cands:
            for cur_prec, cur_terms in ((prec, terms), (prec + 4, terms + 4)):
                try:
                    qc = T2QCFast(
                        pari, U, V, W, nm1, nm2, p=p, prec=cur_prec, terms=cur_terms,
                        sat_B=sat_B, gens={1: G1, 2: G2}, is_pythagorean=True,
                    )
                    M1, M2, surv, meta = qc.run_qc()
                    M1f, M2f, surv_f, used = t2_mw_sieve(qc, M1, M2, surv, ell_max=ell_max)
                    row = {
                        "m": m, "n": n, "pair": f"{nm1}_{nm2}", "p": p,
                        "prec": cur_prec, "terms": cur_terms, "sat_B": sat_B, "effort": effort_used,
                        "targets": meta["targets"], "raw_roots": meta["raw_roots"],
                        "init_surv": len(surv), "final_M1": M1f, "final_M2": M2f,
                        "final_surv": len(surv_f),
                        "sieve_primes": " ".join(str(x[0]) for x in used),
                        "seconds": round(time.time() - t0, 2),
                        "excluded": len(surv_f) == 0,
                        "note": "" if len(surv_f) == 0 else f"surv={len(surv_f)}",
                    }
                    if len(surv_f) == 0:
                        return row
                    best_row = row
                    break
                except ValueError as exc:
                    best_row = {
                        "m": m, "n": n, "pair": f"{nm1}_{nm2}", "p": p,
                        "prec": cur_prec, "terms": cur_terms, "sat_B": sat_B, "effort": effort_used,
                        "targets": "", "raw_roots": "", "init_surv": "",
                        "final_M1": "", "final_M2": "", "final_surv": "", "sieve_primes": "",
                        "seconds": round(time.time() - t0, 2), "excluded": False,
                        "note": str(exc)[:180],
                    }
                    if "precision" in str(exc) or "short" in str(exc):
                        continue
                    break
    if best_row is not None:
        return best_row
    return {
        "m": m, "n": n, "pair": "", "p": "", "prec": prec, "terms": terms, "sat_B": sat_B,
        "effort": max_effort, "targets": "", "raw_roots": "", "init_surv": "",
        "final_M1": "", "final_M2": "", "final_surv": "", "sieve_primes": "",
        "seconds": round(time.time() - t0, 2), "excluded": False, "note": "no_rank1_pair",
    }


def _work(job, max_effort: int = 0, sat_B: int = 500, ell_max: int = 8000):
    m, n = job
    pari = new_pari()
    return prove_fiber_t2_fast(pari, m, n, max_effort=max_effort, sat_B=sat_B, ell_max=ell_max)


def main():
    ap = argparse.ArgumentParser(description="Fast unpinned X = T^2 QC + MW sieve census.")
    ap.add_argument("fibers_csv", help="CSV with columns m,n")
    ap.add_argument("out_csv", help="Output CSV (resumable)")
    ap.add_argument("--processes", type=int, default=0, help="Worker count (0 = auto)")
    ap.add_argument("--effort", type=int, default=0)
    ap.add_argument("--sat-B", type=int, default=500)
    ap.add_argument("--ell-max", type=int, default=8000)
    ap.add_argument("--deadline", type=float, default=60.0)
    ap.add_argument("--open", dest="open_csv", default=None, help="Restrict jobs to open fibers CSV")
    ap.add_argument("--skip-settled", action="store_true", help="Skip rows already excluded in out_csv")
    ap.add_argument("--cheapest-first", action="store_true", help="Sort jobs by (v2(2*m*n), m^2+n^2)")
    ap.add_argument("--memory-gb", type=float, default=None, help="Optional RAM budget in GiB")
    ap.add_argument(
        "--max-consecutive-failures",
        "--max-failures-in-a-row",
        dest="max_failures_in_a_row",
        type=int,
        default=10,
        help="Abort after this many consecutive failures/timeouts (default: 10)",
    )
    args = ap.parse_args()

    jobs = read_fibers(args.fibers_csv)
    if args.open_csv:
        allowed = set(read_open_fibers(args.open_csv))
        jobs = [j for j in jobs if j in allowed]
    if args.skip_settled and Path(args.out_csv).exists():
        with open(args.out_csv, newline="") as f:
            settled = {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f) if r.get("excluded") == "True"}
        jobs = [j for j in jobs if j not in settled]
    if args.cheapest_first:
        jobs.sort(key=cheapest_first_key)

    procs = default_worker_count(args.processes, memory_gb=args.memory_gb)
    from functools import partial

    run_resumable(
        jobs,
        key=lambda j: f"{j[0]},{j[1]}",
        work=partial(_work, max_effort=args.effort, sat_B=args.sat_B, ell_max=args.ell_max),
        out=args.out_csv,
        fields=FIELDS,
        processes=procs,
        progress=5,
        deadline=args.deadline,
        on_timeout=_on_timeout,
        max_failures_in_a_row=args.max_failures_in_a_row,
    )


if __name__ == "__main__":
    main()
