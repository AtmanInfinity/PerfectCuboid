# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Build split 2-isogeny graph certificates for opposite-edge ratios via descent_cert.

Delegates to src/descent_cert.py (no PARI routines used; identical
isogeny_graph_full_2selmer certificate schema, Pollard-rho factorization, and
integer-only witness search). Each ratio is saved separately, allowing
interruption and resumption.
"""

import argparse
import json
import os
from pathlib import Path

from descent_cert import (
    _canon_roots,
    _isogeny_step,
    certify_full_2selmer,
    certify_isogeny_graph_2selmer,
    full_2torsion_isogeny_graph,
)

RATIOS = (
    (3, 4, 5),
    (4, 3, 5),
    (5, 12, 13),
    (12, 5, 13),
    (8, 15, 17),
    (16, 63, 65),
    (64, 1023, 1025),
    (128, 4095, 4097),
    (32, 255, 257),
    (15, 8, 17),
    (256, 16383, 16385),
)

# Backwards-compatible aliases pointing to the shared implementation in descent_cert.
canonical = _canon_roots
neighbor = _isogeny_step
graph = full_2torsion_isogeny_graph
selmer = certify_full_2selmer


def solve(h, k, ell, desired=0):
    """Find the smallest rank upper bound in the split isogeny graph."""
    if min(h, k, ell) <= 0 or h * h + k * k != ell * ell:
        raise ValueError("positive right triple required")
    initial = (0, -((ell - k) ** 2), -((ell + k) ** 2))
    best = certify_isogeny_graph_2selmer(*initial)
    return {"ratio": [h, k, ell], "certificate": best}


def main():
    """Write one verified-format JSON record per ratio with atomic checkpoints."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--index", type=int, action="append")
    args = parser.parse_args()
    args.directory.mkdir(parents=True, exist_ok=True)
    indices = args.index if args.index is not None else range(len(RATIOS))
    if any(index < 0 or index >= len(RATIOS) for index in indices):
        parser.error("index outside the fixed ratio list")
    for index in indices:
        ratio = RATIOS[index]
        path = args.directory / ("ratio_" + "_".join(map(str, ratio)) + ".json")
        if path.exists():
            if json.loads(path.read_text()).get("ratio") != list(ratio):
                raise ValueError("checkpoint ratio mismatch")
            print("resume", ratio, flush=True)
            continue
        result = solve(*ratio, desired=1 if index in (8, 9) else 0)
        tmp = path.with_suffix(".tmp")
        with tmp.open("w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        tmp.replace(path)
        print(ratio, "rank upper", result["certificate"]["rank_upper"], flush=True)


if __name__ == "__main__":
    main()
