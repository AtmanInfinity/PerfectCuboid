# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Tests for the clean-room independent C99 a_p certificate verifier (src/lcert/apverify.c)."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
APVERIFY_C = ROOT / "src" / "lcert" / "apverify.c"
APCERT_C = ROOT / "src" / "lcert" / "apcert.c"


@pytest.mark.skipif(shutil.which("gcc") is None, reason="gcc not installed")
def test_apverify_accepts_valid_and_rejects_tampered(tmp_path: Path) -> None:
    cypari2 = pytest.importorskip("cypari2")
    apverify = tmp_path / "apverify"
    apcert = tmp_path / "apcert"
    subprocess.run(["gcc", "-O2", "-Wall", "-Wextra", "-o", str(apverify), str(APVERIFY_C)], check=True)
    subprocess.run(["gcc", "-O2", "-o", str(apcert), str(APCERT_C)], check=True)

    pari = cypari2.Pari()
    ainvs = [0, 0, 0, -1, 0]
    E = pari.ellinit(ainvs)
    lo, hi = 100000, 102000
    primes = [int(q) for q in pari.primes([lo, hi])]
    aps = "\n".join(str(int(pari.ellap(E, q))) for q in primes) + "\n"

    cert = subprocess.run([str(apcert), *map(str, ainvs), str(lo), str(hi)],
                          input=aps, text=True, capture_output=True, check=True)
    ver = subprocess.run([str(apverify), *map(str, ainvs)],
                         input=cert.stdout, text=True, capture_output=True, check=False)
    assert ver.returncode == 0
    non_skipped = [line for line in cert.stdout.splitlines() if line.split()[1] != "-"]
    skipped = len(primes) - len(non_skipped)
    assert f"accepted {len(non_skipped)} rejected 0 skipped {skipped}" in ver.stdout

    # Tamper: wrong a_p, wrong x, composite p
    sample = next(line for line in cert.stdout.splitlines() if line.split()[1] != "-").split()
    bad_a = sample.copy(); bad_a[3] = str(int(bad_a[3]) + 1)
    bad_x = sample.copy(); bad_x[1] = str((int(bad_x[1]) + 1) % int(bad_x[0]))
    bad_p = sample.copy(); bad_p[0] = str(int(bad_p[0]) + 1)
    tampered = "\n".join([" ".join(bad_a), " ".join(bad_x), " ".join(bad_p)]) + "\n"
    vt = subprocess.run([str(apverify), *map(str, ainvs)],
                        input=tampered, text=True, capture_output=True, check=False)
    assert vt.returncode == 1
    assert "accepted 0 rejected 3" in vt.stdout
