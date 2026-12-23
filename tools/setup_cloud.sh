#!/usr/bin/env bash
# Set up a fresh Linux machine (a new cloud session, a CI runner) to run this project's checks and
# scripts, with the versions listed in docs/reproduce.md. Safe to run again: pip skips what is
# already installed. Run from the repository root:
#
#     bash tools/setup_cloud.sh            # Python packages, then a short self-test
#     bash tools/setup_cloud.sh --extras   # also the optional cross-check tools
#
# Lean (lean/) is not installed here: see lean/README.md (elan, then `lake exe cache get`).
# Magma is used only through its free web calculator (AGENTS.md, rule 9).
set -euo pipefail

cd "$(dirname "$0")/.."
PY="${PYTHON:-python3}"
PIP=("$PY" -m pip install --quiet)
# A system Python managed by the distribution refuses plain pip installs.
if "$PY" -c 'import sys, sysconfig, pathlib; sys.exit(0 if (pathlib.Path(sysconfig.get_path("stdlib")) / "EXTERNALLY-MANAGED").exists() else 1)'; then
    PIP+=(--break-system-packages)
fi

# Required: PARI through cypari2 (its wheel ships PARI 2.19.1), and the check tools.
"${PIP[@]}" \
    "cypari2==2.2.9" \
    "pytest==9.1.1" "ruff==0.17.7" "reuse==6.3.0" \
    "jsonschema==4.26.0" "frictionless==5.21.0" "pyshacl==0.40.2" "rdflib==7.6.0" \
    "roc-validator==0.14.0" "PyYAML==6.0.3" "matplotlib==3.11.2"

if [[ "${1:-}" == "--extras" ]]; then
    # Independent a_p check (src/ap_crosscheck.py; MIT/Apache-2.0) and mwrank generators (GPL).
    "${PIP[@]}" "sagebrush==0.10.10" "passagemath-eclib==10.8.17"
fi

command -v gcc >/dev/null || echo "note: gcc is missing; src/lcert/lcert.c and apgen.c need it" >&2

# Self-test: PARI answers, and the fast tests pass.
"$PY" -c 'import cypari2; p = cypari2.Pari(); assert p("ellanalyticrank(ellinit([0,0,1,-1,0]))[1]") == 1; print("PARI", p.version())'
PYTHONPATH=src "$PY" -m pytest -q tests/test_covering_qc_proved.py tests/test_qc_common.py
echo "set up; full check: python3 tools/check_all.py"
