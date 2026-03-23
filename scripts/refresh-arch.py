#!/usr/bin/env python3
"""Refresh the PrimaryApp subgraph in ai-track-docs/architecture.mmd.

Scans samples/book-app-project/ top-level Python modules, detects local
imports via the ast module, then rewrites the PrimaryApp subgraph in the
architecture diagram to reflect actual current state.  Outputs a change
summary (unified diff) describing what shifted.

Usage (from repo root):
    python scripts/refresh-arch.py               # update diagram in-place
    python scripts/refresh-arch.py --dry-run     # show changes, don't write
    python scripts/refresh-arch.py --check       # exit 1 if diagram is stale

Exit 0 = success (no changes, or changes written successfully).
Exit 1 = error, or (with --check) diagram is out of date.
"""

import argparse
import ast
import difflib
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).parent.parent
ARCH_FILE = REPO_ROOT / "ai-track-docs" / "architecture.mmd"
APP_DIR   = REPO_ROOT / "samples" / "book-app-project"

# ---------------------------------------------------------------------------
# Node metadata
# ---------------------------------------------------------------------------

# Python module stem → (node_id, label)
PY_NODES: dict[str, tuple[str, str]] = {
    "book_app":   ("APPPY", "book_app.py\\n(CLI entry point)"),
    "books":      ("BKPY",  "books.py\\n(BookCollection class)"),
    "utils":      ("UTILS", "utils.py\\n(display helpers)"),
    "resilience": ("RESIL", "resilience.py\\n(retry helper)"),
}

# Non-Python nodes: key = relative path from APP_DIR → (node_id, label, diagram relpath)
STATIC_NODES: dict[str, tuple[str, str, str]] = {
    "data.json": (
        "DATA",
        "data.json\\n(JSON persistence)",
        "samples/book-app-project/data.json",
    ),
    "tests/test_books.py": (
        "TESTS",
        "tests/test_books.py\\n(pytest suite)",
        "samples/book-app-project/tests/test_books.py",
    ),
    "pyproject.toml": (
        "TOML",
        "pyproject.toml\\n(project config)",
        "samples/book-app-project/pyproject.toml",
    ),
}

# Data-flow edges that cannot be inferred from Python imports alone
STATIC_EDGES: list[str] = [
    '        BKPY -->|"write: save_books() → atomic rename"| DATA',
    '        DATA -->|"read: load_books() on init"| BKPY',
    '        TOML -.->|"configures: pytest, ruff"| TESTS',
]

# Matches the entire PrimaryApp subgraph block (non-greedy, 4-space indent)
_SUBGRAPH_RE = re.compile(
    r'    subgraph PrimaryApp\["Primary Sample: samples/book-app-project/"\].*?    end',
    re.DOTALL,
)


# ---------------------------------------------------------------------------
# Scanning helpers
# ---------------------------------------------------------------------------

def _scan_py_modules() -> list[tuple[str, Path]]:
    """Return (stem, path) for each top-level .py in APP_DIR (no subdirs)."""
    return sorted(
        (p.stem, p)
        for p in APP_DIR.glob("*.py")
        if not p.name.startswith("_")
    )


def _parse_local_imports(path: Path, known_stems: set[str]) -> list[str]:
    """Return deduplicated list of local module stems imported by *path*."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    seen: set[str] = set()
    result: list[str] = []

    for node in ast.walk(tree):
        stem: str | None = None
        if isinstance(node, ast.ImportFrom):
            stem = (node.module or "").split(".")[0]
        elif isinstance(node, ast.Import):
            for alias in node.names:
                s = alias.name.split(".")[0]
                if s in known_stems and s not in seen:
                    seen.add(s)
                    result.append(s)
            continue

        if stem and stem in known_stems and stem not in seen:
            seen.add(stem)
            result.append(stem)

    return result


def _import_label(path: Path, target_stem: str) -> str:
    """Return comma-separated names imported from *target_stem* in *path*.

    Falls back to the module stem when no ``from … import`` form is found
    (e.g. bare ``import resilience``).
    """
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    names: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            if (node.module or "").split(".")[0] == target_stem:
                names.extend(alias.name for alias in node.names)

    if not names:
        return target_stem

    label = ", ".join(names[:3])
    if len(names) > 3:
        label += ", ..."
    return label


# ---------------------------------------------------------------------------
# Subgraph generation
# ---------------------------------------------------------------------------

def _build_subgraph(modules: list[tuple[str, Path]]) -> str:
    """Generate a fresh PrimaryApp subgraph string from discovered modules."""
    relbase = "samples/book-app-project"
    known_stems = {stem for stem, _ in modules}

    lines: list[str] = [
        '    subgraph PrimaryApp["Primary Sample: samples/book-app-project/"]',
        "        direction LR",
    ]

    # Python module nodes
    node_ids: dict[str, str] = {}
    for stem, path in modules:
        if stem in PY_NODES:
            nid, lbl = PY_NODES[stem]
        else:
            nid = stem.upper().replace("_", "")
            lbl = path.name
        node_ids[stem] = nid
        lines.append(f'        {nid}["{lbl}\\n{relbase}/{path.name}"]')

    # Static non-Python nodes
    for _, (nid, lbl, relpath) in STATIC_NODES.items():
        lines.append(f'        {nid}["{lbl}\\n{relpath}"]')

    # Import edges (auto-detected from source files)
    lines.append("")
    lines.append(
        "        %% ── Dependency flow (import arrows) ──────────────────────────────"
    )

    for stem, path in modules:
        for imp_stem in _parse_local_imports(path, known_stems):
            if imp_stem in node_ids:
                lbl = _import_label(path, imp_stem)
                lines.append(
                    f'        {node_ids[stem]} -->|"imports: {lbl}"| {node_ids[imp_stem]}'
                )

    # Test file edges (TESTS is a static node pointing at discovered modules)
    test_path = APP_DIR / "tests" / "test_books.py"
    if test_path.exists():
        for imp_stem in _parse_local_imports(test_path, known_stems):
            if imp_stem in node_ids:
                lbl = _import_label(test_path, imp_stem)
                lines.append(
                    f'        TESTS -->|"imports: {lbl}"| {node_ids[imp_stem]}'
                )

    # Data-flow edges
    lines.append("")
    lines.append(
        "        %% ── Data flow (read / write) ──────────────────────────────────────"
    )
    for edge in STATIC_EDGES:
        lines.append(edge)

    lines.append("    end")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--dry-run",
        action="store_true",
        help="Print change summary without writing the diagram.",
    )
    mode.add_argument(
        "--check",
        action="store_true",
        help="Exit 1 if the diagram is stale (use in CI to enforce freshness).",
    )
    args = parser.parse_args()

    if not ARCH_FILE.exists():
        print(f"[ERROR] Diagram not found: {ARCH_FILE}", file=sys.stderr)
        return 1

    content = ARCH_FILE.read_text(encoding="utf-8")
    match = _SUBGRAPH_RE.search(content)
    if not match:
        print(
            "[ERROR] Could not locate PrimaryApp subgraph in diagram.",
            file=sys.stderr,
        )
        return 1

    old_subgraph = match.group(0)
    modules = _scan_py_modules()
    new_subgraph = _build_subgraph(modules)

    diff = list(
        difflib.unified_diff(
            old_subgraph.splitlines(keepends=True),
            new_subgraph.splitlines(keepends=True),
            fromfile="architecture.mmd (before)",
            tofile="architecture.mmd (after)",
            lineterm="",
        )
    )

    if not diff:
        print("[OK] Diagram PrimaryApp subgraph is already up to date.")
        return 0

    print("Change summary:")
    print("".join(diff))

    if args.check:
        print(
            "\n[STALE] Diagram is out of date. "
            "Run  python scripts/refresh-arch.py  to update.",
            file=sys.stderr,
        )
        return 1

    if not args.dry_run:
        updated = content[: match.start()] + new_subgraph + content[match.end() :]
        ARCH_FILE.write_text(updated, encoding="utf-8")
        print(f"\n[UPDATED] {ARCH_FILE.relative_to(REPO_ROOT)}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
