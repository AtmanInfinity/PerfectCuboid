"""Tests for src/descent_cert.py (2-isogeny descent and positive-witness full 2-Selmer)."""
import copy

from descent_cert import (
    certify_full_2selmer,
    certify_isogeny_graph_2selmer,
    certify_rank_zero,
    certify_split_cubic,
    verify_certificate,
    verify_full_2selmer_certificate,
    verify_isogeny_graph_certificate,
)
from fiber_curves import sides


def test_cremona_known_rank0_curves():
    c32 = certify_rank_zero(0, -1)
    assert c32["proved_rank0"]
    assert verify_certificate(c32)

    c24 = certify_split_cubic(1, 2, -2)
    assert c24["proved_rank0"]
    assert verify_certificate(c24)

    c15 = certify_split_cubic(0, 1, 81)
    assert c15["proved_rank0"]
    assert verify_certificate(c15)


def test_cremona_positive_rank_curve_never_certifies_rank0():
    for d in (-25, -36):
        c = certify_rank_zero(0, d)
        assert not c["proved_rank0"]
        assert c["rank_upper"] >= 1
        assert verify_certificate(c)

    # Full 2-Selmer on congruent number 5 (rank 1): y^2 = x(x-5)(x+5)
    f5 = certify_full_2selmer(0, 5, -5)
    assert not f5["proved_rank0"]
    assert f5["rank_upper"] == 1
    assert verify_full_2selmer_certificate(f5)


def test_full_2selmer_and_isogeny_graph_cuboid_fibers():
    # (4, 3): E3 has 2-Selmer rank 2 on y^2=x(x-1)(x-7^4), but rank 0 on its 2-isogenous split model!
    w43 = certify_isogeny_graph_2selmer(0, 1, 7**4)
    assert w43["proved_rank0"]
    assert len(w43["isogeny_path"]) >= 1
    assert verify_isogeny_graph_certificate(w43)

    # (7, 6): same phenomenon
    w76 = certify_isogeny_graph_2selmer(0, 1, 13**4)
    assert w76["proved_rank0"]
    assert verify_isogeny_graph_certificate(w76)

    # (5, 2): E3 has rank 1 -> must never certify rank 0 on any isogenous curve!
    w52 = certify_isogeny_graph_2selmer(0, 3**4, 7**4)
    assert not w52["proved_rank0"]
    assert w52["rank_upper"] == 1
    assert verify_isogeny_graph_certificate(w52)

    # E_2b on (101, 12): check known rank-0 fiber
    U, V, _ = sides(2, 1)
    w21_e2b = certify_isogeny_graph_2selmer(0, -(U**4), -(V**4))
    assert w21_e2b["proved_rank0"]
    assert verify_isogeny_graph_certificate(w21_e2b)


def test_tamper_detection_on_both_certificate_formats():
    cert = certify_split_cubic(0, 3**4, 5**4)
    assert verify_certificate(cert)
    bad = copy.deepcopy(cert)
    side_key = "E" if bad["E"]["witnesses"] else "E_dual"
    first_d = next(iter(bad[side_key]["witnesses"]))
    del bad[side_key]["witnesses"][first_d]
    assert not verify_certificate(bad)

    fcert = certify_full_2selmer(0, 3**4, 5**4)
    assert verify_full_2selmer_certificate(fcert)
    # Dropping a bad prime must fail verification
    bad_p = copy.deepcopy(fcert)
    bad_p["odd_primes"].pop()
    assert not verify_full_2selmer_certificate(bad_p)
    # Replacing a witness with a non-square point or duplicate must fail verification
    bad_w = copy.deepcopy(fcert)
    bad_w["witnesses"]["2"] = [bad_w["witnesses"]["2"][0]] * 3
    assert not verify_full_2selmer_certificate(bad_w)
