#!/usr/bin/env python3
"""Validate that ai-track-docs/architecture.mmd is structurally sound.

Checks:
  1. File exists.
  2. Contains a valid Mermaid graph preamble (%%{init or graph/flowchart keyword).
  3. All required node IDs are present in the diagram source.
  4. All real file paths referenced by the diagram exist on disk.

Exit 0 = all checks passed.  Non-zero = one or more failures.

Usage (from repo root):
    python scripts/validate-arch.py
"""

import re
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

REPO_ROOT = Path(__file__).parent.parent
ARCH_FILE = REPO_ROOT / "ai-track-docs" / "architecture.mmd"

# Node IDs that MUST appear in the diagram source.
REQUIRED_NODE_IDS = [
    "APPPY",   # book_app.py  — CLI entry point
    "BKPY",    # books.py     — core BookCollection class
    "UTILS",   # utils.py     — display helpers
    "RESIL",   # resilience.py — retry-with-backoff helper
    "DATA",    # data.json    — JSON persistence
    "TESTS",   # test_books.py — pytest suite
    "TOML",    # pyproject.toml — project/tool config
]

# Real paths (relative to REPO_ROOT) that must exist on disk.
REQUIRED_PATHS = [
    "samples/book-app-project/book_app.py",
    "samples/book-app-project/books.py",
    "samples/book-app-project/utils.py",
    "samples/book-app-project/resilience.py",
    "samples/book-app-project/data.json",
    "samples/book-app-project/tests/test_books.py",
    "samples/book-app-project/pyproject.toml",
]

# Mermaid opening line: %%{init …}, graph TD/LR, or flowchart TD/LR
_MERMAID_PREAMBLE = re.compile(r"(%%\{|^graph\s|^flowchart\s)", re.MULTILINE)


# ---------------------------------------------------------------------------
# Validation logic
# ---------------------------------------------------------------------------

def validate() -> list[str]:
    """Return a list of error strings; empty list means all checks passed."""
    errors: list[str] = []

    # 1. File exists
    if not ARCH_FILE.exists():
        errors.append(f"File not found: {ARCH_FILE.relative_to(REPO_ROOT)}")
        return errors  # can't do further checks without the file

    content = ARCH_FILE.read_text(encoding="utf-8")

    # 2. Mermaid preamble
    if not _MERMAID_PREAMBLE.search(content):
        errors.append(
            "No valid Mermaid preamble found "
            "(expected '%%{init', 'graph TD/LR', or 'flowchart TD/LR')"
        )

    # 3. Required node IDs
    for node_id in REQUIRED_NODE_IDS:
        if node_id not in content:
            errors.append(f"Required node ID '{node_id}' missing from diagram")

    # 4. Required real paths exist on disk
    for rel_path in REQUIRED_PATHS:
        if not (REPO_ROOT / rel_path).exists():
            errors.append(f"Referenced path does not exist on disk: {rel_path}")

    return errors


def main() -> int:
    errors = validate()
    arch_rel = ARCH_FILE.relative_to(REPO_ROOT)

    if errors:
        print(f"[FAIL] Architecture diagram validation — {arch_rel}", file=sys.stderr)
        for err in errors:
            print(f"  ✗ {err}", file=sys.stderr)
        return 1

    print(
        f"[PASS] {arch_rel} — "
        f"{len(REQUIRED_NODE_IDS)} node IDs verified, "
        f"{len(REQUIRED_PATHS)} file paths verified."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
