"""src/modular_scan.py reproduces the classical divisibility conditions (lean/PerfectCuboid/Div*.lean)."""
import pytest

pytest.importorskip("numpy")
from modular_scan import scan


def test_known_conditions():
    # an edge is divisible by 3, 5, 7, 11 and 19
    for q in (3, 5, 7, 11, 19):
        assert scan(q)["edge"]
    # 13 divides an edge or the space diagonal, and no edge alone is forced
    r = scan(13)
    assert r["edge_g"] and not r["edge"]
    # 17, 29 and 37 divide one of the seven lengths, not necessarily an edge or g
    for q in (17, 29, 37):
        r = scan(q)
        assert r["any"] and not r["edge_g"]
    # no condition mod 23 or 31
    for q in (23, 31):
        r = scan(q)
        assert not (r["edge"] or r["edge_g"] or r["any"])
