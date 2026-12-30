# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Word separators in file names (docs/conventions/layout.md)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import check_layout


def test_data_and_code_use_underscores_documents_use_hyphens():
    ok = check_layout.separator_ok
    assert ok("src/e3_census.py") and ok("data/census/fiber_census_m2_100.json")
    assert ok("reports/cycles/cycle-06.md") and ok("docs/conventions/agent-citizenship.md")
    assert not ok("src/e3-census.py") and not ok("data/census/open-fibers.csv")
    assert not ok("docs/agent_citizenship.md")
    assert ok("schemas/review-response.schema.json") and ok("site/ro-crate-metadata.json")
    assert ok("lean/PerfectCuboid/Div37.lean") and ok("README.md")
