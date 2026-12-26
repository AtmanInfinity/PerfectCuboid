"""Tests for the opposite-edge projection certificates (R-046).

Verifies:
1. All 11 split 2-isogeny graph certificates in data/opposite_edge/ pass the
   repository verifier src/descent_cert.py:verify_isogeny_graph_certificate and
   match data/opposite_edge/verifier_summary.json.
2. All 8 rank-0 ratios have torsion order 8 (by exact F_p counts and visible
   torsion points) and no rational point with 0 < Z < H^2.
3. Both rank-1 generators (32:255:257, 15:8:17) lie on the original curves and
   have infinite order with torsion order 8 in PARI/GP 2.19.1.
4. The elliptic K3 surface Y^2 = X(X+1)(X+t^4) has c4 = 16(t^8 - t^4 + 1) and
   disc = 16 t^8 (t - 1)^2 (t + 1)^2 (t^2 + 1)^2, and the infinite positive-rank
   specialization family satisfies its polynomial identities and mod-13/mod-31
   non-torsion checks.

Run: PYTHONPATH=src python3 -m pytest tests/test_opposite_edge_certificates.py -v
"""

from __future__ import annotations

import json
import math
from fractions import Fraction
from pathlib import Path

import pytest
import sympy as sp

from descent_cert import verify_isogeny_graph_certificate
from fiber_curves import new_pari
from opposite_edge_curve import (
    coefficients,
    point_count,
    torsion_controls,
    visible_torsion,
)
from ratio_descent import RATIOS
from verify_ratio_certificates import verify_record

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data" / "opposite_edge"


@pytest.fixture(scope="module")
def pari():
    return new_pari(64 * 10**6, 38)


def test_all_eleven_certificates_verify_and_match_summary():
    summary = json.loads((DATA_DIR / "verifier_summary.json").read_text(encoding="utf-8"))
    rows = summary["rows"] if isinstance(summary, dict) else summary
    by_ratio = {tuple(r["ratio"]): r for r in rows}
    assert set(by_ratio) == set(RATIOS)

    rank0_ratios = []
    for ratio in RATIOS:
        h, k, ell = ratio
        path = DATA_DIR / f"ratio_{h}_{k}_{ell}.json"
        record = json.loads(path.read_text(encoding="utf-8"))
        assert record["ratio"] == list(ratio)
        assert verify_isogeny_graph_certificate(record["certificate"]) is True
        checked = verify_record(record)
        assert checked["verified"] is True
        assert checked["rank_upper"] == by_ratio[ratio]["rank_upper"]
        assert checked["isogeny_path"] == by_ratio[ratio]["isogeny_path"]
        if checked["rank_upper"] == 0:
            rank0_ratios.append(ratio)

    assert len(rank0_ratios) == 8
    assert rank0_ratios == [
        (3, 4, 5),
        (4, 3, 5),
        (5, 12, 13),
        (12, 5, 13),
        (8, 15, 17),
        (16, 63, 65),
        (64, 1023, 1025),
        (128, 4095, 4097),
    ]


def test_rank0_torsion_bounds_and_open_interval_empty():
    for h, k, ell in RATIOS[:8]:
        controls = torsion_controls(h, k, ell)
        (p, cp), (q, cq) = controls
        assert p < q
        assert math.gcd(cp, cq) == 8
        assert cp % q != 0 and cq % p != 0
        assert point_count(h, k, ell, p) == cp
        assert point_count(h, k, ell, q) == cq

        pts = visible_torsion(h, k, ell)
        assert len(pts) == 8
        finite_z = [pt[0] for pt in pts if pt is not None]
        assert all(not (0 < z < h * h) for z in finite_z)


def test_rank1_generators_and_torsion(pari):
    for h, k, ell in [(32, 255, 257), (15, 8, 17)]:
        rec = json.loads((DATA_DIR / f"generator_{h}_{k}_{ell}.json").read_text(encoding="utf-8"))
        assert rec["ratio"] == [h, k, ell]
        assert rec["rank"] == 1
        assert rec["coefficients"] == coefficients(h, k, ell)
        assert rec["unconditional_basis_reported"] is True
        assert rec["automatic_saturation"] is True

        x = Fraction(rec["generator"][0])
        y = Fraction(rec["generator"][1])
        _, a, _, b, _ = coefficients(h, k, ell)
        assert y * y == x * (x * x + a * x + b)

        e = pari.ellinit([0, a, 0, b, 0])
        pt = pari(f"[{x}, {y}]")
        assert int(pari.ellisoncurve(e, pt)) == 1
        assert int(pari.ellorder(e, pt)) == 0
        assert int(pari.elltors(e)[0]) == 8


def test_k3_surface_and_infinite_positive_rank_family(pari):
    t, m = sp.symbols("t m")
    a2, a4 = 1 + t**4, t**4
    b2, b4, b8 = 4 * a2, 2 * a4, -(a4**2)
    assert sp.simplify((b2**2 - 24 * b4) - 16 * (t**8 - t**4 + 1)) == 0
    assert sp.simplify((-(b2**2) * b8 - 8 * b4**3) - 16 * t**8 * (t - 1) ** 2 * (t + 1) ** 2 * (t**2 + 1) ** 2) == 0

    t_expr = (1 + 2 * m) / (1 - m**2)
    z_expr = 1 + m * t_expr
    assert sp.simplify(z_expr**2 - (t_expr**2 - t_expr + 1)) == 0
    assert sp.simplify((t_expr * (t_expr + 1) * z_expr) ** 2 - t_expr * (t_expr + 1) * (t_expr + t_expr**4)) == 0

    counts = {}
    for p in (13, 31):
        tp = (8 * pow(3, -1, p)) % p
        t4 = pow(tp, 4, p)
        cnt = 1
        for x in range(p):
            rhs = (x * (x + 1) * (x + t4)) % p
            cnt += 1 if rhs == 0 else 2 if pow(rhs, (p - 1) // 2, p) == 1 else 0
        counts[p] = cnt
    assert counts == {13: 16, 31: 40}
    assert math.gcd(counts[13], counts[31]) == 8

    t31 = (8 * pow(3, -1, 31)) % 31
    t4_31 = pow(t31, 4, 31)
    z31 = (1 + pow(2, -1, 31) * t31) % 31
    y31 = (t31 * (t31 + 1) * z31) % 31
    e31 = pari.ellinit([pari.Mod(0, 31), pari.Mod((1 + t4_31) % 31, 31), pari.Mod(0, 31), pari.Mod(t4_31, 31), pari.Mod(0, 31)])
    p31 = pari(f"[Mod({t31}, 31), Mod({y31}, 31)]")
    p31_8 = pari.ellmul(e31, p31, 8)
    assert [int(p31_8[0].lift()), int(p31_8[1].lift())] == [18, 20]
