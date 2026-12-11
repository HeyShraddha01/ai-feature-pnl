"""ADRs 0001-0009 exist, every heading is filled, and every Commit: line is a real hash."""
from __future__ import annotations

import pathlib
import re
import subprocess

ADR_DIR = pathlib.Path(__file__).resolve().parents[1] / "docs" / "adr"

HEADINGS = [
    "## Problem",
    "## Information and resources available",
    "## Constraints",
    "## Options considered",
    "## Decision",
    "## Where it lives",
    "## Consequences",
    "## Failure modes and error handling",
    "## Security and privacy",
    "## Scale and performance",
    "## Interview questions this answers",
]


def _git_hashes() -> set[str]:
    out = subprocess.run(["git", "log", "--format=%H"], capture_output=True, text=True).stdout
    return {line.strip() for line in out.splitlines()}


def test_core_adrs_exist():
    for n in range(1, 10):
        matches = list(ADR_DIR.glob(f"{n:04d}-*.md"))
        assert matches, f"ADR {n:04d} missing"


def test_every_heading_filled():
    for path in ADR_DIR.glob("*.md"):
        text = path.read_text()
        for heading in HEADINGS:
            assert heading in text, f"{path.name} missing heading {heading!r}"
        # each heading has content (next non-empty line after it)
        for heading in HEADINGS:
            idx = text.index(heading)
            rest = text[idx + len(heading):]
            body = rest.split("\n\n", 1)[-1] if "\n\n" in rest else rest
            assert body.strip(), f"{path.name} heading {heading!r} is empty"


def test_every_commit_line_holds_a_real_hash():
    hashes = _git_hashes()
    for path in ADR_DIR.glob("*.md"):
        m = re.search(r"Commit:\s*([0-9a-f]{7,})", path.read_text())
        assert m, f"{path.name} has no Commit: hash"
        short = m.group(1)
        assert any(h.startswith(short) for h in hashes), f"{path.name} Commit: {short} not in git log"
