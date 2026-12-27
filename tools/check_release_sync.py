# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Pre-push and pre-release consistency gate for PerfectCuboid.

Closes gaps listed in docs/conventions/releases.md that were previously manual:
1. Every docs/releases/vX.Y.Z.md (from v0.6.0 onward) has a ## [X.Y.Z] section in CHANGELOG.md.
2. The latest docs/releases/vX.Y.Z.md has a matching site/_posts/*-release-vX-Y-Z.md post.
3. No stale *.lock files exist under data/.
4. All .github/workflows/*.yml files parse cleanly as YAML (when PyYAML is installed).
5. No git conflict markers exist in tracked text files (docs/, src/, tools/, tests/, site/, lean/).
6. CITATION.cff version matches codemeta.json version.
7. Latest release notes and post census-count parity is checked by tools/check_census_sync.py.
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _parse_ver(name: str) -> tuple[int, int, int] | None:
    m = re.fullmatch(r"v(\d+)\.(\d+)\.(\d+)\.md", name)
    if not m:
        return None
    return int(m.group(1)), int(m.group(2)), int(m.group(3))


def main() -> int:
    errors: list[str] = []

    # 1. CHANGELOG.md parity for v0.6.0+
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    rel_dir = ROOT / "docs/releases"
    releases: list[tuple[tuple[int, int, int], Path]] = []
    for p in rel_dir.glob("v*.md"):
        v = _parse_ver(p.name)
        if v is not None:
            releases.append((v, p))
    releases.sort()
    for v, p in releases:
        if v >= (0, 6, 0):
            tag = f"{v[0]}.{v[1]}.{v[2]}"
            if f"## [{tag}]" not in changelog:
                errors.append(f"CHANGELOG.md missing section ## [{tag}] for {p.relative_to(ROOT)}")

    # 2. Latest release has a matching site/_posts/*-release-vX-Y-Z.md post
    if releases:
        latest_v, _latest_p = releases[-1]
        slug = f"release-v{latest_v[0]}-{latest_v[1]}-{latest_v[2]}.md"
        posts = list((ROOT / "site/_posts").glob(f"*-{slug}"))
        if not posts:
            errors.append(f"site/_posts/ missing release post matching *-{slug}")

    # 3. No stale *.lock files under data/
    locks = sorted(str(p.relative_to(ROOT)) for p in (ROOT / "data").rglob("*.lock"))
    for lk in locks:
        errors.append(f"stale lock file present: {lk}")

    # 4. Workflow YAML syntax check
    wf_dir = ROOT / ".github/workflows"
    try:
        import yaml  # type: ignore[import-untyped]
    except ImportError:
        pass
    else:
        for wf in sorted(wf_dir.glob("*.yml")):
            try:
                yaml.safe_load(wf.read_text(encoding="utf-8"))
            except yaml.YAMLError as exc:
                errors.append(f"invalid workflow YAML {wf.relative_to(ROOT)}: {exc}")

    # 5. Conflict-marker scan on tracked source/doc files
    rg = subprocess.run(
        [
            "git",
            "grep",
            "-nE",
            r"^(<<<<<<< |>>>>>>> )",
            "--",
            "docs",
            "src",
            "tools",
            "tests",
            "site",
            "lean",
            "README.md",
            "CHANGELOG.md",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if rg.returncode == 0 and rg.stdout.strip():
        errors.append(f"git conflict markers found:\n{rg.stdout.strip()}")

    # 6. CITATION.cff and codemeta.json version match
    cff = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    cm = json.loads((ROOT / "codemeta.json").read_text(encoding="utf-8"))
    m_cff = re.search(r'^version:\s*"?([^"\n]+)"?', cff, re.MULTILINE)
    cff_ver = m_cff.group(1).strip() if m_cff else ""
    cm_ver = str(cm.get("version", "")).strip()
    if cff_ver != cm_ver:
        errors.append(f"version mismatch: CITATION.cff={cff_ver!r} vs codemeta.json={cm_ver!r}")

    # 7. Lean 4 zero-sorry / zero-admit scan (ignores single-line '--' comments)
    lean_dir = ROOT / "lean/PerfectCuboid"
    if lean_dir.is_dir():
        for lp in sorted(lean_dir.glob("*.lean")):
            for lineno, line in enumerate(lp.read_text(encoding="utf-8").splitlines(), 1):
                code = line.split("--", 1)[0]
                if re.search(r"\b(sorry|admit)\b", code):
                    errors.append(f"Lean proof hole in {lp.relative_to(ROOT)}:{lineno}: {code.strip()}")

    if errors:
        for e in errors:
            print(f"FAIL: {e}")
        return 1
    latest_label = f"v{releases[-1][0][0]}.{releases[-1][0][1]}.{releases[-1][0][2]}" if releases else "none"
    print(f"release sync: OK (latest={latest_label}, CHANGELOG/post/locks/workflows/versions/lean clean)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
