# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Append-only JSONL generator cache shared across unpinned QC scripts.

Prevents ``t2_qc_fast``, ``covering_qc_fast``, and ``cross_qc`` from recomputing
``find_saturated_generator`` on the same ``(m, n, curve, sat_B)`` across runs and
cycles. Each line is a self-contained JSON record so interrupted runs never
corrupt earlier entries.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

DEFAULT_CACHE_PATH = Path("data/census/generator_cache.jsonl")


class GeneratorCache:
    """Append-only cache mapping ``(m, n, curve, sat_B)`` -> ``(u, point_xy_or_none, effort)``."""

    def __init__(self, path: str | Path = DEFAULT_CACHE_PATH) -> None:
        self.path = Path(path)
        self._data: dict[tuple[int, int, str, int], dict[str, Any]] = {}
        self.load()

    def load(self) -> None:
        if not self.path.exists():
            return
        with self.path.open(encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                    key = (int(rec["m"]), int(rec["n"]), str(rec["curve"]), int(rec["sat_B"]))
                    self._data[key] = rec
                except (KeyError, ValueError, json.JSONDecodeError):
                    # Skip torn last line after crash/interruption.
                    continue

    def get(self, m: int, n: int, curve: str, sat_B: int) -> dict[str, Any] | None:
        return self._data.get((int(m), int(n), str(curve), int(sat_B)))

    def put(
        self,
        m: int,
        n: int,
        curve: str,
        sat_B: int,
        u: int,
        point: list[str] | None,
        effort: int,
    ) -> dict[str, Any]:
        rec = {
            "m": int(m),
            "n": int(n),
            "curve": str(curve),
            "sat_B": int(sat_B),
            "u": int(u),
            "point": point,
            "effort": int(effort),
        }
        key = (rec["m"], rec["n"], rec["curve"], rec["sat_B"])
        self._data[key] = rec
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")
        return rec

    def __len__(self) -> int:
        return len(self._data)
