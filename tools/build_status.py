"""Write the current fiber-status tables (m, n, settled_by) that the site figures are drawn from.

usage: python3 tools/build_status.py OUT_DIR

Writes status_m2_100.csv, status_m101_150.csv, status_m151_250.csv and status_m251_300.csv. The inputs of each range are
the ones its count tests use (tests/test_r045_counts.py, tests/test_r034_counts.py,
tests/test_r042_counts.py), so the figures and the tested counts cannot drift apart.
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]

from test_r020_counts import _r020_status
from test_r030_counts import EXTRA
from test_r034_counts import PROVED
from test_r042_counts import status as _status_151_250
from test_r045_counts import status as _status_2_100


def _add_tag(status, key, tag):
    """Append tag to status[key] whether status stores lists or sets."""
    cur = status.get(key)
    if cur is None:
        status[key] = [tag]
    elif isinstance(cur, set):
        cur.add(tag)
    elif tag not in cur:
        cur.append(tag)


def _overlay_excl(status, path, tag, key="excluded", tag_fn=None, m_lo=None, m_hi=None):
    """Add tag (or tag_fn(row)) to status[(m, n)] for every row where row[key] == 'True'."""
    p = ROOT / path
    if not p.exists():
        return
    with open(p, newline="") as f:
        for r in csv.DictReader(f):
            if r.get(key) == "True":
                m = int(r["m"])
                if (m_lo is not None and m < m_lo) or (m_hi is not None and m > m_hi):
                    continue
                t = tag_fn(r) if tag_fn else tag
                _add_tag(status, (m, int(r["n"])), t)


def _overlay_qc_proved(status, path, covering_csv):
    """Add covering_qc_proved_<family> for every excluding row (final_surv 0) of a covering-QC file whose
    fiber has other_classes == 0 in the covering census, as src/fiber_status.py does."""
    p, c = ROOT / path, ROOT / covering_csv
    if not p.exists():
        return
    with open(c, newline="") as f:
        ok = {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f) if r.get("other_classes") == "0"}
    with open(p, newline="") as f:
        for r in csv.DictReader(f):
            k = (int(r["m"]), int(r["n"]))
            if r.get("excluded") == "True" and r.get("final_surv") == "0" and k in ok and k in status:
                _add_tag(status, k, f"covering_qc_proved_{r['family']}")


def _lcert_tag(r):
    c = (r.get("curve") or "").strip()
    if c == "e2b":
        return "e2b_Lcert"
    if c in ("uv", "uw", "vw"):
        return f"pair_{c}_Lcert"
    return f"covering_{c}_Lcert"


def _status_251_300():
    """Build status dict for 251 <= m <= 300 from the Stage 1-5 and lcert CSVs."""
    st = {}
    with open(ROOT / "data/census/fiber_census_m251_300.csv", newline="") as f:
        for r in csv.DictReader(f):
            k = (int(r["m"]), int(r["n"]))
            st[k] = ["e3_descent"] if r.get("rank_upper") == "0" else []
    p_pair = ROOT / "data/census/pair_census_m251_300.csv"
    if p_pair.exists():
        with open(p_pair, newline="") as f:
            for r in csv.DictReader(f):
                k = (int(r["m"]), int(r["n"]))
                for c in ("uv", "uw", "vw"):
                    if r.get(f"{c}_rank_upper") == "0":
                        _add_tag(st, k, f"pair_{c}")
    p_e2 = ROOT / "data/census/e2_census_m251_300.csv"
    if p_e2.exists():
        with open(p_e2, newline="") as f:
            for r in csv.DictReader(f):
                if r.get("e2b_rank_upper") == "0":
                    _add_tag(st, (int(r["m"]), int(r["n"])), "e2b_descent")
    _overlay_excl(
        st,
        "data/census/isogeny_rank_m251_300.csv",
        "iso",
        key="rank0",
        tag_fn=lambda r: "e2b_iso" if r.get("curve") == "e2b" else f"pair_{r.get('curve','')}_iso",
    )
    _overlay_excl(st, "data/census/covering_m251_300.csv", "covering_descent", key="excluded")
    _overlay_excl(st, "data/lvalues/lcert_m251_300.csv", "lcert", key="certified", tag_fn=_lcert_tag)
    return st


def write(status, path):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["m", "n", "settled_by"])
        for (m, n), tests in sorted(status.items()):
            w.writerow([m, n, " ".join(sorted(tests))])


T2_PROVED = ("data/census/t2_qc_proved_c30_m2_300.csv", "data/census/t2_qc_proved_c31g_m201_250.csv", "data/census/t2_qc_proved_c31h_m101_200.csv", "data/census/t2_qc_proved_c30fix_m2_300.csv",
             "data/census/t2_qc_proved_c31_m251_300.csv", "data/census/t2_qc_proved_c31c_m251_300.csv",
             "data/census/t2_qc_proved_c31d_m101_200.csv",
             "data/census/t2_qc_proved_c31e_m251_300.csv",
             "data/census/t2_qc_proved_c31d_m251_300.csv",
             "data/census/t2_qc_proved_c31d_m151_200.csv")


def _overlay_t2_proved(status, m_lo, m_hi):
    """Cycle 30 (interim): tag t2_qc_proved on fibers whose t2 exclusion was rerun with proved root counts."""
    for p in T2_PROVED:
        _overlay_excl(status, p, "t2_qc_proved", m_lo=m_lo, m_hi=m_hi)


CROSS_PROVED = ("data/census/cross_qc_proved_c30_m2_300.csv", "data/census/cross_qc_proved_c30_131_96_m101_150.csv", "data/census/cross_qc_proved_c30k_m201_300.csv", "data/census/cross_qc_proved_c31_m151_250.csv",
                "data/census/cross_qc_proved_c31_m101_150.csv",
                "data/census/cross_qc_proved_c31d_m151_200.csv",
                "data/census/cross_qc_proved_c31_m251_300.csv",
                "data/census/cross_qc_proved_c31d_m251_300.csv", "data/census/cross_qc_proved_c31f_m101_200.csv", "data/census/cross_qc_proved_c31e_m251_300.csv", "data/census/cross_qc_proved_c31h_m101_200.csv")
H_QC = ("data/census/h_qc_c30c_32_15_m2_100.csv", "data/census/h_qc_c30c_m151_200.csv", "data/census/h_qc_c30c_m201_250.csv")


def _overlay_c30_proved(status, m_lo, m_hi):
    """Cycle 30 (interim): cross_qc rows rerun with proved root counts, and quadratic Chabauty on the
    genus-2 quotient H (src/h_qc.py); tags cross_qc_proved and h_qc."""
    for p in CROSS_PROVED:
        _overlay_excl(status, p, "cross_qc_proved", m_lo=m_lo, m_hi=m_hi)
    for p in H_QC:
        _overlay_excl(status, p, "h_qc", m_lo=m_lo, m_hi=m_hi)


def _overlay_theta4(status, path, covering_csv):
    """Rank 0 from Fisher's Theta_4 pairing, checked exactly by src/fisher_theta4.py (as src/fiber_status.py --theta4)."""
    with open(ROOT / covering_csv, newline="") as f:
        ok = {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f) if r.get("other_classes") == "0"}
    with open(ROOT / path, newline="") as f:
        for r in csv.DictReader(f):
            if r["status"] == "ok" and r["theta4"] == "1" and r["rank_bound"] == "0" and r["torsion"] == r["required_torsion"]:
                mn, c = (int(r["m"]), int(r["n"])), r["curve"]
                if c in ("uv", "uw", "vw"):
                    _add_tag(status, mn, f"pair_{c}_theta4")
                elif mn in ok:
                    _add_tag(status, mn, f"covering_{c}_theta4")


def _overlay_vw_iso(status, path, m_lo=None, m_hi=None):
    """Cycle 30 (interim): E_VW rank 0 through its isogeny class (src/isogeny_rank.py), tag pair_vw_iso."""
    _overlay_excl(status, path, "pair_vw_iso", key="rank0", m_lo=m_lo, m_hi=m_hi)


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    s_2_100 = _status_2_100()
    for p, tag in (
        ("data/census/cross_qc_c27_m2_100.csv", "cross_qc_c27"),
        ("data/census/cross_qc_c27_retry_m2_100.csv", "cross_qc_c27"),
        ("data/census/cross_qc_c27_96_89_m2_100.csv", "cross_qc_c27"),
        ("data/census/cross_qc_c27_85_66_m2_100.csv", "cross_qc_c27"),
        # cross_qc_e2b_c27_32_15_m2_100.csv is not overlaid: no code in src/ reproduces it. Cycle 30's
        # rerun (cross_qc_e2b_c30_32_15_m2_100.csv, mode cross_2b) is not overlaid either: src/cross_qc.py
        # counts roots of truncated series, without the proved tail bounds of covering-qc-root-counts.md.
        ("data/census/t2_qc_c27_m2_100.csv", "t2_qc_c27"),
        ("data/census/t2_qc_c27_ell25k_m2_100.csv", "t2_qc_c27"),
        ("data/census/t2_qc_c27_magma3_m2_100.csv", "t2_qc_c27"),
        ("data/census/t2_qc_c27_67_20_m2_100.csv", "t2_qc_c27"),
    ):
        _overlay_excl(s_2_100, p, tag)
    _overlay_t2_proved(s_2_100, 2, 100)
    _overlay_c30_proved(s_2_100, 2, 100)
    _overlay_theta4(s_2_100, "data/census/fisher_theta4_c30_m2_100.csv", "data/census/covering_m2_100.csv")
    write(s_2_100, out / "status_m2_100.csv")

    s_101_150 = _r020_status(extra_lcert=EXTRA, covering_qc_proved=PROVED)
    _overlay_excl(s_101_150, "data/census/t2_qc_m101_150.csv", "t2_qc")
    _overlay_excl(s_101_150, "data/census/t2_qc_r020_m101_150.csv", "t2_qc")
    _overlay_excl(s_101_150, "data/census/cross_qc_r020_m101_150.csv", "cross_qc")
    _overlay_excl(s_101_150, "data/lvalues/lcert_c27_136_135_m101_150.csv", "lcert", key="certified", tag_fn=_lcert_tag)
    _overlay_excl(s_101_150, "data/census/cross_qc_c27_cond_m101_200.csv", "cross_qc_c27")
    # Cycle 30 (interim): gated by tests/test_c30_covering_qc_gate.py.
    _overlay_qc_proved(s_101_150, "data/census/covering_qc_proved_c30c_m101_150.csv", "data/census/covering_m101_150.csv")
    _overlay_qc_proved(s_101_150, "data/census/covering_qc_proved_c30e_m101_150.csv", "data/census/covering_m101_150.csv")
    _overlay_t2_proved(s_101_150, 101, 150)
    _overlay_c30_proved(s_101_150, 101, 150)
    _overlay_vw_iso(s_101_150, "data/census/isogeny_rank_vw_c30a_m101_150.csv")
    write(s_101_150, out / "status_m101_150.csv")

    s_151_250 = _status_151_250()
    _overlay_excl(s_151_250, "data/census/t2_qc_c27_m101_200.csv", "t2_qc_c27")
    _overlay_excl(s_151_250, "data/census/t2_qc_c28_untried_m2_300.csv", "t2_qc_c27", m_lo=151, m_hi=250)
    _overlay_excl(s_151_250, "data/census/cross_qc_c28_untried_m2_300.csv", "cross_qc_c27", m_lo=151, m_hi=250)
    _overlay_excl(s_151_250, "data/census/cross_qc_c29_166_133_m101_200.csv", "cross_qc_c27", m_lo=151, m_hi=250)
    _overlay_excl(s_151_250, "data/census/t2_qc_c29_nearmiss_m201_300.csv", "t2_qc_c27", m_lo=151, m_hi=250)
    # Cycle 30 (interim): gated by tests/test_c30_covering_qc_gate.py.
    for batch in ("c30_m151_200", "c30_m201_250", "c30b_m201_250", "c30c_m151_200", "c30c_m201_250", "c30d_m151_200", "c30d_m201_250", "c30e_m151_200", "c30e_m201_250", "c30f_m201_250", "c30g_m151_200", "c30g_m201_250", "c30h_186_29_m151_200", "c30i_m151_200", "c30j_m151_200", "c30k_m151_200", "c30k_m201_250", "c31a_m201_250", "c31i_m151_200"):
        _overlay_qc_proved(s_151_250, f"data/census/covering_qc_proved_{batch}.csv", "data/census/covering_m151_250.csv")
    _overlay_t2_proved(s_151_250, 151, 250)
    _overlay_c30_proved(s_151_250, 151, 250)
    _overlay_vw_iso(s_151_250, "data/census/isogeny_rank_vw_c30a_m151_250.csv")
    _overlay_excl(s_151_250, "data/lvalues/lcert_vw_c30_m151_250.csv", "lcert", key="certified", tag_fn=_lcert_tag)
    _overlay_excl(s_151_250, "data/lvalues/lcert_vw_c31_m151_250.csv", "lcert", key="certified", tag_fn=_lcert_tag)
    _overlay_excl(s_151_250, "data/lvalues/lcert_c31d_m151_200.csv", "lcert", key="certified", tag_fn=_lcert_tag)
    # Seventh batch of the large L-value run (R-051): (248, 153) by E_UV, and a second proof of (179, 146).
    _overlay_excl(s_151_250, "data/lvalues/lcert_c18_batch7_m151_250.csv", "lcert", key="certified", tag_fn=_lcert_tag)
    write(s_151_250, out / "status_m151_250.csv")

    s_251_300 = _status_251_300()
    _overlay_excl(s_251_300, "data/census/t2_qc_c28_untried_m2_300.csv", "t2_qc_c27", m_lo=251, m_hi=300)
    _overlay_excl(s_251_300, "data/census/cross_qc_c28_untried_m2_300.csv", "cross_qc_c27", m_lo=251, m_hi=300)
    _overlay_excl(s_251_300, "data/census/t2_qc_c29_nearmiss_m201_300.csv", "t2_qc_c27", m_lo=251, m_hi=300)
    for batch in ("c30_m251_300", "c30b_m251_300", "c30c_m251_300", "c30d_m251_300", "c30e_m251_300", "c30f_m251_300", "c30k_m251_300", "c31c_m251_300", "c31e_m251_300"):
        _overlay_qc_proved(s_251_300, f"data/census/covering_qc_proved_{batch}.csv", "data/census/covering_m251_300.csv")
    _overlay_t2_proved(s_251_300, 251, 300)
    _overlay_c30_proved(s_251_300, 251, 300)
    _overlay_vw_iso(s_251_300, "data/census/isogeny_rank_vw_c30a_m251_300.csv")
    _overlay_excl(s_251_300, "data/lvalues/lcert_vw_c30_m251_300.csv", "lcert", key="certified", tag_fn=_lcert_tag)
    _overlay_excl(s_251_300, "data/lvalues/lcert_c31_m251_300.csv", "lcert", key="certified", tag_fn=_lcert_tag)
    _overlay_excl(s_251_300, "data/lvalues/lcert_c31b_m251_300.csv", "lcert", key="certified", tag_fn=_lcert_tag)
    write(s_251_300, out / "status_m251_300.csv")


if __name__ == "__main__":
    main(*sys.argv[1:])
