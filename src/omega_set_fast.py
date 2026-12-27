# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Clean-room hashed deduplication and stagewise Omega-set builder for bielliptic QC.

Replaces O(n^2) list deduplication and full Cartesian-product expansion of per-prime
local height sets W_q with O(n) hash-based deduplication and stagewise deduplicated
Minkowski addition:

    Omega_0 = {0},  Omega_{k+1} = unique(a + b for a in Omega_k, b in W_{q_k}).

Both helpers produce the exact same set of elements (preserving first-seen order for
``unique_hashed``) as the naive reference implementations, with exact integer/Fraction
or arbitrary hashable keys.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
from typing import TypeVar

T = TypeVar("T")


def unique_hashed[T](seq: Iterable[T], key: Callable[[T], object] | None = None) -> list[T]:
    """Order-preserving O(n) deduplication using a hash set."""
    seen: set[object] = set()
    out: list[T] = []
    for item in seq:
        k = item if key is None else key(item)
        if k not in seen:
            seen.add(k)
            out.append(item)
    return out


def unique_naive[T](seq: Iterable[T]) -> list[T]:
    """Reference O(n^2) order-preserving deduplication (for identity testing only)."""
    out: list[T] = []
    for item in seq:
        if item not in out:
            out.append(item)
    return out


def compute_omega_stagewise[T](
    local_sets: Sequence[Iterable[T]],
    add: Callable[[T, T], T] | None = None,
    zero: T | None = None,
    key: Callable[[T], object] | None = None,
) -> list[T]:
    """Build the Minkowski sum Omega = sum_q W_q stagewise with hash deduplication.

    Prevents intermediate combinatorial explosion when multiple primes q share many
    overlapping partial sums (e.g., multiples of log(q) in bielliptic QC).
    """
    if not local_sets:
        return [] if zero is None else [zero]
    op = (lambda a, b: a + b) if add is None else add  # type: ignore[operator]
    cur = unique_hashed(local_sets[0], key=key)
    for nxt_raw in local_sets[1:]:
        nxt = unique_hashed(nxt_raw, key=key)
        seen: set[object] = set()
        merged: list[T] = []
        for a in cur:
            for b in nxt:
                s = op(a, b)
                k = s if key is None else key(s)
                if k not in seen:
                    seen.add(k)
                    merged.append(s)
        cur = merged
    return cur


def compute_omega_cartesian[T](
    local_sets: Sequence[Iterable[T]],
    add: Callable[[T, T], T] | None = None,
    zero: T | None = None,
) -> list[T]:
    """Reference Cartesian-product Minkowski sum (for identity testing only)."""
    from itertools import product

    if not local_sets:
        return [] if zero is None else [zero]
    op = (lambda a, b: a + b) if add is None else add  # type: ignore[operator]
    out: list[T] = []
    for combo in product(*local_sets):
        acc = combo[0]
        for x in combo[1:]:
            acc = op(acc, x)
        if acc not in out:
            out.append(acc)
    return out
