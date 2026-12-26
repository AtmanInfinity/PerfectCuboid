# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Exact models and torsion controls for the opposite-edge cubic."""

from math import gcd


def coefficients(h, k, ell):
    """Return the integral Weierstrass coefficients of the opposite cubic."""
    if min(h, k, ell) < 1 or h * h + k * k != ell * ell:
        raise ValueError("positive right triple required")
    return [0, 4 * k * k + 2 * h * h, 0, h**4, 0]


def point_count(h, k, ell, p):
    """Count points at a good odd prime by quadratic characters."""
    _, a, _, b, _ = coefficients(h, k, ell)
    if p == 2 or b * (a * a - 4 * b) % p == 0:
        raise ValueError("bad reduction")
    count = 1
    for x in range(p):
        value = x * (x * x + a * x + b) % p
        count += 1 if value == 0 else 2 if pow(value, (p - 1) // 2, p) == 1 else 0
    return count


def torsion_controls(h, k, ell):
    """Find two small good reductions bounding torsion by eight."""
    counts = []
    for p in (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43):
        try:
            counts.append((p, point_count(h, k, ell, p)))
        except ValueError:
            continue
    for p, n in counts:
        for q, m in counts:
            if p < q and gcd(n, m) == 8 and n % q and m % p:
                return [[p, n], [q, m]]
    raise ValueError("no torsion bound found in the fixed prime list")


def visible_torsion(h, k, ell):
    """List the eight visible rational torsion points, including infinity."""
    _, a, _, b, _ = coefficients(h, k, ell)
    points = [None, (0, 0), (-((ell - k) ** 2), 0), (-((ell + k) ** 2), 0)]
    for x, y in ((h * h, 2 * h * h * ell), (-h * h, 2 * h * h * k)):
        points.extend(((x, y), (x, -y)))
    for point in points[1:]:
        x, y = point
        if y * y != x * (x * x + a * x + b):
            raise ArithmeticError("invalid torsion point")
    if len(set(points)) != 8:
        raise ArithmeticError("torsion points not distinct")
    return points
