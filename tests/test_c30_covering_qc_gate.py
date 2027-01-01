"""Cycle 30 (interim): every excluding row frozen from the cycle-30 covering-QC run passed both gates.

The rows are not yet counted in the census (that happens when the cycle's result is recorded); this
test keeps the frozen files honest until then: final_surv == 0 and other_classes == 0 on each
excluding row, a clean bad-prime local-set check for each excluded spec, and a clean Claim E check
at q = 2 for each excluded spec, with no check for a spec that is not excluded.
"""
import csv
import json
from pathlib import Path

import pytest

CENSUS = Path(__file__).resolve().parent.parent / "data/census"
COVERING = {"m101_150": "covering_m101_150.csv", "m151_200": "covering_m151_250.csv", "m201_250": "covering_m151_250.csv", "m251_300": "covering_m251_300.csv"}
# (batch tag, band) -> excluded fibers in that file
BATCHES = {
    ("", "m151_200"): 36, ("", "m201_250"): 50, ("", "m251_300"): 74,
    ("b", "m201_250"): 2, ("b", "m251_300"): 28,
    ("c", "m101_150"): 1, ("c", "m151_200"): 8, ("c", "m201_250"): 5, ("c", "m251_300"): 8,
    ("d", "m151_200"): 1, ("d", "m201_250"): 5, ("d", "m251_300"): 6,
    ("e", "m101_150"): 1, ("e", "m151_200"): 5, ("e", "m201_250"): 10, ("e", "m251_300"): 12,
    ("f", "m201_250"): 3, ("f", "m251_300"): 5,
    ("g", "m151_200"): 1, ("g", "m201_250"): 8,
    # R-052: closures from the joined branch, with Magma-calculator generators checked in PARI
    ("h_186_29", "m151_200"): 1, ("i", "m151_200"): 3, ("j", "m151_200"): 7,
    ("k", "m151_200"): 15, ("k", "m201_250"): 22, ("k", "m251_300"): 5,
}


def _jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def test_c30_batches_do_not_overlap():
    seen = set()
    for tag, band in sorted(BATCHES):
        with open(CENSUS / f"covering_qc_proved_c30{tag}_{band}.csv", newline="") as f:
            fibs = {(r["m"], r["n"]) for r in csv.DictReader(f) if r["excluded"] == "True"}
        assert not fibs & seen
        seen |= fibs


@pytest.mark.parametrize(("tag", "band"), sorted(BATCHES))
def test_c30_excluding_rows_pass_both_gates(tag, band):
    covering_csv, n_fibers = COVERING[band], BATCHES[(tag, band)]
    with open(CENSUS / covering_csv, newline="") as f:
        other = {(int(r["m"]), int(r["n"])): r["other_classes"] for r in csv.DictReader(f)}
    with open(CENSUS / f"covering_qc_proved_c30{tag}_{band}.csv", newline="") as f:
        excl = [r for r in csv.DictReader(f) if r["excluded"] == "True"]
    specs = {(int(r["m"]), int(r["n"]), r["family"]) for r in excl}
    assert len({(m, n) for m, n, _ in specs}) == n_fibers
    assert all(r["final_surv"] == "0" for r in excl)
    assert all(other[(int(r["m"]), int(r["n"]))] == "0" for r in excl)

    local = _jsonl(CENSUS / f"covering_qc_localsets_c30{tag}_{band}.jsonl")
    assert {(c["m"], c["n"], c["family"]) for c in local} == specs
    assert not any("error" in c or c.get("outside") or c.get("tail_bad") for c in local)

    q2 = _jsonl(CENSUS / f"covering_qc_q2_c30{tag}_{band}.jsonl")
    seen = set()
    for r in q2:
        m, n, fam = r["classes"]["spec"].split(",")
        seen.add((int(m), int(n), fam))
        assert all(v["unresolved"] == 0 and v["n_outside"] == 0 for v in r["classes"]["by_k"].values())
        assert all(not v["outside"] and not v["failed"] for v in r["tails"]["by_k"].values())
    assert seen == specs and len(q2) == len(specs)


def test_c30_counts(tmp_path):
    """With the cycle-30 rows (interim): 6,075 of 6,116 settled in 101-200, 9,944 of 10,125 in 201-300."""
    import subprocess
    import sys

    root = CENSUS.parent.parent
    subprocess.run([sys.executable, str(root / "tools/build_status.py"), str(tmp_path)], check=True, cwd=root)
    closed = {"101-200": 0, "201-300": 0}
    total = dict.fromkeys(closed, 0)
    for path in tmp_path.glob("status_m*.csv"):
        with open(path, newline="") as f:
            for r in csv.DictReader(f):
                m = int(r["m"])
                if m <= 100:
                    continue
                band = "101-200" if m <= 200 else "201-300"
                total[band] += 1
                sb = r["settled_by"].strip()
                closed[band] += bool(sb) and not sb.startswith(("earlier", "conditional", "magma"))
    assert total == {"101-200": 6116, "201-300": 10125}
    assert closed["101-200"] >= 6075 and closed["201-300"] >= 9944       # after Cycle 30; later cycles close more
