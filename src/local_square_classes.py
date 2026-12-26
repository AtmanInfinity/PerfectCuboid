# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Exact local square classes and split-cubic Kummer images over Q."""

from fractions import Fraction


def valuation_unit(value, p):
    """Return valuation parity and the unit modulo p or 8."""
    value = Fraction(value)
    if not value:
        raise ValueError("zero has no square class")
    numerator, denominator = value.numerator, value.denominator
    valuation = 0
    while numerator % p == 0:
        numerator //= p
        valuation += 1
    while denominator % p == 0:
        denominator //= p
        valuation -= 1
    modulus = 8 if p == 2 else p
    unit = numerator * pow(denominator, -1, modulus) % modulus
    return valuation % 2, unit


def square_class(value, place):
    """Encode a local square class as bits, with place 0 denoting the reals."""
    value = Fraction(value)
    if not value:
        raise ValueError("zero has no square class")
    if place == 0:
        return int(value < 0)
    parity, unit = valuation_unit(value, place)
    if place == 2:
        return parity | (int(unit in (3, 7)) << 1) | (int(unit in (3, 5)) << 2)
    return parity | (int(pow(unit, (place - 1) // 2, place) != 1) << 1)


def local_square(value, place):
    """Test nonzero local squares by their square classes."""
    return bool(value) and square_class(value, place) == 0


def dimension(place):
    """Dimension of Q_v*/squares, also of E(Q_v)/2E(Q_v) here."""
    return 1 if place == 0 else 3 if place == 2 else 2


def kummer(point, place, roots):
    """Encode the first two split-cubic Kummer coordinates."""
    if point.startswith("e"):
        idx = int(point[1:]) - 1
        if idx not in (0, 1, 2):
            raise ValueError("invalid root")
        root = roots[idx]
        if idx == 0:
            a, b = (root - roots[1]) * (root - roots[2]), root - roots[1]
        elif idx == 1:
            a, b = root - roots[0], (root - roots[0]) * (root - roots[2])
        else:
            a, b = root - roots[0], root - roots[1]
    else:
        x = Fraction(point)
        if not local_square((x - roots[0]) * (x - roots[1]) * (x - roots[2]), place):
            raise ValueError("witness does not give a local point")
        a, b = x - roots[0], x - roots[1]
    return square_class(a, place) | (square_class(b, place) << dimension(place))


def support_primes(roots):
    """Factor the root differences by trial division."""
    remaining = 2
    primes = {2}
    for i in range(3):
        for j in range(i):
            remaining = abs(roots[i] - roots[j])
            p = 2
            while p * p <= remaining:
                if remaining % p == 0:
                    primes.add(p)
                    while remaining % p == 0:
                        remaining //= p
                p += 1
            if remaining > 1:
                primes.add(remaining)
    return tuple(sorted(primes))
