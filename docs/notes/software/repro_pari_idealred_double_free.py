#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Minimal standalone reproducer for cypari2 / libpari 2.19.1 double-free in gunclone_deep.

See docs/notes/software/pari-idealred-double-free.md for full context and stack trace.
WARNING: running this script is expected to abort (SIGABRT, exit code 134) on affected
cypari2 + libpari 2.19.1 builds. Run in a subprocess; never import from pytest directly.
"""
from __future__ import annotations

import cypari2


def main() -> None:
    pari = cypari2.Pari()
    pari.allocatemem(400_000_000, 1_600_000_000)
    # Compact degree-4 V_4 biquadratic polynomial with large subfield regulator
    G = pari("x^4 - 83225523*x^2 + 686754069116049")
    B = pari.bnfinit(G, 1)
    # Triggering idealred/idealmin on ideals of B alongside B.fu references can
    # trigger a double-free inside libpari gunclone_deep on GC/process exit.
    _fu = list(pari("B -> B.fu")(B))
    S = []
    for p in (2, 3, 5, 7, 11, 13):
        S.extend(pari.idealprimedec(B, p))
    for idl in S:
        _r = pari.idealred(B, idl)
    print("Completed without abort (build may not be affected).")


if __name__ == "__main__":
    main()
