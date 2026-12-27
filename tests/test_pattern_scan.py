"""Tests for tools/pattern_scan.py."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import pattern_scan as ps


def test_v2_and_empty_scan():
    assert ps.v2(1) == 0
    assert ps.v2(8) == 3
    assert ps.v2(-24) == 3
    rep = ps.scan_status({})
    assert rep["total"] == 0
    assert rep["open"] == 0


def test_scan_detects_pure_class():
    # Construct a synthetic dataset where m % 4 == 0 is always settled by 'e3', others OPEN
    status = {}
    for m in range(2, 120):
        for n in (1, 3):
            if m > n and (m - n) % 2 == 1:
                status[(m, n)] = {"e3"} if m % 4 == 0 else set()
    rep = ps.scan_status(status, min_support=10, top=10)
    assert rep["total"] == len(status)
    assert rep["open"] > 0
    # Expect (m,n) mod 4 with m%4==0 to appear as 100% pure for 'e3'
    assert any(
        r["family"] == "(m,n) mod 4" and r["label"] == "e3" and r["class"] == "(0, 1)"
        for r in rep["pure_classes"]
    )
    assert any(r["family"] == "(m,n) mod 4" and r["chi2_per_df"] > 10 for r in rep["chi2_summary"])
