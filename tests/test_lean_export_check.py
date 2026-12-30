# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Tests for tools/lean_export_check.py."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import lean_export_check as lec


def test_manifest_write_verify_and_tamper(tmp_path: Path) -> None:
    f1 = tmp_path / "Challenge.lean"
    f2 = tmp_path / "comparator.json"
    f1.write_text("theorem t : True := by sorry\n", encoding="utf-8")
    f2.write_text("{}\n", encoding="utf-8")

    manifest = lec.write_manifest(tmp_path, [f1, f2])
    assert manifest.is_file()
    checked, errors = lec.verify_manifest(tmp_path)
    assert checked == 2
    assert errors == []

    # Tamper Detection
    f1.write_text("theorem t : False := by sorry\n", encoding="utf-8")
    checked2, errors2 = lec.verify_manifest(tmp_path)
    assert checked2 == 2
    assert len(errors2) == 1
    assert "mismatch" in errors2[0]


def test_audit_challenge_flags_nonstandard_axiom(tmp_path: Path) -> None:
    good = tmp_path / "Good.lean"
    good.write_text("theorem t : 1 = 1 := by sorry\n", encoding="utf-8")
    info_good = lec.audit_challenge(good)
    assert info_good["ok"] is True
    assert info_good["sorry_count"] == 1
    assert info_good["non_standard_axioms"] == []

    bad = tmp_path / "Bad.lean"
    bad.write_text("axiom fake_ax : False\ntheorem t : False := fake_ax\n", encoding="utf-8")
    info_bad = lec.audit_challenge(bad)
    assert info_bad["ok"] is False
    assert info_bad["non_standard_axioms"] == ["fake_ax"]


def test_audit_is_not_a_proof_gate_and_solution_mode_rejects_sorry(tmp_path: Path) -> None:
    f = tmp_path / "T.lean"
    f.write_text("theorem t : False := by sorry\n", encoding="utf-8")
    challenge = lec.audit_challenge(f)
    assert challenge["sorry_count"] == 1 and challenge["proof_gate"] is False
    assert challenge["ok"] is True                    # a challenge states its theorem with sorry
    solution = lec.audit_challenge(f, solution=True)
    assert solution["ok"] is False                    # a solution may not
    assert lec.main(["audit", "--solution", str(f)]) == 1
    g = tmp_path / "A.lean"
    g.write_text("theorem t : True := by admit\n", encoding="utf-8")
    assert lec.audit_challenge(g, solution=True)["ok"] is False
