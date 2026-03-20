# Walk Track — Copilot Onboarding Prompt

> **How to use this file:** Paste the block below into GitHub Copilot Chat (VS Code)
> or Copilot CLI as your first message for any Walk exercise. It gives Copilot the
> repo context, rules, and conventions it needs to help you work effectively.

---

## Copilot Onboarding Prompt (copy-paste ready)

```
You are helping me work through the Walk track of the GitHub Copilot CLI for
Beginners course. Here is the repo context and workflow you must follow.

--- REPO CONTEXT ---

Repository: copilot-cli-for-beginners (educational, not a deployable app)
Primary sample: samples/book-app-project/  (Python CLI book-collection app)

Key files in the primary sample:
  books.py            — BookCollection class (add/remove/find/save)
  book_app.py         — CLI entry point (argparse dispatch)
  utils.py            — display helpers (print_books, _book_status_label, etc.)
  data.json           — JSON persistence (atomic write via os.replace)
  tests/test_books.py — pytest suite (22 tests, 81 % coverage)
  pyproject.toml      — project config: pytest, ruff, coverage (fail_under=75)

Architecture diagram: ai-track-docs/architecture.mmd
Validation script:    scripts/validate-arch.py

--- CONVENTIONS ---

1. PLAN FIRST. Before writing any code, list:
   - Which files will change and why
   - Expected impact (behaviour change / refactor / docs only)
   - Test strategy

2. GENERATE DIFFS FILE BY FILE. Present one file at a time so I can review
   and accept each change individually.

3. KEEP SCOPE SMALL. Touch 2–4 files maximum per exercise. If the change
   spreads wider, narrow it.

4. DO NOT TOUCH intentional-bug files:
   - samples/book-app-buggy/
   - samples/buggy-code/
   These contain deliberate bugs for Chapter 3 exercises.

5. DO NOT modify submodule or vendor paths.

--- QUALITY GATES (must all pass before PR) ---

From samples/book-app-project/:
  ruff check .
  pytest tests/ --cov --cov-report=term-missing   # total >= 75 %

From repo root:
  python scripts/validate-arch.py

--- BRANCHING ---

Branch naming: learn/walk/<username>-ex<N>-<short-name>
Each branch is based on the previous exercise's branch.
PR base = previous exercise branch.

--- PR TEMPLATE ---

Title: GHCP -- Walk: <ex#> <name>

Summary
- What changed and why
- Plan: <inline>
- Files/paths touched

Evidence
- <command> -> <output summary>
- Coverage: <total %>

Risk & Rollback
- Risk: low/medium/high
- Rollback: revert <SHA>

Review Focus
- <key areas>
- Verification: <commands reviewer can run>

Track
- Level: Walk
- Exercise: <ex#>

--- CURRENT EXERCISE ---

[Replace this line with the exercise number and goal, e.g.:
 "Exercise 5 — add input validation for add_book: reject blank titles."]
```

---

## Quick Reference

| Command                                          | Purpose                                           |
| ------------------------------------------------ | ------------------------------------------------- |
| `ruff check .`                                   | Lint check (run from `samples/book-app-project/`) |
| `pytest tests/ --cov --cov-report=term-missing`  | Tests + coverage                                  |
| `python scripts/validate-arch.py`                | Diagram node/path checks (repo root)              |
| `git checkout -b learn/walk/<user>-ex<N>-<name>` | Create exercise branch                            |

## Coverage Baseline (as of Ex3)

| Module     | Coverage |
| ---------- | -------- |
| `books.py` | 90 %     |
| `utils.py` | 61 %     |
| **TOTAL**  | **81 %** |

Threshold: **75 %** (`fail_under` in `pyproject.toml`). The 14 uncovered lines
in `utils.py` are interactive I/O helpers that require stdin mocking.

## Further Reading

- [CONTRIBUTING.md](../CONTRIBUTING.md) — branching strategy and PR template in full
- [ai-track-docs/SYSTEM-OVERVIEW.md](../ai-track-docs/SYSTEM-OVERVIEW.md) — full repo layout
- [ai-track-docs/architecture.mmd](../ai-track-docs/architecture.mmd) — rendered architecture diagram
