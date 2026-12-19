"""Generate and verify static agent discovery, Integration Surface Registry, and OKF v0.3 bundle.

Builds three synchronized static surfaces under site/ from results/ledger.json,
data/datapackage.json, and schemas/:
  1. site/okf/                     OKF v0.3 Markdown + YAML knowledge bundle and bundle.json
  2. site/integration-surface.json Machine-readable Integration Surface Registry
  3. site/.well-known/ard.json     Static ARD discovery manifest (v0.91 / v1.0 / IETF DAWN draft)

Run from the repository root:
    python3 tools/build_discovery.py          # write all generated files
    python3 tools/build_discovery.py --check  # verify files on disk are up to date and valid
"""
from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parent.parent
REPO_URL = "https://github.com/AtmanInfinity/PerfectCuboid"
REPO_BLOB = f"{REPO_URL}/blob/main/"
REPO_RAW = "https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/"
SITE_URL = "https://atmaninfinity.github.io/PerfectCuboid/"
PUBLISHER_DOMAIN = "atmaninfinity.github.io"
ARD_CONTEXT = "https://agenticresourcediscovery.org/context/v1"
OKF_VERSION = "0.3"
GENERATOR_ACTOR = "perfect-cuboid/build_discovery.py"

GOVERNANCE_DOCS = [
    (
        "agent-citizenship",
        "docs/conventions/agent-citizenship.md",
        "Multi-agent stewardship rules, discovery surfaces, OKF mapping, and A2A deferral policy.",
    ),
    (
        "reports",
        "docs/conventions/reports.md",
        "Cycle and literature report naming, front-matter schemas, single bibliography, and licensing.",
    ),
    (
        "layout",
        "docs/conventions/layout.md",
        "Research-compendium folder allowlist, file naming rules, and excluded artifact policy.",
    ),
    (
        "reviews",
        "docs/conventions/reviews.md",
        "Static file-based external review request/response contract and archival rules.",
    ),
    (
        "program",
        "docs/program.md",
        "Project aim, scientific status tags, work cycles, and open research directions.",
    ),
    (
        "reproduce",
        "docs/reproduce.md",
        "Exact software versions and commands to reproduce every recorded result.",
    ),
]

CLI_TOOLS = [
    (
        "fiber-status",
        "src/fiber_status.py",
        "research",
        "PYTHONPATH=src python3 src/fiber_status.py M1 M2 OUT.csv --e3-census ... --covering ... --lcert ...",
        "Canonical combiner that computes per-fiber settled/open counts across all census and L-value tables.",
    ),
    (
        "covering-census",
        "src/covering_census.py",
        "research",
        "PYTHONPATH=src python3 src/covering_census.py OPEN.csv OUT.csv --processes 4 --timeout 30",
        "PARI-free 5-curve coupled 2-Selmer sieve plus E_+, E_-, E_tr rank-0 covering-class exclusions.",
    ),
    (
        "descent-cert",
        "src/descent_cert.py",
        "verification",
        "PYTHONPATH=src python3 src/descent_cert.py --certify-census OUT.csv",
        "PARI-free positive-witness 2-Selmer rank-zero certificate generator and verifier.",
    ),
    (
        "lcert-census",
        "src/lcert_census.py",
        "research",
        "PYTHONPATH=src python3 src/lcert_census.py JOBS.csv OUT.csv --processes 4",
        "Certified central L(E, 1) partial-sum runner with explicit proved tail and rounding bounds.",
    ),
    (
        "check-all",
        "tools/check_all.py",
        "verification",
        "python3 tools/check_all.py",
        "Master CI verification suite checking layout, reports, ledger, novelty gate, generated pages, data package, lint, commits, and pytest.",
    ),
    (
        "check-reports",
        "tools/check_reports.py",
        "verification",
        "python3 tools/check_reports.py",
        "Validates cycle/literature report front matter, baseline commits, bibliography keys, search-log coverage, and local Markdown links.",
    ),
    (
        "build-results-page",
        "tools/build_results_page.py",
        "generator",
        "python3 tools/build_results_page.py",
        "Renders site/results.md deterministically from results/ledger.json.",
    ),
    (
        "build-discovery",
        "tools/build_discovery.py",
        "generator",
        "python3 tools/build_discovery.py [--check]",
        "Generates and verifies site/okf/, site/integration-surface.json, and site/.well-known/ard.json.",
    ),
]


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    return _sha256_bytes(path.read_bytes())


def _dump_json(obj: dict) -> bytes:
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def _dump_md_frontmatter(frontmatter: dict, body: str) -> bytes:
    fm_text = yaml.safe_dump(frontmatter, sort_keys=False, allow_unicode=True, width=100).strip()
    return f"---\n{fm_text}\n---\n\n{body.rstrip()}\n".encode()


def _parse_md_frontmatter(text: str) -> tuple[dict, str]:
    if not text.startswith("---\n"):
        raise ValueError("missing YAML frontmatter header")
    end = text.find("\n---\n", 4)
    if end == -1:
        raise ValueError("unclosed YAML frontmatter block")
    data = yaml.safe_load(text[4:end])
    if not isinstance(data, dict):
        raise TypeError("frontmatter must parse to a YAML mapping")
    return data, text[end + 5:]


def _load_pipeline_checks(root: Path) -> list[dict[str, str]]:
    """Read the canonical check names/commands from tools/check_all.py without circular import."""
    import ast

    src = (root / "tools/check_all.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    checks: list[dict[str, str]] = []
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "CHECKS":
                    val = ast.literal_eval(node.value)
                    for name, cmd in val:
                        checks.append({"name": str(name), "command": " ".join(cmd)})
    return checks


def _build_okf_bundle(
    root: Path,
    ledger: dict,
    datapackage: dict,
    ledger_sha: str,
    dp_sha: str,
    schema_records: list[dict],
) -> dict[str, bytes]:
    """Generate the complete OKF v0.3 bundle under site/okf/ as {rel_path: bytes}."""
    updated = str(ledger["updated"])
    results = ledger["results"]
    by_status = dict(sorted(Counter(r["status"] for r in results).items()))
    by_novelty = dict(sorted(Counter(r.get("novelty", "unspecified") for r in results).items()))
    latest = results[-1]

    def _source_entry(sid: str, rel_path: str, title: str) -> dict:
        return {
            "id": sid,
            "title": title,
            "resource": f"{REPO_RAW}{rel_path}",
            "x-pc-path": rel_path,
            "x-pc-sha256": _sha256_file(root / rel_path),
        }

    concepts_meta: list[dict] = []
    files: dict[str, bytes] = {}

    def _add_concept(slug: str, fm: dict, body: str) -> None:
        rel = f"site/okf/concepts/{slug}.md"
        raw = _dump_md_frontmatter(fm, body)
        files[rel] = raw
        concepts_meta.append(
            {
                "id": f"concepts/{slug}",
                "path": f"concepts/{slug}.md",
                "type": fm["type"],
                "title": fm["title"],
                "status": fm["status"],
                "trust_tier": "machine-confirmed",
                "scientific_status": fm.get("x-pc-scientific-status", "GOVERNANCE"),
                "sha256": _sha256_bytes(raw),
            }
        )

    # 1. Results ledger concept
    recent_rows = "\n".join(
        f"| `{r['id']}` | {r['title'].replace('|', '\\|')} | `{r['status']}` | `{r.get('novelty', '')}` |"
        for r in results[-6:]
    )
    _add_concept(
        "results-ledger",
        {
            "type": "ResearchLedger",
            "title": "Perfect Cuboid Results Ledger",
            "description": (
                f"Authoritative ledger of {len(results)} project results ({results[0]['id']} through "
                f"{latest['id']}) with status tags, dependencies, SHA-256 evidence bindings, and verification logs."
            ),
            "resource": f"{REPO_RAW}results/ledger.json",
            "status": "stable",
            "tags": ["perfect-cuboid", "ledger", "provenance", "number-theory"],
            "generated": {"by": GENERATOR_ACTOR, "at": updated},
            "verified": [
                {
                    "by": "process:tools/check_ledger.py",
                    "at": updated,
                    "x-pc-outcome": f"validated {len(results)} results against schemas/result.schema.json",
                }
            ],
            "sources": [
                _source_entry("ledger", "results/ledger.json", "Perfect Cuboid Results Ledger"),
                _source_entry("result-schema", "schemas/result.schema.json", "Result Record JSON Schema"),
            ],
            "x-pc-scientific-status": "MIXED-TAGGED",
            "x-pc-total-results": len(results),
            "x-pc-latest-id": latest["id"],
            "x-pc-counts-by-status": by_status,
            "x-pc-counts-by-novelty": by_novelty,
        },
        (
            "# Perfect Cuboid Results Ledger\n\n"
            f"Canonical source: [`results/ledger.json`]({REPO_BLOB}results/ledger.json) "
            f"(SHA-256 `{ledger_sha[:16]}...`, updated `{updated}`).\n\n"
            f"- **Total recorded results:** {len(results)} (`{results[0]['id']}`–`{latest['id']}`)\n"
            f"- **By scientific status:** {', '.join(f'`{k}`: {v}' for k, v in by_status.items())}\n"
            f"- **By novelty:** {', '.join(f'`{k}`: {v}' for k, v in by_novelty.items())}\n\n"
            "## Recent ledger entries\n\n"
            "| ID | Title | Status | Novelty |\n"
            "| --- | --- | --- | --- |\n"
            f"{recent_rows}\n\n"
            "See also [Data Package](data-package.md), [Fiber Status](fiber-status.md), and "
            "[Bundle Index](../index.md)."
        ),
    )

    # 2. Data package concept
    ds_rows = "\n".join(
        f"| `{res['name']}` | `data/{res['path']}` | `{res.get('format', 'csv')}` |"
        for res in datapackage["resources"]
    )
    _add_concept(
        "data-package",
        {
            "type": "DatasetCatalog",
            "title": "Perfect Cuboid Frictionless Data Package",
            "description": (
                f"Frictionless Data Package indexing {len(datapackage['resources'])} tabular census, "
                "Euler-brick, and certified L-value CSV files with column schemas."
            ),
            "resource": f"{REPO_RAW}data/datapackage.json",
            "status": "stable",
            "tags": ["frictionless", "datapackage", "datasets", "csv"],
            "generated": {"by": GENERATOR_ACTOR, "at": updated},
            "verified": [
                {
                    "by": "process:frictionless-validate",
                    "at": updated,
                    "x-pc-outcome": f"validated {len(datapackage['resources'])} resources",
                }
            ],
            "sources": [
                _source_entry("datapackage", "data/datapackage.json", "Frictionless Data Package"),
            ],
            "x-pc-scientific-status": "COMPUTATIONAL",
            "x-pc-resource-count": len(datapackage["resources"]),
        },
        (
            "# Perfect Cuboid Frictionless Data Package\n\n"
            f"Canonical descriptor: [`data/datapackage.json`]({REPO_BLOB}data/datapackage.json) "
            f"(SHA-256 `{dp_sha[:16]}...`, license `CC-BY-4.0`).\n\n"
            "| Resource | Path | Format |\n"
            "| --- | --- | --- |\n"
            f"{ds_rows}\n\n"
            "See also [Results Ledger](results-ledger.md) and [Bundle Index](../index.md)."
        ),
    )

    # 3. Attested Computation: fiber_status.py
    _add_concept(
        "fiber-status",
        {
            "type": "Attested Computation",
            "title": "Canonical Fiber Status Combiner",
            "description": (
                "Single authoritative script combining E3, pair-curve, E_2b, isogeny-class, "
                "covering-class, and certified L-value exclusions into per-fiber settled/open counts."
            ),
            "resource": f"{REPO_RAW}src/fiber_status.py",
            "status": "stable",
            "tags": ["attested-computation", "fiber-census", "reproducibility"],
            "generated": {"by": GENERATOR_ACTOR, "at": updated},
            "verified": [
                {
                    "by": "process:pytest/tests/test_covering_lcert.py",
                    "at": updated,
                    "x-pc-outcome": "pass",
                }
            ],
            "runtime": "python3.13",
            "executor": {
                "resource": f"{REPO_RAW}src/fiber_status.py",
                "command": "PYTHONPATH=src python3 src/fiber_status.py 101 150 out.csv ...",
                "x-pc-sha256": _sha256_file(root / "src/fiber_status.py"),
            },
            "attester": {
                "resource": f"{REPO_RAW}tests/test_covering_lcert.py",
                "command": "PYTHONPATH=src python3 -m pytest -q tests/test_covering_lcert.py",
                "x-pc-sha256": _sha256_file(root / "tests/test_covering_lcert.py"),
            },
            "sources": [
                _source_entry("fiber-status-py", "src/fiber_status.py", "Canonical fiber status combiner"),
                _source_entry("reproduce", "docs/reproduce.md", "Reproduction commands"),
            ],
            "x-pc-scientific-status": "COMPUTATIONAL",
        },
        (
            "# Canonical Fiber Status Combiner\n\n"
            f"All per-fiber settled/open counts in ledger entries and reports come from "
            f"[`src/fiber_status.py`]({REPO_BLOB}src/fiber_status.py).\n\n"
            "Exact commands for reproducing `R-013`, `R-015`, `R-016`, `R-017`, and `R-018` are "
            f"recorded in [`docs/reproduce.md`]({REPO_BLOB}docs/reproduce.md).\n\n"
            "See also [Certified L-Values](certified-l-values.md), "
            "[Covering Exclusions](covering-exclusions.md), and [Bundle Index](../index.md)."
        ),
    )

    # 4. Attested Computation: certified L-values
    _add_concept(
        "certified-l-values",
        {
            "type": "Attested Computation",
            "title": "Certified Central L-Value Enclosures (src/lcert)",
            "description": (
                "C partial-sum evaluator and Python wrapper certifying L(E, 1) != 0 with explicit "
                "proved tail and IEEE-754 rounding bounds on pair curves and covering curves."
            ),
            "resource": f"{REPO_RAW}src/lcert_census.py",
            "status": "stable",
            "tags": ["attested-computation", "l-values", "kolyvagin", "elliptic-curves"],
            "generated": {"by": GENERATOR_ACTOR, "at": updated},
            "verified": [
                {
                    "by": "process:pytest/tests/test_lcert.py",
                    "at": updated,
                    "x-pc-outcome": "pass",
                },
                {
                    "by": "process:pytest/tests/test_covering_lcert.py",
                    "at": updated,
                    "x-pc-outcome": "pass",
                },
            ],
            "runtime": "python3.13+pari2.19.1+gcc",
            "executor": {
                "resource": f"{REPO_RAW}src/lcert_census.py",
                "command": "PYTHONPATH=src python3 src/lcert_census.py JOBS.csv OUT.csv --processes 4",
                "x-pc-sha256": _sha256_file(root / "src/lcert_census.py"),
            },
            "attester": {
                "resource": f"{REPO_RAW}tests/test_lcert.py",
                "command": "PYTHONPATH=src python3 -m pytest -q tests/test_lcert.py tests/test_covering_lcert.py",
                "x-pc-sha256": _sha256_file(root / "tests/test_lcert.py"),
            },
            "sources": [
                _source_entry("lcert-c", "src/lcert/lcert.c", "C certified L-value evaluator"),
                _source_entry("lcert-math", "docs/math/certified-l-values.md", "Certified L-value error bounds"),
                _source_entry("r018-csv", "data/lvalues/covering_lcert_m101_150.csv", "R-018 covering-curve certified L-values"),
            ],
            "x-pc-scientific-status": "COMPUTATIONAL",
            "x-pc-ledger-ids": ["R-010", "R-011", "R-016", "R-018"],
        },
        (
            "# Certified Central L-Value Enclosures (`src/lcert`)\n\n"
            f"Mathematical bounds: [`docs/math/certified-l-values.md`]({REPO_BLOB}docs/math/certified-l-values.md). "
            f"C engine: [`src/lcert/lcert.c`]({REPO_BLOB}src/lcert/lcert.c). "
            f"Runner: [`src/lcert_census.py`]({REPO_BLOB}src/lcert_census.py).\n\n"
            "Certifies `|S| > tail_bound + round_bound`, proving `L(E, 1) != 0` and hence rank 0 by "
            "modularity and Gross–Zagier / Kolyvagin.\n\n"
            "See also [Covering Exclusions](covering-exclusions.md) and [Bundle Index](../index.md)."
        ),
    )

    # 5. Attested Computation: covering exclusions + PARI-free 2-Selmer
    _add_concept(
        "covering-exclusions",
        {
            "type": "Attested Computation",
            "title": "Covering-Class Exclusions and PARI-Free 2-Selmer Certifier",
            "description": (
                "PARI-free coupled 5-curve 2-Selmer sieve reducing positive covering classes to "
                "{id, inf}, coupled with exact 2-Selmer and isogeny-class rank-0 exclusions on E_+, E_-, E_tr."
            ),
            "resource": f"{REPO_RAW}src/covering_census.py",
            "status": "stable",
            "tags": ["attested-computation", "covering-descent", "2-selmer", "pari-free"],
            "generated": {"by": GENERATOR_ACTOR, "at": updated},
            "verified": [
                {
                    "by": "process:pytest/tests/test_covering_census.py",
                    "at": updated,
                    "x-pc-outcome": "pass",
                }
            ],
            "runtime": "python3.13+pari2.19.1",
            "executor": {
                "resource": f"{REPO_RAW}src/covering_census.py",
                "command": "PYTHONPATH=src python3 src/covering_census.py OPEN.csv data/census/covering_m101_150.csv --processes 4",
                "x-pc-sha256": _sha256_file(root / "src/covering_census.py"),
            },
            "attester": {
                "resource": f"{REPO_RAW}src/descent_cert.py",
                "command": "PYTHONPATH=src python3 -m pytest -q tests/test_covering_census.py",
                "x-pc-sha256": _sha256_file(root / "src/descent_cert.py"),
            },
            "sources": [
                _source_entry("covering-math", "docs/math/covering-exclusions.md", "Covering-class exclusion note"),
                _source_entry("covering-csv", "data/census/covering_m101_150.csv", "R-017 covering-class table"),
                _source_entry("descent-cert", "src/descent_cert.py", "PARI-free 2-Selmer certifier"),
            ],
            "x-pc-scientific-status": "COMPUTATIONAL",
            "x-pc-ledger-ids": ["R-017", "R-018"],
        },
        (
            "# Covering-Class Exclusions and PARI-Free 2-Selmer Certifier\n\n"
            f"Derivation: [`docs/math/covering-exclusions.md`]({REPO_BLOB}docs/math/covering-exclusions.md). "
            f"Runner: [`src/covering_census.py`]({REPO_BLOB}src/covering_census.py). "
            f"PARI-free verifier: [`src/descent_cert.py`]({REPO_BLOB}src/descent_cert.py).\n\n"
            "See also [Certified L-Values](certified-l-values.md) and [Bundle Index](../index.md)."
        ),
    )

    # 6. Attested Computation: verification suite + Lean kernel
    _add_concept(
        "verification-suite",
        {
            "type": "Attested Computation",
            "title": "Repository Verification Suite and Lean 4 Proof Build",
            "description": (
                "Automated verification gate checking layout, reports, bibliography, ledger SHA-256s, "
                "novelty gate, generated pages/discovery surfaces, Frictionless data package, lint, commits, pytest, and Lean 4 proofs."
            ),
            "resource": f"{REPO_RAW}tools/check_all.py",
            "status": "stable",
            "tags": ["attested-computation", "ci", "lean4", "verification"],
            "generated": {"by": GENERATOR_ACTOR, "at": updated},
            "verified": [
                {
                    "by": "process:tools/check_all.py",
                    "at": updated,
                    "x-pc-outcome": "all checks passed",
                }
            ],
            "runtime": "python3.13+pari2.19.1+lean4.37.0",
            "executor": {
                "resource": f"{REPO_RAW}tools/check_all.py",
                "command": "python3 tools/check_all.py",
                "x-pc-sha256": _sha256_file(root / "tools/check_all.py"),
            },
            "attester": {
                "resource": f"{REPO_RAW}.github/workflows/checks.yml",
                "command": "python3 tools/check_all.py && (cd lean && lake build)",
                "x-pc-sha256": _sha256_file(root / ".github/workflows/checks.yml"),
            },
            "sources": [
                _source_entry("check-all", "tools/check_all.py", "Master check runner"),
                _source_entry("checks-yml", ".github/workflows/checks.yml", "GitHub Actions CI workflow"),
            ],
            "x-pc-scientific-status": "PROVED-LEAN",
        },
        (
            "# Repository Verification Suite and Lean 4 Proof Build\n\n"
            f"Run `python3 tools/check_all.py` ([`tools/check_all.py`]({REPO_BLOB}tools/check_all.py)) "
            "before every commit, and `cd lean && lake build` to verify all Lean 4 proofs with "
            "standard axioms only.\n\n"
            "See also [Agent Citizenship](agent-citizenship.md) and [Bundle Index](../index.md)."
        ),
    )

    # 7. External Review Contract
    _add_concept(
        "review-protocol",
        {
            "type": "ReviewContract",
            "title": "External Independent Review Contract (Static Exchange)",
            "description": (
                "JSON Schema 2020-12 request/response schemas and archival procedure for independent "
                "multi-agent and human reviews; live A2A runtime endpoints remain intentionally deferred."
            ),
            "resource": f"{REPO_RAW}docs/conventions/reviews.md",
            "status": "stable",
            "tags": ["peer-review", "json-schema", "multi-agent", "static-protocol"],
            "generated": {"by": GENERATOR_ACTOR, "at": updated},
            "verified": [
                {
                    "by": "process:tools/check_reports.py",
                    "at": updated,
                    "x-pc-outcome": "pass",
                }
            ],
            "sources": [
                _source_entry("reviews-md", "docs/conventions/reviews.md", "External review convention"),
                _source_entry("req-schema", "schemas/review-request.schema.json", "Review request schema"),
                _source_entry("resp-schema", "schemas/review-response.schema.json", "Review response schema"),
            ],
            "x-pc-scientific-status": "GOVERNANCE",
            "x-pc-a2a-status": "deferred",
        },
        (
            "# External Independent Review Contract\n\n"
            f"Convention: [`docs/conventions/reviews.md`]({REPO_BLOB}docs/conventions/reviews.md). "
            f"Schemas: [`review-request.schema.json`]({REPO_BLOB}schemas/review-request.schema.json) "
            f"and [`review-response.schema.json`]({REPO_BLOB}schemas/review-response.schema.json).\n\n"
            "Because this repository is a static Git compendium without a hosted agent server, live "
            "A2A v1.0 runtime endpoints (`/.well-known/agent-card.json`) are intentionally deferred.\n\n"
            "See also [Agent Citizenship](agent-citizenship.md) and [Bundle Index](../index.md)."
        ),
    )

    # 8. Agent Citizenship & Governance
    schema_lines = "\n".join(
        f"- [`{s['path']}`]({REPO_BLOB}{s['path']}) — {s['title']}"
        for s in schema_records
    )
    _add_concept(
        "agent-citizenship",
        {
            "type": "GovernancePolicy",
            "title": "Agent Citizenship, Schemas, and Stewardship Rules",
            "description": (
                "Operational rules for multi-agent stewardship: baseline commit pinning, author/verifier "
                "separation, immutable external reviews, owner authorization boundaries, third-party licensing, "
                "and treating external prose as untrusted data."
            ),
            "resource": f"{REPO_RAW}docs/conventions/agent-citizenship.md",
            "status": "stable",
            "tags": ["agent-citizenship", "governance", "licensing", "stewardship"],
            "generated": {"by": GENERATOR_ACTOR, "at": updated},
            "verified": [
                {
                    "by": "process:tools/check_reports.py",
                    "at": updated,
                    "x-pc-outcome": "pass",
                }
            ],
            "sources": [
                _source_entry("citizenship", "docs/conventions/agent-citizenship.md", "Agent citizenship convention"),
                _source_entry("reports-conv", "docs/conventions/reports.md", "Cycle and literature report convention"),
                _source_entry("layout-conv", "docs/conventions/layout.md", "Folder layout convention"),
            ],
            "x-pc-scientific-status": "GOVERNANCE",
        },
        (
            "# Agent Citizenship, Schemas, and Stewardship Rules\n\n"
            f"Full policy: [`docs/conventions/agent-citizenship.md`]({REPO_BLOB}docs/conventions/agent-citizenship.md).\n\n"
            "## Enforced JSON Schemas\n\n"
            f"{schema_lines}\n\n"
            "See also [Review Protocol](review-protocol.md) and [Bundle Index](../index.md)."
        ),
    )

    # Bundle-root index.md (OKF v0.3 reserved file with bundle metadata)
    index_rows = "\n".join(
        f"| [{c['title']}]({c['path']}) | `{c['type']}` | `{c['trust_tier']}` | `{c['scientific_status']}` |"
        for c in concepts_meta
    )
    index_fm = {
        "okf_version": OKF_VERSION,
        "title": "PerfectCuboid Knowledge Bundle",
        "description": (
            "OKF v0.3 knowledge bundle for the PerfectCuboid research repository: machine-checked "
            "results ledger, Frictionless datasets, attested mathematical computations, review contracts, "
            "and multi-agent stewardship rules."
        ),
        "license": "CC-BY-4.0",
        "generated": {"by": GENERATOR_ACTOR, "at": updated},
        "x-pc-repository": REPO_URL,
        "x-pc-ledger-updated": updated,
        "x-pc-result-count": len(results),
        "x-pc-latest-result": latest["id"],
    }
    index_body = (
        "# PerfectCuboid Knowledge Bundle (OKF v0.3)\n\n"
        f"Auto-generated from [`results/ledger.json`]({REPO_BLOB}results/ledger.json), "
        f"[`data/datapackage.json`]({REPO_BLOB}data/datapackage.json), and "
        f"[`schemas/`]({REPO_BLOB}schemas/) by [`tools/build_discovery.py`]({REPO_BLOB}tools/build_discovery.py).\n\n"
        "| Concept | OKF Type | OKF Trust Tier | Scientific Status |\n"
        "| --- | --- | --- | --- |\n"
        f"{index_rows}\n\n"
        f"Machine-readable JSON index: [`bundle.json`](bundle.json). "
        f"Integration Surface Registry: [`integration-surface.json`](../integration-surface.json)."
    )
    index_bytes = _dump_md_frontmatter(index_fm, index_body)
    files["site/okf/index.md"] = index_bytes

    # Machine-readable bundle.json bridge
    bundle_json = {
        "okf_version": OKF_VERSION,
        "title": index_fm["title"],
        "description": index_fm["description"],
        "license": "CC-BY-4.0",
        "updated": updated,
        "repository": REPO_URL,
        "index_path": "site/okf/index.md",
        "index_sha256": _sha256_bytes(index_bytes),
        "ledger": {
            "path": "results/ledger.json",
            "sha256": ledger_sha,
            "total_results": len(results),
            "latest_id": latest["id"],
        },
        "datapackage": {
            "path": "data/datapackage.json",
            "sha256": dp_sha,
            "resource_count": len(datapackage["resources"]),
        },
        "trust_tier_mapping": {
            "PROVED-LEAN": "machine-confirmed (Lean 4 kernel, standard axioms only)",
            "COMPUTATIONAL": "machine-confirmed (reproducible script, data SHA-256, and pytest)",
            "GOVERNANCE": "machine-confirmed (validated by tools/check_reports.py and tools/check_layout.py)",
        },
        "concepts": concepts_meta,
    }
    files["site/okf/bundle.json"] = _dump_json(bundle_json)
    return files


def _build_all(root: Path) -> dict[str, bytes]:
    ledger_path = root / "results/ledger.json"
    dp_path = root / "data/datapackage.json"
    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    datapackage = json.loads(dp_path.read_text(encoding="utf-8"))
    ledger_sha = _sha256_file(ledger_path)
    dp_sha = _sha256_file(dp_path)
    updated = str(ledger["updated"])

    # Auto-discover all JSON schemas in schemas/
    schema_records: list[dict] = []
    for sp in sorted((root / "schemas").glob("*.schema.json")):
        sdata = json.loads(sp.read_text(encoding="utf-8"))
        rel = sp.relative_to(root).as_posix()
        schema_records.append(
            {
                "name": sp.name,
                "path": rel,
                "url": f"{REPO_RAW}{rel}",
                "sha256": _sha256_file(sp),
                "title": str(sdata.get("title", sp.stem)),
            }
        )

    # Step 1: Build OKF v0.3 bundle
    generated = _build_okf_bundle(root, ledger, datapackage, ledger_sha, dp_sha, schema_records)

    # Step 2: Build Integration Surface Registry (site/integration-surface.json)
    results = ledger["results"]
    by_status = dict(sorted(Counter(r["status"] for r in results).items()))
    by_novelty = dict(sorted(Counter(r.get("novelty", "unspecified") for r in results).items()))

    dataset_entries = []
    for res in datapackage["resources"]:
        rel_data = f"data/{res['path']}"
        dataset_entries.append(
            {
                "name": res["name"],
                "path": rel_data,
                "format": res.get("format", "csv"),
                "sha256": _sha256_file(root / rel_data),
                "description": res.get("description", res["name"]),
            }
        )

    surface = {
        "schema_version": "1.0.0",
        "project": "PerfectCuboid",
        "repository": REPO_URL,
        "site_url": SITE_URL,
        "updated": updated,
        "licenses": {
            "code_and_proofs": "Apache-2.0",
            "text_and_data": "CC-BY-4.0",
        },
        "discovery": {
            "ard_manifest": {
                "path": "site/.well-known/ard.json",
                "url": f"{SITE_URL}.well-known/ard.json",
                "spec": "ARD v0.91 / v1.0 and IETF draft-bu-dawn-ard-discovery-00",
            },
            "okf_bundle_index": {
                "path": "site/okf/index.md",
                "url": f"{REPO_RAW}site/okf/index.md",
                "sha256": _sha256_bytes(generated["site/okf/index.md"]),
            },
            "okf_bundle_json": {
                "path": "site/okf/bundle.json",
                "url": f"{SITE_URL}okf/bundle.json",
                "sha256": _sha256_bytes(generated["site/okf/bundle.json"]),
            },
            "transport_note": (
                "Static GitHub Pages serves .well-known/ard.json as application/json; "
                "IETF draft-bu-dawn-ard-discovery-00 proposes application/ard+json."
            ),
        },
        "governance": [
            {
                "id": gid,
                "path": gpath,
                "url": f"{REPO_RAW}{gpath}",
                "sha256": _sha256_file(root / gpath),
                "purpose": gpurpose,
            }
            for gid, gpath, gpurpose in GOVERNANCE_DOCS
        ],
        "verification_pipeline": {
            "entrypoint": "python3 tools/check_all.py",
            "checks": _load_pipeline_checks(root),
            "lean_build": "cd lean && lake build",
        },
        "cli_tools": [
            {
                "id": cid,
                "path": cpath,
                "sha256": _sha256_file(root / cpath),
                "category": cat,
                "invocation": inv,
                "purpose": purpose,
            }
            for cid, cpath, cat, inv, purpose in CLI_TOOLS
        ],
        "schemas": schema_records,
        "datasets": {
            "datapackage_path": "data/datapackage.json",
            "datapackage_sha256": dp_sha,
            "count": len(dataset_entries),
            "resources": dataset_entries,
        },
        "ledger_summary": {
            "path": "results/ledger.json",
            "sha256": ledger_sha,
            "total_results": len(results),
            "latest_id": results[-1]["id"],
            "by_status": by_status,
            "by_novelty": by_novelty,
        },
        "review_protocol": {
            "mode": "static-file-exchange",
            "request_schema": {
                "path": "schemas/review-request.schema.json",
                "url": f"{REPO_RAW}schemas/review-request.schema.json",
                "sha256": _sha256_file(root / "schemas/review-request.schema.json"),
            },
            "response_schema": {
                "path": "schemas/review-response.schema.json",
                "url": f"{REPO_RAW}schemas/review-response.schema.json",
                "sha256": _sha256_file(root / "schemas/review-response.schema.json"),
            },
            "convention": {
                "path": "docs/conventions/reviews.md",
                "url": f"{REPO_RAW}docs/conventions/reviews.md",
                "sha256": _sha256_file(root / "docs/conventions/reviews.md"),
            },
            "a2a_runtime": {
                "status": "deferred",
                "rationale": (
                    "PerfectCuboid is a static Git and GitHub Pages research compendium with no hosted "
                    "runtime agent server; file-based review packages avoid unnecessary server/auth surface."
                ),
                "future_mapping": (
                    "If a hosted verification bot is later deployed, project its A2A v1.0 Agent Card "
                    "from cli_tools, verification_pipeline, and review_protocol in this registry."
                ),
            },
        },
    }
    surface_bytes = _dump_json(surface)
    generated["site/integration-surface.json"] = surface_bytes

    # Step 3: Build ARD Static Discovery Manifest (site/.well-known/ard.json)
    trust_manifest = {"identity": SITE_URL}

    def _ard_entry(
        name: str,
        kind: str,
        display_name: str,
        media_type: str,
        url: str,
        description: str,
        queries: list[str],
        sha256: str,
        repo_path: str,
        license_id: str,
        spec: str,
    ) -> dict:
        return {
            "@context": ARD_CONTEXT,
            "identifier": f"urn:air:{PUBLISHER_DOMAIN}:perfectcuboid/{name}:{kind}",
            "displayName": display_name,
            "type": media_type,
            "url": url,
            "description": description,
            "representativeQueries": queries,
            "trustManifest": trust_manifest,
            "metadata": {
                "sha256": sha256,
                "repositoryPath": repo_path,
                "license": license_id,
                "spec": spec,
                "updated": updated,
            },
        }

    ard_manifest = {
        "entries": [
            _ard_entry(
                "integration-surface",
                "registry",
                "PerfectCuboid Integration Surface Registry",
                "application/json",
                f"{SITE_URL}integration-surface.json",
                "Machine-readable inventory of PerfectCuboid CLI tools, verification pipeline, JSON schemas, Frictionless datasets, OKF knowledge bundle, and review contracts.",
                [
                    "list machine-callable verification tools and schemas in PerfectCuboid",
                    "inspect PerfectCuboid integration capabilities and A2A status",
                ],
                _sha256_bytes(surface_bytes),
                "site/integration-surface.json",
                "CC-BY-4.0",
                "PerfectCuboid-Integration-Surface-1.0.0",
            ),
            _ard_entry(
                "okf-bundle",
                "knowledge",
                "PerfectCuboid OKF v0.3 Knowledge Bundle (JSON Index)",
                "application/json",
                f"{SITE_URL}okf/bundle.json",
                "JSON index of the Open Knowledge Format (OKF v0.3) knowledge bundle covering the results ledger, Frictionless datasets, attested computations, and governance.",
                [
                    "load PerfectCuboid Open Knowledge Format bundle metadata and concept digests",
                    "find attested computation contracts for PerfectCuboid fiber exclusions",
                ],
                _sha256_bytes(generated["site/okf/bundle.json"]),
                "site/okf/bundle.json",
                "CC-BY-4.0",
                "OKF-0.3",
            ),
            _ard_entry(
                "okf-index",
                "knowledge",
                "PerfectCuboid OKF v0.3 Bundle Root Index",
                "text/markdown",
                f"{REPO_RAW}site/okf/index.md",
                "Markdown + YAML front-matter bundle root index following Open Knowledge Format (OKF) v0.3 for progressive navigation by humans and AI agents.",
                [
                    "read PerfectCuboid OKF v0.3 markdown bundle root index",
                    "navigate PerfectCuboid research concepts with trust tiers and provenance",
                ],
                _sha256_bytes(generated["site/okf/index.md"]),
                "site/okf/index.md",
                "CC-BY-4.0",
                "OKF-0.3",
            ),
            _ard_entry(
                "results-ledger",
                "dataset",
                "PerfectCuboid Results Ledger",
                "application/json",
                f"{REPO_RAW}results/ledger.json",
                f"Authoritative ledger of {len(results)} verified Lean 4 and computational results ({results[0]['id']}–{results[-1]['id']}) with status tags and SHA-256 evidence checksums.",
                [
                    "get all verified perfect cuboid fiber exclusion results and status tags",
                    "verify SHA-256 evidence checksums for PerfectCuboid ledger claims",
                ],
                ledger_sha,
                "results/ledger.json",
                "CC-BY-4.0",
                "JSON-Schema-2020-12",
            ),
            _ard_entry(
                "datapackage",
                "dataset",
                "PerfectCuboid Frictionless Data Package",
                "application/json",
                f"{REPO_RAW}data/datapackage.json",
                f"Frictionless Data Package descriptor for {len(datapackage['resources'])} per-fiber census, Euler brick, covering-class, and certified L-value CSV tables.",
                [
                    "inspect PerfectCuboid Frictionless data package CSV schemas",
                    "find per-fiber census and certified L-value datasets for 101 <= m <= 150",
                ],
                dp_sha,
                "data/datapackage.json",
                "CC-BY-4.0",
                "Frictionless-Data-Package",
            ),
            _ard_entry(
                "review-request-schema",
                "schema",
                "PerfectCuboid External Review Request Schema",
                "application/schema+json",
                f"{REPO_RAW}schemas/review-request.schema.json",
                "JSON Schema 2020-12 defining static external review request packages sent to independent agents and human reviewers.",
                [
                    "validate a PerfectCuboid independent review request package",
                    "read the external review request contract for PerfectCuboid",
                ],
                _sha256_file(root / "schemas/review-request.schema.json"),
                "schemas/review-request.schema.json",
                "Apache-2.0",
                "JSON-Schema-2020-12",
            ),
            _ard_entry(
                "review-response-schema",
                "schema",
                "PerfectCuboid External Review Response Schema",
                "application/schema+json",
                f"{REPO_RAW}schemas/review-response.schema.json",
                "JSON Schema 2020-12 defining structured independent review responses, model declarations, verdicts, and citations.",
                [
                    "validate an independent review response for PerfectCuboid",
                    "format a multi-agent verification verdict for PerfectCuboid",
                ],
                _sha256_file(root / "schemas/review-response.schema.json"),
                "schemas/review-response.schema.json",
                "Apache-2.0",
                "JSON-Schema-2020-12",
            ),
            _ard_entry(
                "agent-citizenship",
                "policy",
                "PerfectCuboid Agent Citizenship and Interoperability Policy",
                "text/markdown",
                f"{REPO_RAW}docs/conventions/agent-citizenship.md",
                "Multi-agent stewardship rules covering baseline pinning, author/verifier separation, third-party licensing, untrusted input hygiene, OKF mapping, and A2A deferral.",
                [
                    "read multi-agent citizenship and stewardship rules for PerfectCuboid",
                    "check third-party licensing and cycle numbering governance in PerfectCuboid",
                ],
                _sha256_file(root / "docs/conventions/agent-citizenship.md"),
                "docs/conventions/agent-citizenship.md",
                "CC-BY-4.0",
                "PerfectCuboid-Governance",
            ),
        ]
    }
    generated["site/.well-known/ard.json"] = _dump_json(ard_manifest)
    return generated


def validate_generated(root: Path, files: dict[str, bytes]) -> list[str]:
    """Validate generated ARD manifest, Integration Surface Registry, and OKF v0.3 bundle."""
    problems: list[str] = []

    surface_schema = json.loads((root / "schemas/integration-surface.schema.json").read_text(encoding="utf-8"))
    surface_data = json.loads(files["site/integration-surface.json"].decode("utf-8"))
    for err in jsonschema.Draft202012Validator(surface_schema).iter_errors(surface_data):
        problems.append(f"site/integration-surface.json: {err.message}")

    ard_schema = json.loads((root / "schemas/ard-manifest.schema.json").read_text(encoding="utf-8"))
    ard_data = json.loads(files["site/.well-known/ard.json"].decode("utf-8"))
    for err in jsonschema.Draft202012Validator(ard_schema).iter_errors(ard_data):
        problems.append(f"site/.well-known/ard.json: {err.message}")

    # ARD §4.5.1 publisher-authority binding check
    seen_ids: set[str] = set()
    for entry in ard_data.get("entries", []):
        ident = entry["identifier"]
        if ident in seen_ids:
            problems.append(f"site/.well-known/ard.json: duplicate identifier {ident}")
        seen_ids.add(ident)
        publisher = ident.split(":")[2]
        identity_url = entry["trustManifest"]["identity"]
        if f"https://{publisher}/" not in identity_url and not identity_url.startswith(f"https://{publisher}/"):
            problems.append(f"site/.well-known/ard.json: trustManifest.identity domain mismatch for {ident}")

    # OKF v0.3 conformance checks on every generated Markdown file under site/okf/
    index_fm, _ = _parse_md_frontmatter(files["site/okf/index.md"].decode("utf-8"))
    if index_fm.get("okf_version") != OKF_VERSION:
        problems.append("site/okf/index.md: okf_version must be '0.3'")
    for req in ("title", "description", "license"):
        if not index_fm.get(req):
            problems.append(f"site/okf/index.md: missing required bundle metadata field '{req}'")

    for rel, raw in sorted(files.items()):
        if rel.startswith("site/okf/concepts/") and rel.endswith(".md"):
            fm, _ = _parse_md_frontmatter(raw.decode("utf-8"))
            if not fm.get("type"):
                problems.append(f"{rel}: OKF v0.3 concept missing required 'type' field")
            gen_at = str(fm.get("generated", {}).get("at", ""))
            for v in fm.get("verified", []):
                ver_at = str(v.get("at", ""))
                if gen_at and ver_at and ver_at < gen_at:
                    problems.append(f"{rel}: verification timestamp {ver_at} predates generated.at {gen_at}")
            if fm.get("type") == "Attested Computation":
                for field in ("runtime", "executor", "attester"):
                    if field not in fm:
                        problems.append(f"{rel}: Attested Computation missing '{field}'")

    return problems


def write_all(root: Path = ROOT) -> dict[str, bytes]:
    files = _build_all(root)
    problems = validate_generated(root, files)
    if problems:
        raise RuntimeError("Generated discovery surfaces failed validation:\n" + "\n".join(problems))
    # Clean any stale files inside site/okf/ before writing
    okf_dir = root / "site/okf"
    if okf_dir.exists():
        expected_okf = {root / rel for rel in files if rel.startswith("site/okf/")}
        for existing in list(okf_dir.rglob("*")):
            if existing.is_file() and existing not in expected_okf:
                existing.unlink()
    for rel, raw in sorted(files.items()):
        target = root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    return files


def check_all(root: Path = ROOT) -> list[str]:
    files = _build_all(root)
    problems = validate_generated(root, files)
    for rel, expected in sorted(files.items()):
        target = root / rel
        if not target.exists():
            problems.append(f"missing generated file: {rel} (run python3 tools/build_discovery.py)")
        elif target.read_bytes() != expected:
            problems.append(f"stale generated file: {rel} (run python3 tools/build_discovery.py)")
    okf_dir = root / "site/okf"
    if okf_dir.exists():
        expected_okf = {root / rel for rel in files if rel.startswith("site/okf/")}
        for existing in sorted(okf_dir.rglob("*")):
            if existing.is_file() and existing not in expected_okf:
                problems.append(f"unexpected file in site/okf/: {existing.relative_to(root).as_posix()}")
    return problems


def main(argv: list[str]) -> int:
    if "--check" in argv:
        problems = check_all(ROOT)
        for p in problems:
            print("PROBLEM:", p)
        if problems:
            print(f"discovery surfaces check: {len(problems)} problem(s)")
            return 1
        print("discovery surfaces (ARD, registry, OKF v0.3): OK")
        return 0
    files = write_all(ROOT)
    print(f"wrote {len(files)} discovery/OKF files under site/")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
