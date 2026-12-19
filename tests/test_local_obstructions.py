"""Tests for src/local_obstructions.py (modular counts, mod-49 = 7^3 * mod-7, Z_p witnesses)."""
import pytest

from local_obstructions import (
    is_prime,
    modular_counts,
    prime_power,
    verify_zp_witness,
    zp_witness,
)


def test_mod7_and_mod49_exact_scaling():
    r7 = modular_counts(7)
    r49 = modular_counts(49)
    assert r7["face_compatible"] == 78
    assert r7["full_compatible"] == 54
    assert r7["face_with_edge_div_p"] == 54
    assert r7["full_without_edge_div_p"] == 0
    # Mod 49 introduces zero obstruction beyond mod 7: both counts scale by 7^3 = 343.
    assert r49["face_compatible"] == 78 * 7**3 == 26754
    assert r49["full_compatible"] == 54 * 7**3 == 18522
    assert r49["face_with_edge_div_p"] == r49["full_compatible"]
    assert r49["full_without_edge_div_p"] == 0


def test_small_prime_powers_reproduce_known_counts():
    expected = {
        8: (48, 48),
        9: (162, 162),
        16: (384, 384),
        25: (2100, 2100),
        27: (2430, 2430),
        19: (918, 486),
    }
    for m, (face, full) in expected.items():
        r = modular_counts(m)
        assert (r["face_compatible"], r["full_compatible"]) == (face, full)


def test_zp_witnesses_for_first_50_primes():
    primes = [n for n in range(2, 250) if is_prime(n)]
    assert len(primes) >= 50
    for p in primes:
        w = zp_witness(p)
        assert verify_zp_witness(p, w), f"Z_{p} witness {w} failed"


def test_invalid_inputs_raise():
    with pytest.raises(ValueError):
        prime_power(6)
    with pytest.raises(ValueError):
        prime_power(1)
    with pytest.raises(ValueError):
        zp_witness(9)
