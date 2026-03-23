#!/usr/bin/env python3
"""Local CI fallback script for samples/book-app-project.

Mirrors what .github/workflows/python-tests.yml does in GitHub Actions.
Run from any directory:

    python samples/book-app-project/scripts/run-tests.py

Or from the project root:

    python scripts/run-tests.py          # if cwd is samples/book-app-project

Exit code 0 = all tests passed.  Non-zero = failure (safe to use in CI chains).
"""

import os
import subprocess
import sys

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(cmd: list[str], cwd: str) -> int:
    print(f"\n>>> {' '.join(cmd)}")
    result = subprocess.run(cmd, cwd=cwd)
    return result.returncode


def main() -> int:
    print(f"Python {sys.version}")
    print(f"Project: {PROJECT_DIR}\n")

    # 1. Install / verify dependencies
    rc = run(
        [sys.executable, "-m", "pip", "install", "--quiet",
         "pytest>=9,<10", "ruff>=0.9,<1", "pytest-cov>=7,<8"],
        PROJECT_DIR,
    )
    if rc != 0:
        print("\n[FAIL] pip install failed.", file=sys.stderr)
        return rc

    # 2. Lint (ruff)
    rc = run([sys.executable, "-m", "ruff", "check", "."], PROJECT_DIR)
    if rc != 0:
        print("\n[FAIL] Lint failed. Run: ruff check . --output-format=concise", file=sys.stderr)
        return rc

    # 3. Run tests
    rc = run(
        [sys.executable, "-m", "pytest", "tests/test_books.py", "-v", "--tb=short"],
        PROJECT_DIR,
    )
    if rc != 0:
        print("\n[FAIL] Tests failed.", file=sys.stderr)
        return rc

    print("\n[PASS] All checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
