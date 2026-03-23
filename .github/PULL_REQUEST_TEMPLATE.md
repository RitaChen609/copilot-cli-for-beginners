<!--
  Run Track — PR Template  (upgraded from Walk Track in Run Ex11)
  Fill every section. Delete individual lines that don't apply but keep all headings.
  Walk through the AI / Reviewer Checklist BEFORE requesting review.
  Document every non-trivial finding in Findings & Responses.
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

## AI / Reviewer Checklist

<!--
  Run track: walk through every domain before requesting review.
  Check each box, or add a note explaining why the item is N/A.
  If a box reveals a problem, fix it and note it in Findings & Responses below.
-->

### Correctness

- [ ] Logic changes have matching test assertions
- [ ] Edge cases (empty input, `None`, `OSError`, missing file) are covered or explicitly N/A
- [ ] No silent failures — exceptions are logged and/or re-raised

### Test Coverage

- [ ] New code paths have tests; coverage did not drop below the 75 % hard gate
- [ ] Brittle assertions replaced (e.g. hardcoded record count/index → filter by field)
- [ ] Contract tests (if relevant) still pass unchanged

### Security

- [ ] No secrets or credentials in code, tests, or CI env vars
- [ ] No new external input accepted without validation
- [ ] gitleaks scan will pass (run `git log` / check `.gitleaks.toml` allowlist if needed)

### Performance

- [ ] No new O(n²) loop over the book collection introduced
- [ ] Structured log records confirm no unexpected latency regression
- [ ] Benchmark baseline not materially affected (if benchmarks were touched)

### Documentation

- [ ] Relevant `ai-track-docs/` doc updated (logging, ci-baseline, pr-hygiene, etc.)
- [ ] Run Ex N validation section added to the relevant doc
- [ ] `README.md` or `GLOSSARY.md` updated if a new term or concept was introduced

---

## Findings & Responses

<!--
  List each finding from the checklist above that was not an immediate pass.
  Format: **[Domain] Finding**: <description>  →  **Response**: <action taken or reasoning>.
  If all checks pass cleanly, write: "No findings — all checklist items passed."
-->

- No findings — all checklist items passed.

---

## Track

<!--
  Run track footer — fill in the blanks.
  Branch naming: learn/run/rita-ex<N>-<short-name>
-->

Run exercise N — <short name>
Branch: `learn/run/rita-ex<N>-<short-name>`
Base: `learn/run/rita-ex<N-1>-<prev-name>`
Commit: `<sha>`
