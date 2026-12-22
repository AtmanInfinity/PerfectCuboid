"""Stored Magma higher-descent results (Cycle 15): replies re-parse to the summary rows, the stored
inputs are what the script would send now, controls behave, and the combiner applies the guards."""
import csv
import hashlib
import json
from pathlib import Path

from fiber_curves import new_pari
from fiber_status import collect, summary
from magma_descent import magma_code, parse
from open_invariants import curve

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT / "data/census/magma_descent_m101_150.csv"
ARCHIVE = ROOT / "data/census/magma_descent_m101_150.jsonl"


def _rows():
    with open(CSV, newline="") as f:
        return {(int(r["m"]), int(r["n"]), r["curve"]): r for r in csv.DictReader(f)}


def test_archive_matches_summary_and_inputs():
    rows = _rows()
    pari = new_pari()
    seen = set()
    for line in ARCHIVE.read_text(encoding="utf-8").splitlines():
        rec = json.loads(line)
        key = (rec["m"], rec["n"], rec["curve"])
        row = rows[key]
        reply = rec["reply"].encode()
        assert hashlib.sha256(reply).hexdigest() == row["reply_sha256"]
        _, bounds = parse(reply)
        assert " ".join(str(b) for _, b in bounds) == row["bounds"]
        assert min(b for _, b in bounds) == int(row["rank_bound"])
        a = [int(x) for x in curve(pari, *key)[:5]]
        assert rec["input"] == magma_code(a)
        seen.add(key)
    assert seen == set(rows)


def test_controls():
    rows = _rows()
    # curves with two independent points found by PARI must not get a bound below 2
    assert rows[(101, 64, "e_tr_m1")]["rank_bound"] == "2"
    assert rows[(101, 84, "e_tr_m1")]["rank_bound"] == "2"
    # E_+ on (136, 135) has rank 0 by a certified L-value (R-020): the bound agrees
    assert rows[(136, 135, "e_plus")]["rank_bound"] == "0"


def test_combiner_counts_with_and_without_magma():
    c = ROOT / "data/census"
    lv = ROOT / "data/lvalues"
    common = {
        "e3_census": str(c / "fiber_census_m101_150.json"),
        "e3_lvalues": str(lv / "e3_lvalues_ambiguous_m2_150.csv"),
        "pair_census": str(c / "pair_census_m101_150.csv"),
        "e2_census": str(c / "e2_census_undecided_m101_150.csv"),
        "isogeny_rank": [str(c / "isogeny_rank_m101_150_complete.csv")],
        "lcert": [str(lv / f) for f in ("lcert_m101_150.csv", "covering_lcert_m101_150.csv",
                                        "covering_lcert_r019_m101_150.csv")],
        "covering": [str(c / "covering_m101_150.csv"), str(c / "covering_etr_m101_150.csv")],
    }
    base = summary(collect(101, 150, **common))
    with_magma = collect(101, 150, magma_descent=[str(CSV)], **common)
    assert base["settled"] == 2414
    added = {k for k, t in with_magma.items() if t and all(x.endswith("_magma") for x in t)}
    assert len(added) == 18
    assert summary(with_magma)["settled"] == 2414 + 18


def test_lmfdb_known_answers():
    """Magma's descent never goes below the LMFDB rank, and reaches it on all 32 test curves,
    including 20 rank-0 curves with a Tate-Shafarevich group of order 16 that PARI cannot decide."""
    with open(ROOT / "data/census/magma_validation_lmfdb.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 32
    assert all(r["status"] == "ok" and r["sound"] == "True" for r in rows)
    assert all(r["rank_bound"] == r["lmfdb_rank"] for r in rows)
    assert sum(1 for r in rows if r["lmfdb_rank"] == "0" and int(r["pari_upper"]) > 0) == 20
    archive = ROOT / "data/census/magma_validation_lmfdb.jsonl"
    by_label = {r["label"]: r for r in rows}
    for line in archive.read_text(encoding="utf-8").splitlines():
        rec = json.loads(line)
        assert hashlib.sha256(rec["reply"].encode()).hexdigest() == by_label[rec["label"]]["reply_sha256"]


def test_isogenous_curves_agree():
    """Each curve with Magma rank bound 0 also gets bound 0 on at least one other curve of its
    isogeny class (tools/check_magma_isogenous.py), and the stored replies match."""
    with open(ROOT / "data/census/magma_isogenous_check_m101_150.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    by = {}
    for r in rows:
        assert r["status"] == "ok"
        by.setdefault((r["m"], r["n"], r["curve"]), []).append(r["rank_bound"])
    assert len(by) == 19 and all("0" in v for v in by.values())
    sums = {r["reply_sha256"] for r in rows}
    archive = (ROOT / "data/census/magma_isogenous_check_m101_150.jsonl").read_text(encoding="utf-8")
    assert {hashlib.sha256(json.loads(line)["reply"].encode()).hexdigest() for line in archive.splitlines()} == sums
