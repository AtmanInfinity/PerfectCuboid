# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Create and verify hash-pinned manifests for isolated Lean 4 export checks.

Implements the lightweight packaging pattern documented in lean/README.md
(adopted from Andrew V. Sutherland's isolated two-machine verification workflow,
sutherland2026gln; see reports/literature/2026-12-29-constantterm-gln-langlands.md).

Subcommands:
    manifest <dir> <files...>   Write <dir>/SHA256SUMS for the listed files.
    verify   <dir>              Verify every entry in <dir>/SHA256SUMS matches disk.
    audit    <challenge.lean>   Check a Challenge.lean file for permitted structure
                                (line count, sorry count, axiom declarations).
    audit --solution <file>     The same, and also fail on any sorry or admit.

The audit is a text scan, not a proof gate: a challenge file states its theorems with `sorry` on
purpose, so it can pass with sorries. A proof is accepted only when the solution module builds,
the comparator matches it to the challenge, and `#print axioms` on each named theorem shows only
propext, Classical.choice and Quot.sound (lean/README.md).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

PERMITTED_AXIOMS = ("propext", "Classical.choice", "Quot.sound")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_manifest(out_dir: Path, files: list[Path]) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    lines: list[str] = []
    for f in files:
        if not f.is_file():
            raise FileNotFoundError(f"missing file for manifest: {f}")
        rel = f.name if f.parent.resolve() == out_dir.resolve() else str(f)
        lines.append(f"{sha256_file(f)}  {rel}")
    manifest = out_dir / "SHA256SUMS"
    manifest.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return manifest


def verify_manifest(base_dir: Path) -> tuple[int, list[str]]:
    manifest = base_dir / "SHA256SUMS"
    if not manifest.is_file():
        return 0, [f"missing manifest: {manifest}"]
    checked = 0
    errors: list[str] = []
    for lineno, raw in enumerate(manifest.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(None, 1)
        if len(parts) != 2:
            errors.append(f"line {lineno}: malformed SHA256SUMS entry")
            continue
        expected, name = parts[0].lower(), parts[1].strip()
        target = Path(name) if Path(name).is_absolute() else base_dir / name
        if not target.is_file():
            errors.append(f"missing: {name}")
            continue
        actual = sha256_file(target)
        checked += 1
        if actual != expected:
            errors.append(f"mismatch: {name} (expected {expected[:12]}..., got {actual[:12]}...)")
    return checked, errors


def audit_challenge(path: Path, *, solution: bool = False) -> dict[str, object]:
    """Summarize size, sorry occurrences, and axiom declarations in a Lean file.

    With ``solution=True`` a sorry or admit also fails the audit. Either way this is a scan,
    not a proof check (see the module docstring)."""
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    sorry_count = len(re.findall(r"\b(?:sorry|admit)\b", text))
    axiom_decls = re.findall(r"^\s*axiom\s+([A-Za-z0-9_'.]+)", text, flags=re.MULTILINE)
    non_standard = [ax for ax in axiom_decls if ax not in PERMITTED_AXIOMS]
    return {
        "file": str(path),
        "lines": len(lines),
        "sha256": sha256_file(path),
        "sorry_count": sorry_count,
        "axiom_decls": axiom_decls,
        "non_standard_axioms": non_standard,
        "kind": "solution" if solution else "challenge",
        "proof_gate": False,
        "ok": len(non_standard) == 0 and (sorry_count == 0 or not solution),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_man = sub.add_parser("manifest", help="Write SHA256SUMS for files")
    p_man.add_argument("dir", type=Path)
    p_man.add_argument("files", nargs="+", type=Path)

    p_ver = sub.add_parser("verify", help="Verify SHA256SUMS in dir")
    p_ver.add_argument("dir", type=Path)

    p_aud = sub.add_parser("audit", help="Audit a Challenge.lean file")
    p_aud.add_argument("file", type=Path)
    p_aud.add_argument("--solution", action="store_true", help="also fail on any sorry or admit")

    args = ap.parse_args(argv)
    if args.cmd == "manifest":
        m = write_manifest(args.dir, args.files)
        print(f"wrote {m}")
        return 0
    if args.cmd == "verify":
        checked, errors = verify_manifest(args.dir)
        if errors:
            for e in errors:
                print(f"FAIL: {e}", file=sys.stderr)
            return 1
        print(f"OK: verified {checked} file(s)")
        return 0
    info = audit_challenge(args.file, solution=args.solution)
    print(json.dumps(info, indent=2))
    return 0 if info["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
