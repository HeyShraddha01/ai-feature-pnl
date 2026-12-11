"""Publish safety (Part D): no forbidden pattern, path, secret or source document is tracked.

Patterns live in config/publish_safety.yaml so the scan and the list stay in sync. The
test is tuned to avoid false positives (e.g. the AI-token words "token cap"/"input_tokens"
are not secrets; the bare word "token" is not matched).
"""
from __future__ import annotations

import pathlib
import re
import subprocess

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "publish_safety.yaml"

# The scanner's own definition files are exempt from the content scan: they list the
# patterns (and the words "secret"/".env") by definition, so they would otherwise flag
# themselves. Their job is to catch the patterns everywhere else.
SCANNER_FILES = {"config/publish_safety.yaml", "tests/test_publish_safety.py"}


def _tracked_files() -> list[str]:
    out = subprocess.run(["git", "ls-files"], capture_output=True, text=True, cwd=ROOT)
    assert out.returncode == 0, "not a git repo?"
    return [ln for ln in out.stdout.splitlines() if ln]


def _config() -> dict:
    return yaml.safe_load(CONFIG.read_text())


def test_no_forbidden_filename_is_tracked():
    cfg = _config()
    findings = []
    for path in _tracked_files():
        for pat in cfg["forbidden_filenames"]:
            if re.search(pat, path):
                findings.append((path, pat))
    assert not findings, f"forbidden files tracked: {findings}"


def test_no_forbidden_content_in_tracked_text_files():
    cfg = _config()
    binary = tuple(cfg["binary_extensions"])
    findings = []
    for path in _tracked_files():
        if path in SCANNER_FILES or path.endswith(binary):
            continue
        try:
            text = (ROOT / path).read_text(encoding="utf-8")
        except (UnicodeDecodeError, IsADirectoryError, FileNotFoundError):
            continue
        for pat in cfg["forbidden_content"]:
            if re.search(pat, text):
                m = re.search(pat, text)
                snippet = text[max(0, m.start() - 30):m.end() + 30].replace("\n", " ")
                findings.append((path, pat, snippet))
    assert not findings, f"forbidden content tracked: {findings}"


def test_gitignore_covers_local_artefacts():
    # data/, .venv/, caches and .DS_Store must be ignored, not just untracked.
    ignore = (ROOT / ".gitignore").read_text()
    for needle in ("data/", ".venv/", ".DS_Store", "__pycache__"):
        assert needle in ignore, f".gitignore missing {needle}"
