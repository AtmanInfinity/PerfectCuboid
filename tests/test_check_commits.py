"""Regression tests for tools/check_commits.py: messages that slipped through on 2026-12-17 must now fail."""
import importlib.util
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location("check_commits", Path(__file__).parent.parent / "tools/check_commits.py")
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)
OK_TRAILER = "\n\nAssisted-by: Claude:claude-opus-5-5\n"


@pytest.mark.parametrize("header", [
    "build: vendor Simon's 2-descent scripts with license and provenance",       # type not allowed, capital
    "perf: try a shorter certified L-value sum first",                           # type not allowed, capital
    "feat: add results R-012 to R-014 on fiber exclusions",                      # capitals
    "feat: sample the local images of the genus-2 terms for bielliptic quadratic Chabauty",  # too long
    "docs(release): add release-note rules and draft v0.1.0 notes",              # forbidden word
])
def test_bad_headers_fail(header):
    assert cc.problems(header + OK_TRAILER)


def test_missing_trailer_fails():
    assert cc.problems("docs: add cycle 8 report\n")


def test_unknown_model_fails():
    assert cc.problems("review: add external review" + OK_TRAILER + "Assisted-by: ChatGPT:unknown\n")


def test_good_message_passes():
    assert cc.problems("results: add 92 further fiber exclusions for 101 <= m <= 150\n\nRefs: R-015" + OK_TRAILER) == []
