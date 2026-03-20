<!--
  Walk Track — PR Template
  Fill every section. Delete lines that don't apply but keep all headings.
  Review checklist is at the bottom — check before requesting review.
-->

## Summary

<!-- One sentence: what changed and why. Then bullet the files/modules touched. -->

-
- ***

## Review Focus

<!--
  3–5 bullets telling the reviewer EXACTLY where to look and what invariant to check.
  Format: **`<file>`** — `<what changed>`: confirm `<specific invariant>`.
  Tip: pick the riskiest file / most complex logic change first.
-->

- **``** —
- **``** —
- **``** —

---

## Verification Steps

<!-- Copy-paste commands. Reviewer should be able to run these without reading any other doc. -->

```bash
cd samples/book-app-project

# 1. Install dev deps (if not already installed)
pip install -e ".[dev]"

# 2. Lint
ruff check .
# expected: All checks passed!

# 3. Tests with coverage (hard gate ≥ 75 %)
pytest tests/ -v --tb=short --cov --cov-report=term-missing
# expected: N passed, TOTAL ≥ 75 %
```

<!-- Add any extra steps specific to this change (e.g. running a benchmark, checking a log) -->

---

## Risk & Rollback

<!-- Fill the risk table; add or remove rows as needed. -->

| Risk | Likelihood | Impact | Mitigation |
| ---- | ---------- | ------ | ---------- |
|      | low        | low    |            |

**Rollback:**

```bash
git revert <commit-sha>
# Safe because: <reason — additive, no schema migration, etc.>
```

---

## Track

<!--
  Walk track footer — fill in the blanks.
  Branch naming: learn/walk/rita-ex<N>-<short-name>
-->

Walk exercise N — <short name>
Branch: `learn/walk/rita-ex<N>-<short-name>`
Base: `learn/walk/rita-ex<N-1>-<prev-name>`
Commit: `<sha>`
