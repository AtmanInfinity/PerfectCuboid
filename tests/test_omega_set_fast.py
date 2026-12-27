# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Tests for clean-room hashed deduplication and stagewise Omega-set builder."""

from __future__ import annotations

from omega_set_fast import (
    compute_omega_cartesian,
    compute_omega_stagewise,
    unique_hashed,
    unique_naive,
)


def test_unique_hashed_matches_naive() -> None:
    data = [3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5] * 20
    assert unique_hashed(data) == unique_naive(data)


def test_unique_hashed_with_key() -> None:
    data = [(1, "a"), (2, "b"), (1, "c"), (3, "d")]
    assert unique_hashed(data, key=lambda x: x[0]) == [(1, "a"), (2, "b"), (3, "d")]


def test_compute_omega_stagewise_matches_cartesian() -> None:
    local_sets = [
        [0, 1, 2, 3],
        [0, 2, 4, 6],
        [0, 1, 3, 4],
        [0, 2, 4],
    ]
    got = compute_omega_stagewise(local_sets)
    ref = compute_omega_cartesian(local_sets)
    assert set(got) == set(ref)
    assert len(got) == len(ref) == len(set(got))


def test_compute_omega_stagewise_empty() -> None:
    assert compute_omega_stagewise([]) == []
    assert compute_omega_stagewise([], zero=0) == [0]
