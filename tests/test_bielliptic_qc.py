"""Known-answer tests for src/bielliptic_qc.py on Bianchi's Example 6.3, C: y^2 = x^6 + x^2 + 1 (C(Q) has exactly 8 points,
Wetherell), at p = 11 (ordinary for both quotients, no Weierstrass disks). W^1 = {0, log 2}, W^2 = {-log 2, -2 log 2}.

Every rational point must appear as a root in its residue disk:
- (+-1/2, +-9/8): disks x = 6 and x = 5 (mod 11), T = -1/2, with rho_1 = log 2;
- (0, +-1): x = 0 disks, T = 0, rho_2 = -log 2;   - the two points at infinity: T = 0, rho_1 = log 2.
"""
import pytest

from fiber_curves import new_pari


@pytest.fixture(scope="module")
def setup():
    from bielliptic_qc import BiellipticQC

    pari, p = new_pari(10**9, 38), 11
    G1 = pari.ellrank(pari.ellinit([0, 0, 0, 1, 1]))[3][0]
    qc = BiellipticQC(pari, 0, 1, 1, p, n=12, terms=18, gens={1: G1, 2: [0, 1]})
    log2 = pari.log(2 + pari(f"O({p}^{qc.n})"))
    return pari, p, qc, log2


def _has_root(pari, p, roots, value, k=6):
    return any((r - value).valuation(p) >= k for r in roots)


def test_affine_rational_points_are_roots(setup):
    pari, p, qc, log2 = setup
    for x0, y0 in ((6, 9 * pow(8, -1, 11) % 11), (5, 9 * pow(8, -1, 11) % 11)):
        s = qc.rho_series(1, "affine", (x0, y0))
        _, roots = qc.roots(s, log2)
        assert _has_root(pari, p, roots, pari(-1) / 2)


def test_trivial_points_are_roots(setup):
    pari, p, qc, log2 = setup
    for y0 in (1, 10):
        _, roots = qc.roots(qc.rho_series(2, "zero", (0, y0)), -log2)
        assert _has_root(pari, p, roots, 0)
    for s in (1, -1):
        _, roots = qc.roots(qc.rho_series(1, "inf", s), log2)
        assert _has_root(pari, p, roots, 0)


def test_pari_type_is_a_gen_not_a_str():
    """Regression (2026-12-17): pari.type(x) returns a PARI Gen; `pari.type(x) in ("t_INT", ...)` is False even for an
    integer, which silently skipped the torsion branch. Always compare str(pari.type(x))."""
    pari = new_pari(10**7, 38)
    assert (pari.type(pari(0)) in ("t_INT", "t_FRAC")) is False
    assert str(pari.type(pari(0))) in ("t_INT", "t_FRAC")


def test_quasi_parallelogram_matches_direct(setup):
    """rho_series with use_qpl=True matches direct Pi+Q, Pi-Q evaluation coefficient-for-coefficient."""
    pari, p, qc, _ = setup
    for label, kind, data in qc.disks(use_symmetry=True):
        if kind != "affine":
            continue
        for i in qc.which_rho(kind):
            fast = qc.rho_series(i, kind, data, use_qpl=True)
            ref = qc.rho_series(i, kind, data, use_qpl=False)
            for k in range(qc.terms - 1):
                d = fast.polcoef(k) - ref.polcoef(k)
                assert d == 0 or int(pari.valuation(d, p)) >= qc.n, (label, i, k, d)


def test_disks_symmetry_invariance(setup):
    """disks(use_symmetry=True) emits ~1/4 of the disks and rho matches across (+-x0, +-y0) orbits."""
    pari, p, qc, _ = setup
    full = qc.disks(use_symmetry=False)
    sym = qc.disks(use_symmetry=True)
    assert len(sym) < len(full) and len(full) <= 4 * len(sym)
    for _, kind, data in sym:
        if kind != "affine":
            continue
        x0, y0 = data
        base = qc.rho_series(1, kind, (x0, y0))
        # (x, -y) fixes the disk coordinate T; (-x, +-y) sends x0 + pT to (p - x0) + p(-1 - T)
        for alt, T_map in (((x0, (-y0) % p), pari("T")),
                           (((-x0) % p, y0), pari("-1 - T")),
                           (((-x0) % p, (-y0) % p), pari("-1 - T"))):
            other = qc.rho_series(1, kind, alt)
            other_0 = pari.subst(pari.truncate(other), "T", T_map).polcoef(0)
            d = base.polcoef(0) - other_0
            assert d == 0 or int(pari.valuation(d, p)) >= qc.n, (data, alt, d)

