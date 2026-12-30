# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Fail if a private word appears in a tracked file or in an unpushed commit message.

The words (names, machine names, addresses that must never be published) are kept outside the
repository, one per line, in the file named by $PC_PRIVATE_WORDS or else in
~/.config/perfect-cuboid/private-words.txt. Without that file the check is skipped, so it runs
only on machines of the owner's. Matches are reported by file and line, never by the word.

    python3 tools/check_private_words.py
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT = Path.home() / ".config/perfect-cuboid/private-words.txt"
MAX_BYTES = 20_000_000


def main() -> int:
    source = Path(os.environ.get("PC_PRIVATE_WORDS", DEFAULT))
    if not source.is_file():
        print("private words: skipped (no private-word list on this machine)")
        return 0
    words = [w.strip().lower() for w in source.read_text(encoding="utf-8").splitlines() if w.strip()]
    tracked = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True,
                             check=True).stdout.decode().split("\0")
    hits: list[str] = []
    for rel in filter(None, tracked):
        path = ROOT / rel
        if not path.is_file() or path.stat().st_size > MAX_BYTES:
            continue
        try:
            text = path.read_text(encoding="utf-8").lower()
        except UnicodeDecodeError:
            continue
        hits += [f"{rel}:{n}" for n, line in enumerate(text.splitlines(), 1)
                 if any(w in line for w in words)]
    base = "origin/main" if subprocess.run(["git", "rev-parse", "-q", "--verify", "origin/main"],
                                           cwd=ROOT, capture_output=True, check=False).returncode == 0 else None
    log = subprocess.run(["git", "log", "--format=%H%n%an%n%ae%n%cn%n%ce%n%B%x00",
                          f"{base}..HEAD" if base else "HEAD"],
                         cwd=ROOT, capture_output=True, text=True, check=True).stdout
    for entry in filter(str.strip, log.split("\0")):
        sha = entry.strip().split("\n", 1)[0]
        if any(w in entry.lower() for w in words):
            hits.append(f"commit {sha[:12]}")
    for h in hits:
        print(f"PRIVATE WORD: {h}")
    print(f"private words: {'OK' if not hits else str(len(hits)) + ' hit(s)'} "
          f"({len(words)} words, {len(tracked)} tracked files)")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
