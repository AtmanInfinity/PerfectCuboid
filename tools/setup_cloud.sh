#!/usr/bin/env bash
# Set up a fresh Linux machine (a new cloud session, a CI runner) to run this project's checks and
# scripts, with the versions listed in docs/reproduce.md. Safe to run again: uv (or pip) skips what
# is already installed. Run from the repository root:
#
#     bash tools/setup_cloud.sh                  # Python packages, then a short self-test
#     bash tools/setup_cloud.sh --extras         # also the cross-check tools and the AI-math servers
#     bash tools/setup_cloud.sh --extras --lean  # also Lean 4 and Mathlib for lean/ (needs ~12 GB)
#
# --lean installs elan and the toolchain in lean/lean-toolchain, then fetches Mathlib's build cache
# (`lake exe cache get`) and builds lean/. lean/apcheck/ has its own pins (lean/apcheck/README.md)
# and another ~6 GB; it is not built here. Magma is used only through its free web calculator
# (AGENTS.md, rule 9).
set -euo pipefail

cd "$(dirname "$0")/.."
PY="${PYTHON:-python3}"
# uv installs the same pinned packages several times faster than pip and shares one download cache;
# pip is the fallback where uv is not installed.
if command -v uv >/dev/null 2>&1; then
    PIP=(uv pip install --quiet --system --python "$PY")
else
    PIP=("$PY" -m pip install --quiet)
fi
# A system Python managed by the distribution refuses plain installs.
if "$PY" -c 'import sys, sysconfig, pathlib; sys.exit(0 if (pathlib.Path(sysconfig.get_path("stdlib")) / "EXTERNALLY-MANAGED").exists() else 1)'; then
    PIP+=(--break-system-packages)
fi

# cypari2 2.2.9 needs Python 3.13 or later; with an older system Python, run
# `uv python install 3.13` and call this script with PYTHON set to that interpreter.
if ! "$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 13) else 1)'; then
    echo "error: $PY is older than Python 3.13, which cypari2 2.2.9 requires (see the comment above)" >&2
    exit 1
fi

# Required: PARI through cypari2 (its wheel ships PARI 2.19.1), and the check tools.
"${PIP[@]}" \
    "cypari2==2.2.9" \
    "pytest==9.1.1" "pytest-xdist==3.9.0" "ruff==0.17.7" "reuse==6.3.0" \
    "jsonschema==4.26.0" "frictionless==5.21.0" "pyshacl==0.40.2" "rdflib==7.6.0" \
    "roc-validator==0.14.0" "PyYAML==6.0.3" "matplotlib==3.11.2" "sympy==1.14.0"

EXTRAS=0 LEAN=0
for arg in "$@"; do
    case "$arg" in
        --extras) EXTRAS=1 ;;
        --lean) LEAN=1 ;;
        *) echo "unknown option: $arg" >&2; exit 2 ;;
    esac
done

if [[ $EXTRAS == 1 ]]; then
    # Independent a_p check (src/ap_crosscheck.py; MIT/Apache-2.0), mwrank generators (GPL), and two
    # MCP servers for AI agents: Lean through its language server (lean-lsp-mcp, MIT) and a search
    # of existing mathematics with numeric and Lean checks (mathlas-mcp, Apache-2.0).
    "${PIP[@]}" "sagebrush==0.10.10" "passagemath-eclib==10.8.17" \
        "lean-lsp-mcp==0.33.0" "mathlas-mcp==1.5.0"
fi

if [[ $LEAN == 1 ]]; then
    if ! command -v lake >/dev/null && [[ ! -x "$HOME/.elan/bin/lake" ]]; then
        curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh \
            | sh -s -- -y --default-toolchain none
    fi
    export PATH="$HOME/.elan/bin:$PATH"
    (cd lean && lake exe cache get && lake build)
fi

command -v gcc >/dev/null || echo "note: gcc is missing; src/lcert/lcert.c and apgen.c need it" >&2

# Self-test: PARI answers, and the fast tests pass.
"$PY" -c 'import cypari2; p = cypari2.Pari(); assert p("ellanalyticrank(ellinit([0,0,1,-1,0]))[1]") == 1; print("PARI", p.version())'
PYTHONPATH=src "$PY" -m pytest -q tests/test_covering_qc_proved.py tests/test_qc_common.py
if [[ $EXTRAS == 1 ]]; then
    echo "MCP servers (stdio): lean-lsp-mcp (set LEAN_PROJECT_PATH=$(pwd)/lean), mathlas"
fi
echo "set up; full check: python3 tools/check_all.py"
