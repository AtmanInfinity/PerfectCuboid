# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Replay ratio certificates with the repository's independent verifier.

Run from the repository root with PYTHONPATH=src. The summary records the
verified rank upper bounds and isogeny paths without using PARI.
"""

import argparse
import json
from pathlib import Path

from descent_cert import verify_isogeny_graph_certificate
from opposite_edge_curve import torsion_controls, visible_torsion
from ratio_descent import RATIOS


def verify_record(record):
    """Check both the ratio-to-curve map and the project certificate."""
    h, k, ell = record["ratio"]
    if min(h, k, ell) < 1 or h * h + k * k != ell * ell:
        raise ValueError("invalid ratio")
    cert = record["certificate"]
    if cert["initial_roots"] != [0, -((ell - k) ** 2), -((ell + k) ** 2)]:
        raise ValueError("certificate belongs to a different cubic")
    if not verify_isogeny_graph_certificate(cert):
        raise ValueError("project verifier rejected certificate")
    return {
        "ratio": [h, k, ell],
        "rank_upper": cert["rank_upper"],
        "isogeny_path": cert["isogeny_path"],
        "verified": True,
        "torsion_reductions": torsion_controls(h, k, ell),
        "visible_torsion": visible_torsion(h, k, ell),
        "rank_zero_exclusion": cert["rank_upper"] == 0,
    }


def main():
    """Check all expected records and optionally write a deterministic summary."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--write", type=Path)
    args = parser.parse_args()
    rows = []
    for ratio in RATIOS:
        path = args.directory / ("ratio_" + "_".join(map(str, ratio)) + ".json")
        record = json.loads(path.read_text())
        if record["ratio"] != list(ratio):
            raise ValueError("ratio filename mismatch")
        rows.append(verify_record(record))
    if args.write:
        args.write.parent.mkdir(parents=True, exist_ok=True)
        args.write.write_text(json.dumps(rows, indent=2, sort_keys=True) + "\n")
    print(f"{len(rows)} project certificates verified")


if __name__ == "__main__":
    main()
