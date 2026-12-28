"""Generate and verify static agent discovery, Integration Surface Registry, OKF v0.3, W3C PROV, RO-Crate, CodeMeta, and SBOM.

Builds synchronized static surfaces from results/ledger.json, data/datapackage.json,
CITATION.cff, lean/lakefile.toml, lean/lean-toolchain, and schemas/:
  1. codemeta.json                 CodeMeta 2.0 software metadata crosswalk (from CITATION.cff)
  2. site/sbom.cdx.json            CycloneDX 1.5 software bill of materials
  3. site/provenance/prov.jsonld   W3C PROV-JSONLD provenance graph
  4. site/okf/                     OKF v0.3 Markdown + YAML knowledge bundle and bundle.json
  5. site/ro-crate-metadata.json   RO-Crate 1.1 JSON-LD scholarly research object descriptor
  6. site/integration-surface.json Machine-readable Integration Surface Registry + FAIR profile
  7. site/.well-known/ard.json     Static ARD discovery manifest (v0.91 / v1.0 / IETF DAWN)

Run from the repository root:
    python3 tools/build_discovery.py          # write all generated files
    python3 tools/build_discovery.py --check  # verify files on disk are up to date and valid
"""
from __future__ import annotations

import ast
import hashlib
import json
import re
import sys
import tomllib
import uuid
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
RO_CRATE_CONTEXT = "https://w3id.org/ro/crate/1.1/context"
RO_CRATE_SPEC = "https://w3id.org/ro/crate/1.1"
CODEMETA_CONTEXT = "https://doi.org/10.5063/schema/codemeta-2.0"
CYCLONEDX_SPEC = "1.5"
PROV_NS = "http://www.w3.org/ns/prov#"
OKF_VERSION = "0.3"
GENERATOR_ACTOR = "perfect-cuboid/build_discovery.py"

MSC2020_TERMS = [
    ("11D25", "Cubic and quartic Diophantine equations"),
    ("11G05", "Elliptic curves over global fields"),
    ("11Y50", "Computer solution of Diophantine equations"),
    ("68V20", "Formalization of mathematics in connection with theorem provers"),
]

SOFTWARE_STACK = [
    ("pari-gp", "PARI/GP", "2.19.1", "https://pari.math.u-bordeaux.fr/"),
    ("cypari2", "cypari2", "2.2.9", "https://github.com/sagemath/cypari2"),
    ("python", "Python", "3.13", "https://www.python.org/"),
    ("gcc", "GCC", "13.3.0", "https://gcc.gnu.org/"),
    ("lean4", "Lean 4", "4.37.0", "https://lean-lang.org/"),
]

# Verification and check-suite Python packages installed in CI, at the versions in tools/requirements.txt.
CI_PYTHON_PACKAGES = [
    ("cysignals", "Signal handling for Cython / cypari2"),
    ("jsonschema", "JSON Schema Draft 2020-12 validator"),
    ("pyyaml", "YAML parser for report front matter and CFF"),
    ("frictionless", "Frictionless Data Package validator"),
    ("ruff", "Python linter and style checker"),
    ("pytest", "Unit and regression test runner"),
    ("reuse", "REUSE 3.3 SPDX licensing compliance checker"),
    ("roc-validator", "RO-Crate 1.1 SHACL profile validator"),
    ("rdflib", "RDF and JSON-LD parser"),
    ("pyshacl", "W3C SHACL graph validator for PROV-O"),
]

GOVERNANCE_DOCS = [
    (
        "agent-citizenship",
        "docs/conventions/agent-citizenship.md",
        "Multi-agent stewardship rules, discovery surfaces, OKF/PROV/RO-Crate/FAIR alignment, and A2A deferral policy.",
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
        "Master CI verification suite checking layout, reports, ledger, novelty gate, generated pages/surfaces, semantics, REUSE licensing, data package, lint, commits, and pytest.",
    ),
    (
        "check-reports",
        "tools/check_reports.py",
        "verification",
        "python3 tools/check_reports.py",
        "Validates cycle/literature report front matter, baseline commits, bibliography keys, search-log coverage, and local Markdown links.",
    ),
    (
        "check-semantics",
        "tools/check_semantics.py",
        "verification",
        "python3 tools/check_semantics.py",
        "Runs formal RO-Crate 1.1 (rocrate-validator), W3C PROV-O SHACL (rdflib + pyshacl), CodeMeta 2.0, and CycloneDX 1.5 SBOM validation.",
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
        "Generates and verifies codemeta.json, site/sbom.cdx.json, site/provenance/prov.jsonld, site/okf/, site/ro-crate-metadata.json, site/integration-surface.json, and site/.well-known/ard.json.",
    ),
]


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    return _sha256_bytes(path.read_bytes())


def _dump_json(obj: dict) -> bytes:
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode()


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


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def _load_pipeline_checks(root: Path) -> list[dict[str, str]]:
    """Read the canonical check names/commands from tools/check_all.py without circular import."""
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


def _build_prov_graph(root: Path, ledger: dict) -> bytes:
    """Build W3C PROV-JSONLD graph from results/ledger.json."""
    results = ledger["results"]
    known_result_ids = {r["id"] for r in results}

    agents: dict[str, dict] = {}
    entities: dict[str, dict] = {}
    activities: dict[str, dict] = {}

    def _ensure_agent(label: str) -> str:
        aid = f"pc:agent/{_slug(label)}"
        if aid not in agents:
            agents[aid] = {
                "@id": aid,
                "@type": "prov:SoftwareAgent",
                "rdfs:label": label,
            }
        return aid

    def _ensure_file_entity(rel_path: str, kind: str, sha256: str | None = None) -> str:
        eid = f"pc:file/{rel_path}"
        if eid not in entities:
            actual_sha = sha256 or (_sha256_file(root / rel_path) if (root / rel_path).is_file() else None)
            node: dict = {
                "@id": eid,
                "@type": "prov:Entity",
                "rdfs:label": rel_path,
                "pc:kind": kind,
                "schema:url": f"{REPO_RAW}{rel_path}",
            }
            if actual_sha:
                node["pc:sha256"] = actual_sha
            entities[eid] = node
        return eid

    # Register pinned software runtimes as PROV SoftwareAgents
    for sw_slug, sw_name, sw_ver, sw_url in SOFTWARE_STACK:
        aid = f"pc:software/{sw_slug}"
        agents[aid] = {
            "@id": aid,
            "@type": "prov:SoftwareAgent",
            "rdfs:label": f"{sw_name} {sw_ver}",
            "schema:softwareVersion": sw_ver,
            "schema:url": sw_url,
        }

    # Build cycle activities, result entities, evidence entities, and verification activities
    for r in results:
        rid = r["id"]
        cycle_num = int(r["first_cycle"])
        cycle_id = f"pc:activity/cycle-{cycle_num:02d}"
        if cycle_id not in activities:
            activities[cycle_id] = {
                "@id": cycle_id,
                "@type": "prov:Activity",
                "rdfs:label": f"Research Cycle {cycle_num:02d}",
                "prov:wasAssociatedWith": [],
                "prov:used": [],
            }

        producer_ids = [_ensure_agent(p) for p in r["produced_by"]]
        for pid in producer_ids:
            if pid not in activities[cycle_id]["prov:wasAssociatedWith"]:
                activities[cycle_id]["prov:wasAssociatedWith"].append(pid)

        evidence_ids = []
        for ev in r["evidence"]:
            eid = _ensure_file_entity(ev["path"], ev["kind"], ev.get("sha256"))
            evidence_ids.append(eid)
            if ev["kind"] in ("script", "data") and eid not in activities[cycle_id]["prov:used"]:
                activities[cycle_id]["prov:used"].append(eid)

        derived_from: list[str] = list(dict.fromkeys(evidence_ids))
        for dep in r.get("depends_on", []):
            ref = dep["ref"]
            if ref in known_result_ids:
                dep_id = f"pc:result/{ref}"
                if dep_id not in derived_from:
                    derived_from.append(dep_id)

        result_entity: dict = {
            "@id": f"pc:result/{rid}",
            "@type": "prov:Entity",
            "rdfs:label": f"{rid}: {r['title']}",
            "pc:resultId": rid,
            "pc:status": r["status"],
            "pc:novelty": r.get("novelty", "unspecified"),
            "dct:modified": r["updated"],
            "prov:wasGeneratedBy": cycle_id,
            "prov:wasAttributedTo": producer_ids,
            "prov:wasDerivedFrom": derived_from,
        }
        if r.get("novelty_review"):
            nr = r["novelty_review"]
            nr_eid = _ensure_file_entity(nr["path"], "novelty-review")
            result_entity["pc:noveltyReview"] = nr_eid
        entities[result_entity["@id"]] = result_entity

        for idx, chk in enumerate(r.get("checked_by", []), start=1):
            chk_agent = _ensure_agent(chk["by"])
            chk_act_id = f"pc:activity/check-{rid.lower()}-{idx:02d}"
            used_refs = [f"pc:result/{rid}"]
            ev_path = chk.get("evidence")
            if ev_path and (root / ev_path).is_file():
                used_refs.append(_ensure_file_entity(ev_path, "verification-evidence"))
            activities[chk_act_id] = {
                "@id": chk_act_id,
                "@type": "prov:Activity",
                "rdfs:label": f"Verification #{idx} of {rid}",
                "prov:wasAssociatedWith": [chk_agent],
                "prov:used": used_refs,
                "pc:method": chk["method"],
                "pc:outcome": chk["outcome"],
            }

    # Normalize empty lists out of activities for compact PROV-JSONLD
    graph_nodes: list[dict] = []
    for bucket in (agents, entities, activities):
        for key in sorted(bucket):
            node = dict(bucket[key])
            for list_field in ("prov:used", "prov:wasAssociatedWith"):
                if list_field in node and not node[list_field]:
                    del node[list_field]
            graph_nodes.append(node)

    prov_doc = {
        "@context": {
            "prov": PROV_NS,
            "pc": f"{SITE_URL}ns#",
            "schema": "https://schema.org/",
            "dct": "http://purl.org/dc/terms/",
            "rdfs": "http://www.w3.org/2000/01/rdf-schema#",
            "prov:wasGeneratedBy": {"@type": "@id"},
            "prov:wasAttributedTo": {"@type": "@id"},
            "prov:wasDerivedFrom": {"@type": "@id"},
            "prov:wasAssociatedWith": {"@type": "@id"},
            "prov:used": {"@type": "@id"},
            "pc:noveltyReview": {"@type": "@id"},
        },
        "@graph": graph_nodes,
    }
    return _dump_json(prov_doc)


def _build_okf_bundle(
    root: Path,
    ledger: dict,
    datapackage: dict,
    ledger_sha: str,
    dp_sha: str,
    prov_sha: str,
    codemeta_sha: str,
    sbom_sha: str,
    schema_records: list[dict],
) -> dict[str, bytes]:
    """Generate the complete OKF v0.3 bundle under site/okf/ as {rel_path: bytes}."""
    updated = str(ledger["updated"])
    results = ledger["results"]
    by_status = dict(sorted(Counter(r["status"] for r in results).items()))
    by_novelty = dict(sorted(Counter(r.get("novelty", "unspecified") for r in results).items()))
    latest = results[-1]

    def _source_entry(sid: str, rel_path: str, title: str, sha_override: str | None = None) -> dict:
        return {
            "id": sid,
            "title": title,
            "resource": f"{REPO_RAW}{rel_path}",
            "x-pc-path": rel_path,
            "x-pc-sha256": sha_override or _sha256_file(root / rel_path),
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
            "See also [Data Package](data-package.md), [Provenance and RO-Crate](provenance-and-rocrate.md), "
            "and [Bundle Index](../index.md)."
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
            f"(SHA-256 `{dp_sha[:16]}...`; data license `CC0-1.0`, except the LMFDB-derived tables "
            "(`CC-BY-SA-4.0`) and the raw Magma replies (`CC-BY-4.0`), as `REUSE.toml` states).\n\n"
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
                "novelty gate, generated pages/discovery/PROV/RO-Crate surfaces, Frictionless data package, lint, commits, pytest, and Lean 4 proofs."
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

    # 8. W3C PROV, RO-Crate, CodeMeta, SBOM, REUSE, and FAIR scholarly packaging
    _add_concept(
        "provenance-and-rocrate",
        {
            "type": "ScholarlyMetadata",
            "title": "W3C PROV, RO-Crate 1.1, CodeMeta 2.0, SBOM, REUSE 3.3, and FAIR Profile",
            "description": (
                "Linked-data provenance graph (W3C PROV-JSONLD + SHACL), RO-Crate 1.1 descriptor, "
                "CodeMeta 2.0 crosswalk, CycloneDX 1.5 SBOM, and REUSE 3.3 SPDX licensing for FAIR reuse."
            ),
            "resource": f"{SITE_URL}ro-crate-metadata.json",
            "status": "stable",
            "tags": ["w3c-prov", "shacl", "ro-crate", "codemeta", "sbom", "reuse", "fair", "linked-data"],
            "generated": {"by": GENERATOR_ACTOR, "at": updated},
            "verified": [
                {
                    "by": "process:tools/check_semantics.py",
                    "at": updated,
                    "x-pc-outcome": "validated RO-Crate 1.1 (rocrate-validator), W3C PROV-O SHACL (pyshacl), CodeMeta 2.0, and CycloneDX 1.5 SBOM",
                }
            ],
            "sources": [
                _source_entry("prov-jsonld", "site/provenance/prov.jsonld", "W3C PROV-JSONLD provenance graph", sha_override=prov_sha),
                _source_entry("prov-shapes", "schemas/prov-shapes.ttl", "W3C PROV-O SHACL validation shapes"),
                _source_entry("codemeta-json", "codemeta.json", "CodeMeta 2.0 software metadata crosswalk", sha_override=codemeta_sha),
                _source_entry("sbom-cdx", "site/sbom.cdx.json", "CycloneDX 1.5 software bill of materials", sha_override=sbom_sha),
                _source_entry("reuse-toml", "REUSE.toml", "REUSE 3.3 SPDX license and copyright mapping"),
                _source_entry("citation-cff", "CITATION.cff", "Citation File Format 1.2 descriptor"),
                _source_entry("zenodo-json", ".zenodo.json", "Zenodo archival metadata"),
            ],
            "x-pc-scientific-status": "GOVERNANCE",
            "x-pc-msc2020": [code for code, _ in MSC2020_TERMS],
        },
        (
            "# W3C PROV, RO-Crate 1.1, CodeMeta 2.0, SBOM, and FAIR Alignment\n\n"
            f"- **W3C PROV-JSONLD graph:** [`site/provenance/prov.jsonld`](../../provenance/prov.jsonld) "
            f"(SHA-256 `{prov_sha[:16]}...`, validated by [`schemas/prov-shapes.ttl`]({REPO_BLOB}schemas/prov-shapes.ttl))\n"
            f"- **RO-Crate 1.1 descriptor:** [`site/ro-crate-metadata.json`](../../ro-crate-metadata.json)\n"
            f"- **CodeMeta 2.0 crosswalk:** [`codemeta.json`]({REPO_BLOB}codemeta.json) (SHA-256 `{codemeta_sha[:16]}...`)\n"
            f"- **CycloneDX 1.5 SBOM:** [`site/sbom.cdx.json`](../../sbom.cdx.json) (SHA-256 `{sbom_sha[:16]}...`)\n"
            f"- **REUSE 3.3 licensing:** [`REUSE.toml`]({REPO_BLOB}REUSE.toml)\n"
            f"- **MSC 2020 codes:** {', '.join(f'`{c}` ({desc})' for c, desc in MSC2020_TERMS)}\n\n"
            "See also [Results Ledger](results-ledger.md), [Agent Citizenship](agent-citizenship.md), "
            "and [Bundle Index](../index.md)."
        ),
    )

    # 9. Agent Citizenship & Governance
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
            "results ledger, Frictionless datasets, attested mathematical computations, W3C PROV / RO-Crate "
            "scholarly metadata, CodeMeta, CycloneDX SBOM, review contracts, and multi-agent stewardship rules."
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
        "Machine-readable JSON index: [`bundle.json`](bundle.json). "
        "Integration Surface Registry: [`integration-surface.json`](../integration-surface.json). "
        "W3C PROV graph: [`prov.jsonld`](../provenance/prov.jsonld). "
        "RO-Crate 1.1: [`ro-crate-metadata.json`](../ro-crate-metadata.json). "
        "CycloneDX 1.5 SBOM: [`sbom.cdx.json`](../sbom.cdx.json)."
    )
    index_bytes = _dump_md_frontmatter(index_fm, index_body)
    files["site/okf/index.md"] = index_bytes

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
        "prov_graph": {
            "path": "site/provenance/prov.jsonld",
            "sha256": prov_sha,
        },
        "codemeta": {
            "path": "codemeta.json",
            "sha256": codemeta_sha,
        },
        "sbom": {
            "path": "site/sbom.cdx.json",
            "sha256": sbom_sha,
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


def _read_requirements(root: Path) -> dict[str, str]:
    """Pinned Python packages from tools/requirements.txt, by lowercase name."""
    pins = {}
    for line in (root / "tools/requirements.txt").read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            name, ver = line.split("==")
            pins[name.strip().lower()] = ver.strip()
    return pins


def _read_lean_metadata(root: Path) -> tuple[str, str]:
    """Read Lean toolchain version and Mathlib commit rev from lean/ configuration files."""
    tc_path = root / "lean/lean-toolchain"
    lean_ver = tc_path.read_text(encoding="utf-8").strip().split(":")[-1].lstrip("v") if tc_path.is_file() else "4.37.0"
    mathlib_rev = ""
    lake_path = root / "lean/lakefile.toml"
    if lake_path.is_file():
        lake = tomllib.loads(lake_path.read_text(encoding="utf-8"))
        for req in lake.get("require", []):
            if req.get("name") == "mathlib":
                mathlib_rev = str(req.get("rev", ""))
    return lean_ver, mathlib_rev


def _build_codemeta(root: Path, citation: dict, ledger: dict) -> bytes:
    """Build CodeMeta 2.0 JSON-LD software metadata crosswalk derived from CITATION.cff."""
    updated = str(ledger["updated"])
    lean_ver, mathlib_rev = _read_lean_metadata(root)
    keywords = list(citation.get("keywords", []))
    for code, _ in MSC2020_TERMS:
        tag = f"MSC:{code}"
        if tag not in keywords:
            keywords.append(tag)

    sw_reqs: list[dict] = [
        {
            "@type": "SoftwareApplication",
            "name": sw_name,
            "softwareVersion": lean_ver if sw_slug == "lean4" else sw_ver,
            "url": sw_url,
        }
        for sw_slug, sw_name, sw_ver, sw_url in SOFTWARE_STACK
    ]
    if mathlib_rev:
        sw_reqs.append(
            {
                "@type": "SoftwareApplication",
                "name": "Mathlib4",
                "softwareVersion": mathlib_rev[:12],
                "url": "https://github.com/leanprover-community/mathlib4",
            }
        )

    authors = []
    for a in citation.get("authors", []):
        if isinstance(a, dict) and a.get("name"):
            authors.append({"@type": "Organization", "name": str(a["name"]), "url": REPO_URL})

    codemeta = {
        "@context": CODEMETA_CONTEXT,
        "@type": "SoftwareSourceCode",
        "name": citation.get("title", "Does a Perfect Cuboid Exist?"),
        "description": str(citation.get("abstract", "")).strip(),
        "author": authors or [{"@type": "Organization", "name": "AtmanInfinity", "url": REPO_URL}],
        "license": f"https://spdx.org/licenses/{citation.get('license', 'Apache-2.0')}",
        "isAccessibleForFree": True,
        "codeRepository": citation.get("repository-code", REPO_URL),
        "url": citation.get("url", SITE_URL),
        "issueTracker": f"{REPO_URL}/issues",
        "contIntegration": f"{REPO_URL}/actions/workflows/checks.yml",
        "readme": f"{REPO_BLOB}README.md",
        "buildInstructions": f"{REPO_BLOB}docs/reproduce.md",
        "releaseNotes": f"{REPO_BLOB}CHANGELOG.md",
        "developmentStatus": "active",
        "dateModified": updated,
        "programmingLanguage": ["Python", "Lean 4", "C", "PARI/GP"],
        "runtimePlatform": ["Python 3.13", "PARI/GP 2.19.1", f"Lean {lean_ver}"],
        "keywords": keywords,
        "softwareRequirements": sw_reqs,
    }
    # CFF -> CodeMeta crosswalk for the archived release, when CITATION.cff records one.
    if citation.get("version"):
        codemeta["version"] = str(citation["version"])
    if citation.get("date-released"):
        codemeta["datePublished"] = str(citation["date-released"])
    if citation.get("doi"):
        codemeta["identifier"] = f"https://doi.org/{citation['doi']}"
    return _dump_json(codemeta)


def _build_sbom(root: Path, citation: dict, ledger: dict) -> bytes:
    """Build deterministic CycloneDX 1.5 JSON SBOM covering runtime stack, Lean/Mathlib, vendored code, and CI tools."""
    updated = str(ledger["updated"])
    lean_ver, mathlib_rev = _read_lean_metadata(root)
    serial = f"urn:uuid:{uuid.uuid5(uuid.NAMESPACE_URL, f'{SITE_URL}sbom.cdx.json/{updated}')}"
    root_ref = "pkg:github/AtmanInfinity/PerfectCuboid"

    components: list[dict] = []

    # Core research runtime & theorem-proving stack (versions declared in docs/reproduce.md and lean/)
    runtime_defs = [
        ("pari-gp", "PARI/GP", "2.19.1", "GPL-2.0-or-later", "library", "pkg:generic/pari-gp@2.19.1", "https://pari.math.u-bordeaux.fr/"),
        ("cypari2", "cypari2", "2.2.9", "GPL-2.0-or-later", "library", "pkg:pypi/cypari2@2.2.9", "https://github.com/sagemath/cypari2"),
        ("python", "Python", "3.13", "PSF-2.0", "application", "pkg:generic/python@3.13", "https://www.python.org/"),
        ("gcc", "GCC", "13.3.0", "GPL-3.0-or-later", "application", "pkg:generic/gcc@13.3.0", "https://gcc.gnu.org/"),
        ("lean4", "Lean 4", lean_ver, "Apache-2.0", "application", f"pkg:github/leanprover/lean4@v{lean_ver}", "https://lean-lang.org/"),
    ]
    for slug, name, ver, lic, ctype, purl, url in runtime_defs:
        components.append(
            {
                "bom-ref": f"runtime:{slug}",
                "type": ctype,
                "name": name,
                "version": ver,
                "purl": purl,
                "licenses": [{"license": {"id": lic}}],
                "externalReferences": [{"type": "website", "url": url}],
            }
        )

    if mathlib_rev:
        components.append(
            {
                "bom-ref": "lean:mathlib4",
                "type": "library",
                "name": "mathlib4",
                "version": mathlib_rev,
                "purl": f"pkg:github/leanprover-community/mathlib4@{mathlib_rev}",
                "licenses": [{"license": {"id": "Apache-2.0"}}],
                "externalReferences": [
                    {"type": "vcs", "url": "https://github.com/leanprover-community/mathlib4"}
                ],
                "properties": [{"name": "pc:repositoryPath", "value": "lean/lakefile.toml"}],
                "hashes": [{"alg": "SHA-256", "content": _sha256_file(root / "lean/lakefile.toml")}],
            }
        )

    # Vendored third-party scripts (Denis Simon GP scripts, unmodified GPL-2.0-or-later)
    simon_dir = root / "src/vendor/simon"
    if simon_dir.is_dir():
        for gp in sorted(simon_dir.glob("*.gp")):
            rel = gp.relative_to(root).as_posix()
            components.append(
                {
                    "bom-ref": f"vendor:simon/{gp.name}",
                    "type": "file",
                    "name": f"simon-{gp.name}",
                    "version": "passagemath-pari-10.8.17",
                    "author": "Denis Simon",
                    "description": f"Vendored unmodified PARI/GP script ({rel}) from Denis Simon.",
                    "licenses": [{"license": {"id": "GPL-2.0-or-later"}}],
                    "hashes": [{"alg": "SHA-256", "content": _sha256_file(gp)}],
                    "properties": [{"name": "pc:repositoryPath", "value": rel}],
                }
            )

    # Verification and CI Python packages, at the versions pinned in tools/requirements.txt
    pins = _read_requirements(root)
    for pkg, desc in CI_PYTHON_PACKAGES:
        components.append(
            {
                "bom-ref": f"ci:pypi/{pkg}",
                "type": "library",
                "name": pkg,
                "version": pins[pkg],
                "purl": f"pkg:pypi/{pkg}@{pins[pkg]}",
                "scope": "optional",
                "description": desc,
            }
        )

    sbom = {
        "bomFormat": "CycloneDX",
        "specVersion": CYCLONEDX_SPEC,
        "serialNumber": serial,
        "version": 1,
        "metadata": {
            "tools": {
                "components": [
                    {
                        "type": "application",
                        "group": "AtmanInfinity",
                        "name": "build_discovery.py",
                    }
                ]
            },
            "component": {
                "bom-ref": root_ref,
                "type": "application",
                "name": "PerfectCuboid",
                "description": str(citation.get("abstract", "")).strip(),
                "licenses": [
                    {"license": {"id": "Apache-2.0"}},
                    {"license": {"id": "CC-BY-4.0"}},
                    {"license": {"id": "CC0-1.0"}},
                    {"license": {"id": "CC-BY-SA-4.0"}},
                ],
                "externalReferences": [
                    {"type": "vcs", "url": REPO_URL},
                    {"type": "website", "url": SITE_URL},
                    {"type": "documentation", "url": f"{REPO_BLOB}docs/reproduce.md"},
                ],
            },
            "properties": [
                {"name": "pc:ledgerUpdated", "value": updated},
            ],
        },
        "components": components,
        "dependencies": [
            {
                "ref": root_ref,
                "dependsOn": [c["bom-ref"] for c in components],
            }
        ],
    }
    return _dump_json(sbom)


def _build_ro_crate(
    root: Path,
    ledger: dict,
    datapackage: dict,
    citation: dict,
    ledger_sha: str,
    dp_sha: str,
    prov_sha: str,
    okf_bundle_sha: str,
    codemeta_sha: str,
    sbom_sha: str,
) -> bytes:
    """Build RO-Crate 1.1 JSON-LD descriptor with Schema.org, MSC 2020 terms, and Provenance Run CreateActions."""
    updated = str(ledger["updated"])
    results = ledger["results"]
    apache_id = "https://spdx.org/licenses/Apache-2.0"
    ccby_id = "https://creativecommons.org/licenses/by/4.0/"
    cc0_id = "https://creativecommons.org/publicdomain/zero/1.0/"
    ccbysa_id = "https://creativecommons.org/licenses/by-sa/4.0/"
    license_urls = {"CC-BY-4.0": ccby_id, "CC0-1.0": cc0_id, "CC-BY-SA-4.0": ccbysa_id}

    def _data_license(res):
        """A resource's license URL: its own `licenses` entry, else the data package's."""
        lic = (res.get("licenses") or datapackage.get("licenses") or [{"name": "CC0-1.0"}])[0]["name"]
        return license_urls[lic]
    org_id = "#org-atmaninfinity"

    has_parts: list[dict[str, str]] = []
    graph: list[dict] = []

    def _add_part(node: dict) -> None:
        has_parts.append({"@id": node["@id"]})
        graph.append(node)

    # Core ledger, datapackage, provenance, OKF bundle, CodeMeta, SBOM, and REUSE manifest
    _add_part(
        {
            "@id": "results/ledger.json",
            "@type": "File",
            "name": "PerfectCuboid Results Ledger",
            "description": f"Authoritative ledger of {len(results)} verified results ({results[0]['id']}–{results[-1]['id']}).",
            "encodingFormat": "application/json",
            "url": f"{REPO_RAW}results/ledger.json",
            "license": {"@id": ccby_id},
            "sha256": ledger_sha,
        }
    )
    _add_part(
        {
            "@id": "data/datapackage.json",
            "@type": "File",
            "name": "Frictionless Data Package Descriptor",
            "description": f"Column schemas, keys, and constraints for {len(datapackage['resources'])} tabular datasets.",
            "encodingFormat": "application/json",
            "conformsTo": {"@id": "https://datapackage.org/"},
            "url": f"{REPO_RAW}data/datapackage.json",
            "license": {"@id": cc0_id},
            "sha256": dp_sha,
        }
    )
    _add_part(
        {
            "@id": "site/provenance/prov.jsonld",
            "@type": "File",
            "name": "W3C PROV-JSONLD Provenance Graph",
            "description": "Linked-data provenance graph linking ledger results, cycles, AI agents, evidence digests, and verification events.",
            "encodingFormat": "application/ld+json",
            "conformsTo": {"@id": "https://www.w3.org/TR/prov-dm/"},
            "url": f"{SITE_URL}provenance/prov.jsonld",
            "license": {"@id": ccby_id},
            "sha256": prov_sha,
        }
    )
    _add_part(
        {
            "@id": "site/okf/bundle.json",
            "@type": "File",
            "name": "OKF v0.3 Knowledge Bundle Index",
            "description": "Open Knowledge Format v0.3 bundle index for agent-consumable knowledge interoperability.",
            "encodingFormat": "application/json",
            "url": f"{SITE_URL}okf/bundle.json",
            "license": {"@id": ccby_id},
            "sha256": okf_bundle_sha,
        }
    )
    _add_part(
        {
            "@id": "codemeta.json",
            "@type": "File",
            "name": "CodeMeta 2.0 Software Metadata Crosswalk",
            "description": "CodeMeta 2.0 JSON-LD software metadata crosswalk generated from CITATION.cff.",
            "encodingFormat": "application/ld+json",
            "conformsTo": {"@id": CODEMETA_CONTEXT},
            "url": f"{REPO_RAW}codemeta.json",
            "license": {"@id": apache_id},
            "sha256": codemeta_sha,
        }
    )
    _add_part(
        {
            "@id": "site/sbom.cdx.json",
            "@type": "File",
            "name": "CycloneDX 1.5 Software Bill of Materials",
            "description": "CycloneDX 1.5 SBOM covering runtime toolchain, Lean/Mathlib, vendored GP scripts, and verification packages.",
            "encodingFormat": "application/vnd.cyclonedx+json",
            "url": f"{SITE_URL}sbom.cdx.json",
            "license": {"@id": ccby_id},
            "sha256": sbom_sha,
        }
    )
    if (root / "REUSE.toml").is_file():
        _add_part(
            {
                "@id": "REUSE.toml",
                "@type": "File",
                "name": "REUSE 3.3 SPDX License Mapping",
                "description": "Machine-readable SPDX copyright and dual-license declaration for all repository files.",
                "encodingFormat": "application/toml",
                "url": f"{REPO_RAW}REUSE.toml",
                "license": {"@id": apache_id},
                "sha256": _sha256_file(root / "REUSE.toml"),
            }
        )

    # All Frictionless tabular datasets
    for res in datapackage["resources"]:
        rel = f"data/{res['path']}"
        _add_part(
            {
                "@id": rel,
                "@type": "File",
                "name": res["name"],
                "description": res.get("description", res["name"]),
                "encodingFormat": res.get("mediatype", "text/csv"),
                "url": f"{REPO_RAW}{rel}",
                "license": {"@id": _data_license(res)},
                "sha256": _sha256_file(root / rel),
            }
        )

    # Core research & verification software source files
    for cid, cpath, cat, inv, purpose in CLI_TOOLS:
        _add_part(
            {
                "@id": cpath,
                "@type": ["File", "SoftwareSourceCode"],
                "name": cid,
                "description": purpose,
                "programmingLanguage": "Python",
                "encodingFormat": "text/x-python",
                "url": f"{REPO_RAW}{cpath}",
                "license": {"@id": apache_id},
                "sha256": _sha256_file(root / cpath),
            }
        )

    # Lean project manifest and toolchain
    for lean_file, lname, ldesc, lfmt in (
        (
            "lean/lakefile.toml",
            "Lean 4 proof library build file",
            "Lake build specification and Mathlib revision for all Lean 4 machine-checked proofs in lean/.",
            "application/toml",
        ),
        (
            "lean/lean-toolchain",
            "Lean 4 toolchain specification",
            "Lean 4 compiler version used to verify all proofs in lean/.",
            "text/plain",
        ),
    ):
        if (root / lean_file).is_file():
            _add_part(
                {
                    "@id": lean_file,
                    "@type": ["File", "SoftwareSourceCode"],
                    "name": lname,
                    "description": ldesc,
                    "programmingLanguage": "Lean 4",
                    "encodingFormat": lfmt,
                    "url": f"{REPO_RAW}{lean_file}",
                    "license": {"@id": apache_id},
                    "sha256": _sha256_file(root / lean_file),
                }
            )

    # Contextual entities: Organization, Licenses, MSC 2020 DefinedTerms, SoftwareApplication stack
    msc_refs = [{"@id": f"https://zbmath.org/classification/?q=cc:{code}"} for code, _ in MSC2020_TERMS]
    contextual: list[dict] = [
        {
            "@id": org_id,
            "@type": "Organization",
            "name": "AtmanInfinity",
            "url": REPO_URL,
        },
        {
            "@id": apache_id,
            "@type": "CreativeWork",
            "name": "Apache License 2.0",
            "url": "https://www.apache.org/licenses/LICENSE-2.0",
        },
        {
            "@id": ccby_id,
            "@type": "CreativeWork",
            "name": "Creative Commons Attribution 4.0 International",
            "url": ccby_id,
        },
        {
            "@id": cc0_id,
            "@type": "CreativeWork",
            "name": "CC0 1.0 Universal Public Domain Dedication",
            "url": cc0_id,
        },
        {
            "@id": ccbysa_id,
            "@type": "CreativeWork",
            "name": "Creative Commons Attribution-ShareAlike 4.0 International",
            "url": ccbysa_id,
        },
    ]
    for code, label in MSC2020_TERMS:
        contextual.append(
            {
                "@id": f"https://zbmath.org/classification/?q=cc:{code}",
                "@type": "DefinedTerm",
                "termCode": code,
                "name": label,
                "inDefinedTermSet": "MSC2020",
            }
        )
    for sw_slug, sw_name, sw_ver, sw_url in SOFTWARE_STACK:
        contextual.append(
            {
                "@id": f"#software-{sw_slug}",
                "@type": "SoftwareApplication",
                "name": sw_name,
                "softwareVersion": sw_ver,
                "url": sw_url,
            }
        )

    # Provenance Run Crate CreateActions binding software versions to data/verification outputs
    actions: list[dict] = [
        {
            "@id": "#action-covering-census",
            "@type": "CreateAction",
            "name": "Covering-class 5-curve 2-Selmer and rank-0 census (R-017)",
            "instrument": [
                {"@id": "src/covering_census.py"},
                {"@id": "#software-python"},
                {"@id": "#software-pari-gp"},
                {"@id": "#software-cypari2"},
            ],
            "result": {"@id": "data/census/covering_m101_150.csv"},
            "actionStatus": "http://schema.org/CompletedActionStatus",
        },
        {
            "@id": "#action-covering-lcert",
            "@type": "CreateAction",
            "name": "Certified central L-value exclusions on covering curves (R-018)",
            "instrument": [
                {"@id": "src/lcert_census.py"},
                {"@id": "#software-python"},
                {"@id": "#software-pari-gp"},
                {"@id": "#software-gcc"},
            ],
            "object": {"@id": "data/lvalues/jobs/covering_lcert_m101_150_jobs.csv"},
            "result": {"@id": "data/lvalues/covering_lcert_m101_150.csv"},
            "actionStatus": "http://schema.org/CompletedActionStatus",
        },
        {
            "@id": "#action-repository-verification",
            "@type": "CreateAction",
            "name": "Full repository CI verification suite",
            "instrument": [
                {"@id": "tools/check_all.py"},
                {"@id": "tools/check_semantics.py"},
                {"@id": "#software-python"},
                {"@id": "#software-pari-gp"},
                {"@id": "#software-lean4"},
            ],
            "object": [
                {"@id": "results/ledger.json"},
                {"@id": "data/datapackage.json"},
            ],
            "result": [
                {"@id": "site/provenance/prov.jsonld"},
                {"@id": "site/okf/bundle.json"},
                {"@id": "codemeta.json"},
                {"@id": "site/sbom.cdx.json"},
            ],
            "actionStatus": "http://schema.org/CompletedActionStatus",
        },
    ]

    root_dataset: dict = {
        "@id": "./",
        "@type": "Dataset",
        "name": citation.get("title", "Does a Perfect Cuboid Exist?"),
        "description": str(citation.get("abstract", "")).strip(),
        "url": SITE_URL,
        "codeRepository": REPO_URL,
        "datePublished": updated,
        "author": {"@id": org_id},
        "creator": {"@id": org_id},
        "publisher": {"@id": org_id},
        "license": [{"@id": apache_id}, {"@id": ccby_id}, {"@id": cc0_id}, {"@id": ccbysa_id}],
        "keywords": citation.get("keywords", []),
        "about": msc_refs,
        "hasPart": has_parts,
        "mentions": [{"@id": a["@id"]} for a in actions],
    }
    if citation.get("doi"):
        root_dataset["identifier"] = f"https://doi.org/{citation['doi']}"
    if citation.get("version"):
        root_dataset["version"] = str(citation["version"])

    descriptor = {
        "@id": "ro-crate-metadata.json",
        "@type": "CreativeWork",
        "conformsTo": {"@id": RO_CRATE_SPEC},
        "about": {"@id": "./"},
    }

    crate = {
        "@context": RO_CRATE_CONTEXT,
        "@graph": [descriptor, root_dataset, *graph, *contextual, *actions],
    }
    return _dump_json(crate)


def _build_all(root: Path) -> dict[str, bytes]:
    ledger_path = root / "results/ledger.json"
    dp_path = root / "data/datapackage.json"
    cff_path = root / "CITATION.cff"
    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    datapackage = json.loads(dp_path.read_text(encoding="utf-8"))
    citation = yaml.safe_load(cff_path.read_text(encoding="utf-8"))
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

    # Step 1: Build CodeMeta 2.0 crosswalk and CycloneDX 1.5 SBOM
    codemeta_bytes = _build_codemeta(root, citation, ledger)
    codemeta_sha = _sha256_bytes(codemeta_bytes)
    sbom_bytes = _build_sbom(root, citation, ledger)
    sbom_sha = _sha256_bytes(sbom_bytes)
    generated: dict[str, bytes] = {
        "codemeta.json": codemeta_bytes,
        "site/sbom.cdx.json": sbom_bytes,
    }

    # Step 2: Build W3C PROV-JSONLD provenance graph
    prov_bytes = _build_prov_graph(root, ledger)
    prov_sha = _sha256_bytes(prov_bytes)
    generated["site/provenance/prov.jsonld"] = prov_bytes

    # Step 3: Build OKF v0.3 bundle
    okf_files = _build_okf_bundle(
        root, ledger, datapackage, ledger_sha, dp_sha, prov_sha, codemeta_sha, sbom_sha, schema_records
    )
    generated.update(okf_files)
    okf_bundle_sha = _sha256_bytes(generated["site/okf/bundle.json"])

    # Step 4: Build RO-Crate 1.1 JSON-LD descriptor
    ro_crate_bytes = _build_ro_crate(
        root,
        ledger,
        datapackage,
        citation,
        ledger_sha,
        dp_sha,
        prov_sha,
        okf_bundle_sha,
        codemeta_sha,
        sbom_sha,
    )
    ro_crate_sha = _sha256_bytes(ro_crate_bytes)
    generated["site/ro-crate-metadata.json"] = ro_crate_bytes

    # Step 5: Build Integration Surface Registry (site/integration-surface.json)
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
            "text_and_data": "CC-BY-4.0 (text, results ledger); CC0-1.0 (data tables; LMFDB-derived tables "
            "CC-BY-SA-4.0, raw Magma replies CC-BY-4.0; see REUSE.toml)",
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
                "sha256": okf_bundle_sha,
            },
            "prov_graph": {
                "path": "site/provenance/prov.jsonld",
                "url": f"{SITE_URL}provenance/prov.jsonld",
                "sha256": prov_sha,
            },
            "ro_crate": {
                "path": "site/ro-crate-metadata.json",
                "url": f"{SITE_URL}ro-crate-metadata.json",
                "sha256": ro_crate_sha,
            },
            "codemeta": {
                "path": "codemeta.json",
                "url": f"{REPO_RAW}codemeta.json",
                "sha256": codemeta_sha,
            },
            "sbom": {
                "path": "site/sbom.cdx.json",
                "url": f"{SITE_URL}sbom.cdx.json",
                "sha256": sbom_sha,
            },
            "transport_note": (
                "Static GitHub Pages serves .well-known/ard.json as application/json; "
                "IETF draft-bu-dawn-ard-discovery-00 proposes application/ard+json."
            ),
        },
        "fair_profile": {
            "doi_status": "pending-first-zenodo-release",
            "msc2020_codes": [code for code, _ in MSC2020_TERMS],
            "standards": [
                "JSON Schema 2020-12",
                "Frictionless Data Package",
                "CFF 1.2",
                "CodeMeta 2.0",
                "REUSE 3.3",
                "CycloneDX 1.5",
                "OKF v0.3",
                "ARD v0.91/v1.0",
                "W3C PROV-JSONLD",
                "W3C SHACL",
                "RO-Crate 1.1",
            ],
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

    # Step 5: Build ARD Static Discovery Manifest (site/.well-known/ard.json)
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
                "Machine-readable inventory of PerfectCuboid CLI tools, verification pipeline, JSON schemas, Frictionless datasets, OKF bundle, W3C PROV, RO-Crate, FAIR profile, and review contracts.",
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
                "JSON index of the Open Knowledge Format (OKF v0.3) knowledge bundle covering the results ledger, Frictionless datasets, attested computations, W3C PROV, RO-Crate, and governance.",
                [
                    "load PerfectCuboid Open Knowledge Format bundle metadata and concept digests",
                    "find attested computation contracts for PerfectCuboid fiber exclusions",
                ],
                okf_bundle_sha,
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
                "w3c-prov",
                "provenance",
                "PerfectCuboid W3C PROV-JSONLD Provenance Graph",
                "application/ld+json",
                f"{SITE_URL}provenance/prov.jsonld",
                "W3C PROV-JSONLD provenance graph mapping every PerfectCuboid ledger claim, research cycle, AI agent, software runtime, dependency, SHA-256 evidence file, and independent verification.",
                [
                    "inspect W3C PROV provenance graph of PerfectCuboid results and verifications",
                    "trace which AI agents and scripts generated or checked each PerfectCuboid claim",
                ],
                prov_sha,
                "site/provenance/prov.jsonld",
                "CC-BY-4.0",
                "W3C-PROV-DM",
            ),
            _ard_entry(
                "ro-crate",
                "crate",
                "PerfectCuboid RO-Crate 1.1 Research Object Descriptor",
                "application/ld+json",
                f"{SITE_URL}ro-crate-metadata.json",
                "RO-Crate 1.1 JSON-LD scholarly research object packaging datasets, Lean 4 proofs, scripts, dual licenses, MSC 2020 codes, and Provenance Run CreateActions for FAIR reuse.",
                [
                    "load RO-Crate metadata for PerfectCuboid datasets and software versions",
                    "retrieve Schema.org and MSC 2020 scholarly metadata for PerfectCuboid",
                ],
                ro_crate_sha,
                "site/ro-crate-metadata.json",
                "CC-BY-4.0",
                "RO-Crate-1.1",
            ),
            _ard_entry(
                "codemeta",
                "metadata",
                "PerfectCuboid CodeMeta 2.0 Software Metadata Crosswalk",
                "application/ld+json",
                f"{REPO_RAW}codemeta.json",
                "CodeMeta 2.0 JSON-LD software metadata crosswalk derived from CITATION.cff, Lean toolchain, and MSC 2020 tags.",
                [
                    "load CodeMeta software metadata and requirements for PerfectCuboid",
                    "check programming languages and software license of PerfectCuboid",
                ],
                codemeta_sha,
                "codemeta.json",
                "Apache-2.0",
                "CodeMeta-2.0",
            ),
            _ard_entry(
                "sbom",
                "sbom",
                "PerfectCuboid CycloneDX 1.5 Software Bill of Materials",
                "application/vnd.cyclonedx+json",
                f"{SITE_URL}sbom.cdx.json",
                "CycloneDX 1.5 JSON SBOM cataloging runtime stack (Python, PARI/GP, cypari2, GCC, Lean 4, Mathlib4), vendored Denis Simon GP scripts with SHA-256 digests, and CI verification packages.",
                [
                    "inspect PerfectCuboid software dependencies and third-party licenses",
                    "verify CycloneDX SBOM hashes for vendored Denis Simon scripts",
                ],
                sbom_sha,
                "site/sbom.cdx.json",
                "CC-BY-4.0",
                "CycloneDX-1.5",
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
                "Multi-agent stewardship rules covering baseline pinning, author/verifier separation, third-party licensing, untrusted input hygiene, OKF/PROV/RO-Crate/FAIR mapping, and A2A deferral.",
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


def _validate_prov(root: Path, prov_bytes: bytes, problems: list[str]) -> None:
    prov = json.loads(prov_bytes.decode("utf-8"))
    if prov.get("@context", {}).get("prov") != PROV_NS:
        problems.append("site/provenance/prov.jsonld: missing W3C PROV namespace in @context")
    graph = prov.get("@graph", [])
    by_id = {n["@id"]: n for n in graph if isinstance(n, dict) and "@id" in n}
    ledger = json.loads((root / "results/ledger.json").read_text(encoding="utf-8"))
    for r in ledger["results"]:
        rid = f"pc:result/{r['id']}"
        if rid not in by_id:
            problems.append(f"site/provenance/prov.jsonld: missing prov:Entity for {r['id']}")
    for node in graph:
        for rel in ("prov:wasGeneratedBy", "prov:wasAttributedTo", "prov:wasDerivedFrom", "prov:wasAssociatedWith", "prov:used"):
            val = node.get(rel)
            if not val:
                continue
            refs = [val] if isinstance(val, str) else val
            for ref in refs:
                if ref not in by_id:
                    problems.append(f"site/provenance/prov.jsonld: dangling {rel} reference {ref}")


def _validate_ro_crate(crate_bytes: bytes, problems: list[str]) -> None:
    crate = json.loads(crate_bytes.decode("utf-8"))
    if crate.get("@context") != RO_CRATE_CONTEXT:
        problems.append("site/ro-crate-metadata.json: @context must be RO-Crate 1.1 context")
    graph = crate.get("@graph", [])
    by_id = {n["@id"]: n for n in graph if isinstance(n, dict) and "@id" in n}
    desc = by_id.get("ro-crate-metadata.json")
    if not desc or desc.get("about", {}).get("@id") != "./":
        problems.append("site/ro-crate-metadata.json: missing valid ro-crate-metadata.json descriptor node")
    elif desc.get("conformsTo", {}).get("@id") != RO_CRATE_SPEC:
        problems.append("site/ro-crate-metadata.json: descriptor conformsTo must reference RO-Crate 1.1")
    root_ds = by_id.get("./")
    if not root_ds or root_ds.get("@type") != "Dataset":
        problems.append("site/ro-crate-metadata.json: missing root './' Dataset entity")
    else:
        for req in ("name", "description", "datePublished", "license", "hasPart"):
            if not root_ds.get(req):
                problems.append(f"site/ro-crate-metadata.json: root Dataset missing '{req}'")
        for part in root_ds.get("hasPart", []):
            pid = part.get("@id")
            if pid not in by_id:
                problems.append(f"site/ro-crate-metadata.json: dangling hasPart reference {pid}")


def _validate_codemeta(cm_bytes: bytes, problems: list[str]) -> None:
    cm = json.loads(cm_bytes.decode("utf-8"))
    if cm.get("@context") != CODEMETA_CONTEXT:
        problems.append("codemeta.json: @context must be CodeMeta 2.0")
    if cm.get("@type") != "SoftwareSourceCode":
        problems.append("codemeta.json: @type must be SoftwareSourceCode")
    for req in ("name", "description", "author", "license", "codeRepository", "programmingLanguage"):
        if not cm.get(req):
            problems.append(f"codemeta.json: missing required field '{req}'")


def _validate_sbom(sbom_bytes: bytes, problems: list[str]) -> None:
    sbom = json.loads(sbom_bytes.decode("utf-8"))
    if sbom.get("bomFormat") != "CycloneDX" or sbom.get("specVersion") != CYCLONEDX_SPEC:
        problems.append("site/sbom.cdx.json: must declare CycloneDX 1.5")
    comps = sbom.get("components", [])
    comp_refs = {c.get("bom-ref") for c in comps if c.get("bom-ref")}
    if not comp_refs:
        problems.append("site/sbom.cdx.json: components list is empty")
    for dep in sbom.get("dependencies", []):
        for ref in dep.get("dependsOn", []):
            if ref not in comp_refs:
                problems.append(f"site/sbom.cdx.json: dangling dependency ref {ref}")


def validate_generated(root: Path, files: dict[str, bytes]) -> list[str]:
    """Validate generated CodeMeta, SBOM, W3C PROV, RO-Crate, ARD manifest, Integration Surface Registry, and OKF v0.3 bundle."""
    problems: list[str] = []

    _validate_codemeta(files["codemeta.json"], problems)
    _validate_sbom(files["site/sbom.cdx.json"], problems)
    _validate_prov(root, files["site/provenance/prov.jsonld"], problems)
    _validate_ro_crate(files["site/ro-crate-metadata.json"], problems)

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
        if not identity_url.startswith(f"https://{publisher}/"):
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
    for managed_dir in ("site/okf", "site/provenance"):
        mdir = root / managed_dir
        if mdir.exists():
            expected = {root / rel for rel in files if rel.startswith(f"{managed_dir}/")}
            for existing in list(mdir.rglob("*")):
                if existing.is_file() and existing not in expected:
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
    for managed_dir in ("site/okf", "site/provenance"):
        mdir = root / managed_dir
        if mdir.exists():
            expected = {root / rel for rel in files if rel.startswith(f"{managed_dir}/")}
            for existing in sorted(mdir.rglob("*")):
                if existing.is_file() and existing not in expected:
                    problems.append(f"unexpected file in {managed_dir}/: {existing.relative_to(root).as_posix()}")
    return problems


def main(argv: list[str]) -> int:
    if "--check" in argv:
        problems = check_all(ROOT)
        for p in problems:
            print("PROBLEM:", p)
        if problems:
            print(f"discovery surfaces check: {len(problems)} problem(s)")
            return 1
        print("discovery surfaces (ARD, registry, OKF v0.3, W3C PROV, RO-Crate, CodeMeta, SBOM): OK")
        return 0
    files = write_all(ROOT)
    print(f"wrote {len(files)} discovery/interoperability files")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
