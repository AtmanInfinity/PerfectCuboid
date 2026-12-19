#!/usr/bin/env python3
"""Verify commit, ledger schema, evidence file SHA-256 checksums, and dataset row counts."""
import csv
import hashlib
import json
import subprocess
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / "manifest-check.json"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    ledger_path = ROOT / "results/ledger.json"
    schema_path = ROOT / "schemas/result.schema.json"
    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    validator = jsonschema.Draft202012Validator(schema)

    schema_errors = []
    evidence_files = {}
    missing_files = []
    hash_mismatches = []
    result_ids = []

    for rec in ledger["results"]:
        rid = rec["id"]
        result_ids.append(rid)
        for err in validator.iter_errors(rec):
            schema_errors.append({"id": rid, "error": err.message})
        for ev in rec["evidence"]:
            rel = ev["path"]
            full = ROOT / rel
            if not full.exists():
                missing_files.append({"id": rid, "path": rel})
                continue
            digest = sha256_file(full)
            evidence_files[rel] = {
                "sha256": digest,
                "size_bytes": full.stat().st_size,
            }
            if "sha256" in ev and ev["sha256"] != digest:
                hash_mismatches.append({
                    "id": rid,
                    "path": rel,
                    "expected": ev["sha256"],
                    "actual": digest,
                })

    # Count rows in key data files
    row_counts = {}
    for rel in sorted(evidence_files):
        full = ROOT / rel
        if rel.endswith(".csv"):
            with full.open(newline="", encoding="utf-8") as f:
                row_counts[rel] = sum(1 for _ in csv.DictReader(f))
        elif rel.endswith(".json"):
            obj = json.loads(full.read_text(encoding="utf-8"))
            row_counts[rel] = len(obj)

    summary = {
        "commit": commit,
        "ledger_updated": ledger["updated"],
        "result_count": len(result_ids),
        "result_ids": result_ids,
        "unique_evidence_files": len(evidence_files),
        "schema_errors": schema_errors,
        "missing_files": missing_files,
        "hash_mismatches": hash_mismatches,
        "all_ok": not (schema_errors or missing_files or hash_mismatches),
        "row_counts": row_counts,
        "evidence_files": evidence_files,
    }
    OUT.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"commit={commit} results={len(result_ids)} unique_evidence={len(evidence_files)} all_ok={summary['all_ok']}")
    for k, v in row_counts.items():
        print(f"  {k}: {v}")
    assert summary["all_ok"], "Manifest check failed!"


if __name__ == "__main__":
    main()
