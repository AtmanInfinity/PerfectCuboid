# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Fisher Theta_4 certificate for (65, 12) e_tr: the exact checks pass, and corrupted certificates fail."""
import copy
import json
from pathlib import Path

import pytest

import fisher_theta4 as ft
from fiber_curves import new_pari

CERT = Path(__file__).resolve().parents[1] / "data" / "census" / "fisher_theta4_c30_65_12.json"
REPLAY = CERT.with_name("fisher_theta4_c30_65_12_replay.json")


def _pari():
    return new_pari(stack=2 * 10**9, stack_max=4 * 10**9)


@pytest.mark.slow
@pytest.mark.parametrize("path", [CERT, REPLAY])
def test_theta4_certificate_gives_rank_zero(path):
    summary, records = ft.check(json.loads(path.read_text()), _pari())
    assert summary["theta4"] == 1 and summary["rank_bound"] == 0
    assert summary["torsion"] == summary["required_torsion"] == 4
    assert all(r["precision"] > 2 * r["minor_valuation"] for r in records)


def test_wrong_sign_of_q_breaks_the_pushout_certificate():
    cert = json.loads(CERT.read_text())
    bad = copy.deepcopy(cert)
    bad["q"] = "-(" + cert["q"] + ")"
    with pytest.raises(AssertionError, match="pushout certificate"):
        ft.check(bad, _pari())


def test_wrong_twist_is_rejected():
    cert = json.loads(CERT.read_text())
    bad = copy.deepcopy(cert)
    bad["xi4"] = cert["xi4"] * 3
    with pytest.raises(AssertionError, match="N\\(pi\\)"):
        ft.check(bad, _pari())
