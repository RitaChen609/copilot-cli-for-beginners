#!/usr/bin/env python3
"""Autofix script: run ruff in safe-fix mode, then report remaining findings.

Runs ruff's safe fixes (``--fix``) on the project, then re-runs the full
configured rule set to surface any issues that require manual attention.
Exit code mirrors ruff's final check so this script is CI-friendly.

Usage::

    # Fix what can be fixed automatically, then show what's left:
    python scripts/fix-static.py

    # Dry-run: report findings without applying any fixes:
    python scripts/fix-static.py --check

Exit codes:
    0  — no findings after fix (or no findings in --check mode)
    1  — findings remaing; inspect output, fix manually, or add a justified
         ``# noqa: <RULE>`` suppression (see pyproject.toml for precedents)
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent


def main() -> None:
    check_only = "--check" in sys.argv

    if not check_only:
        result = subprocess.run(
            ["ruff", "check", ".", "--fix"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        fixed_output = (result.stdout + result.stderr).strip()
        if fixed_output and "All checks passed" not in fixed_output:
            print("[ruff --fix output]\n" + fixed_output + "\n")

    # Report remaining findings (exit code mirrors ruff's)
    final = subprocess.run(["ruff", "check", "."], cwd=ROOT)
    sys.exit(final.returncode)


if __name__ == "__main__":
    main()
