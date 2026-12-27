# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Tests for clean-room helpers: generator_cache, padic_height_safe, and fast QC subclasses."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

from generator_cache import GeneratorCache


def test_generator_cache_roundtrip_and_torn_line(tmp_path: Path) -> None:
    path = tmp_path / "gen_cache.jsonl"
    cache = GeneratorCache(path)
    assert len(cache) == 0
    cache.put(65, 12, "uv", 100, 1, ["1", "2"], 0)
    # Append a torn line to simulate crash recovery.
    with path.open("a", encoding="utf-8") as f:
        f.write('{"m": 65, "n": 12, "cur\n')
    reloaded = GeneratorCache(path)
    assert len(reloaded) == 1
    assert reloaded.get(65, 12, "uv", 100)["point"] == ["1", "2"]
    assert reloaded.get(65, 12, "uw", 100) is None


def test_padic_height_safe_model_invariance() -> None:
    cypari2 = pytest.importorskip("cypari2")
    from padic_height_safe import verify_height_model_invariance

    pari = cypari2.Pari()
    # Congruent number curve n=5: rank 1, point (-4, 6)
    E = pari.ellinit([0, 0, 0, -25, 0])
    P = pari("[-4, 6]")
    res = verify_height_model_invariance(pari, E, P, p=7, prec=12)
    assert res["invariant"] is True


def test_fast_qc_subclasses_importable() -> None:
    from bielliptic_qc_fast import BiellipticQCFast
    from covering_qc_fast import CoveringQCFast

    assert hasattr(CoveringQCFast, "_lam_log_min")
    assert hasattr(BiellipticQCFast, "_lam_log")


def test_run_batch_build_export_cmd() -> None:
    spec = importlib.util.spec_from_file_location("run_batch", Path(__file__).resolve().parent.parent / "tools" / "run_batch.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    cmd = mod.build_export_cmd("covering_qc", Path("data/census/jobs/test.csv"), band="101-200")
    assert "--skip-tried" in cmd
    assert "--cheapest-first" in cmd
    assert "--band" in cmd and "101-200" in cmd
    assert mod.auto_processes(1) == 1
    assert mod.auto_processes(0) >= 1
