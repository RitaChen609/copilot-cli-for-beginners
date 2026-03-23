# Type Safety & Static Analysis

`Last updated: 2026-03-23 (Run Ex14 — expanded ruff rule set, 7 findings resolved)`

---

## Overview

Static analysis is configured via **ruff** in `pyproject.toml`.
Run locally with:

```bash
cd samples/book-app-project
ruff check .              # report only
ruff check . --fix        # apply safe fixes
python scripts/fix-static.py           # autofix then report
python scripts/fix-static.py --check   # dry-run report
```

---

## Rule Set (as of Ex14)

| Rule family    | Code(s)                      | Scope                            | Rationale                                    |
| -------------- | ---------------------------- | -------------------------------- | -------------------------------------------- |
| pycodestyle    | `E`, `W`                     | all files                        | Style consistency                            |
| pyflakes       | `F`                          | all files                        | Undefined names, unused imports              |
| isort          | `I`                          | all files                        | Import ordering                              |
| pyupgrade      | `UP`                         | all files                        | Modern Python idioms (3.10+ target)          |
| bugbear        | `B`                          | all files                        | Common bugs and design issues                |
| annotations    | `ANN001`, `ANN002`, `ANN003` | `books.py`, `resilience.py` only | Parameter type annotations (Ex14)            |
| annotations    | `ANN201`, `ANN202`, `ANN204` | `books.py`, `resilience.py` only | Return type annotations (Ex14 / Walk track)  |
| comprehensions | `C4`                         | all files                        | Prefer comprehensions over map/filter        |
| simplify       | `SIM`                        | all files                        | Simplify conditionals, suppress, etc. (Ex14) |
| return         | `RET`                        | all files                        | Explicit return statements (Ex14)            |
| performance    | `PERF`                       | all files                        | Avoid loop anti-patterns (Ex14)              |

**Global ignores**: `E501` (line-too-long) — not enforced in this beginner-focused codebase.

---

## Run Ex14 — Type Safety / Static Analysis

### Baseline

Before Ex14, the configured rules were `E/W/F/I/UP/B` + `ANN201/ANN202/ANN204`.
Running `ruff check .` reported **0 findings**.

Running `ruff check . --select "E,W,F,I,UP,B,ANN,C4,SIM,RET,PERF,TCH,N"` revealed **96 potential findings**:

| Category  | Count | Notes                                       |
| --------- | ----- | ------------------------------------------- |
| `ANN001`  | 61    | Parameter annotations (mostly in tests)     |
| `E501`    | 23    | Line-too-long (globally ignored)            |
| `ANN002`  | 4     | `*args` annotations (test helpers)          |
| `ANN003`  | 3     | `**kwargs` annotations (test helpers)       |
| `PERF203` | 1     | try-except in loop — `resilience.py`        |
| `RET503`  | 1     | Implicit return — `resilience.py`           |
| `RET504`  | 1     | Unnecessary assignment — `test_contract.py` |
| `SIM105`  | 1     | Suppressible exception — `books.py`         |
| `SIM108`  | 1     | if-else block vs ternary — `utils.py`       |

### Findings Resolved (7)

| #   | Rule   | File                        | Fix                                                                               |
| --- | ------ | --------------------------- | --------------------------------------------------------------------------------- |
| 1   | SIM105 | `books.py:68`               | Replaced nested `try-except-pass` with `contextlib.suppress(FileNotFoundError)`   |
| 2   | RET503 | `resilience.py` (end)       | Added `raise RuntimeError("unreachable")` after for-loop (+ `# pragma: no cover`) |
| 3   | SIM108 | `utils.py:46`               | Simplified `_flag()` if-else to ternary: `default if raw is None else raw != "0"` |
| 4   | ANN001 | `utils.py:137`              | Annotated `_book_status_label(book: "Book")` via TYPE_CHECKING forward ref        |
| 5   | ANN001 | `utils.py:151`              | Annotated `print_books(books: "list[Book]")` via TYPE_CHECKING forward ref        |
| 6   | ANN001 | `book_app.py:9`             | Annotated `show_books(books: list[Book])` (direct import added)                   |
| 7   | RET504 | `tests/test_contract.py:68` | Inlined `return json.load(fh)` directly (removed unnecessary `data` variable)     |

### Suppressions (Documented)

| Rule           | Location                  | Suppression method       | Justification                                                                                                                                                                                         |
| -------------- | ------------------------- | ------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| PERF203        | `resilience.py:96`        | `# noqa: PERF203` inline | try-except in loop is intentional; each retry attempt must catch its own exception. Restructuring to avoid the except inside the loop would require unbounded state and complicate the backoff logic. |
| ANN001/002/003 | `tests/*`                 | `per-file-ignores`       | Test files contain inline micro-functions (e.g. `fail_dump(*args, **kwargs)`) where annotations add noise without value. Test helpers are not part of the public API.                                 |
| ANN001/002/003 | `benchmarks/*`            | `per-file-ignores`       | Benchmark scripts are single-purpose throwaway code; annotation overhead not justified.                                                                                                               |
| ANN001/002/003 | `scripts/*`               | `per-file-ignores`       | Utility scripts (not module code); annotation enforcement not in scope.                                                                                                                               |
| ANN201/202/204 | `utils.py`, `book_app.py` | `per-file-ignores`       | Return-type enforcement is scoped to `books.py` and `resilience.py` only (the stable domain API). CLI helpers in utils.py and book_app.py are exempted for beginner-friendliness.                     |

### After-state

```bash
ruff check .   → All checks passed!   (0 findings, expanded rule set)
pytest tests/  → 59 passed, 96% coverage
python scripts/fix-static.py  → All checks passed!
```

### Autofix Script

`scripts/fix-static.py` provides a repeatable, CI-friendly entrypoint:

```bash
# Apply safe fixes, then report remaining issues:
python scripts/fix-static.py

# Dry-run (report only, no changes):
python scripts/fix-static.py --check
```

Exit code mirrors ruff: `0` = clean, `1` = findings remain.

### Architecture note

The `TYPE_CHECKING` import added to `utils.py` creates a _type-level_ dependency on
`books.py` (visible in `architecture.mmd` as `UTILS → BKPY`). This is **not** a
runtime import — `TYPE_CHECKING` is `False` at runtime, so no circular dependency
is introduced. The arch diagram reflects the static-analysis graph.

---

## Rollback

To revert the rule expansion only (keep code fixes):

```toml
# In pyproject.toml [tool.ruff.lint]:
select = ["E", "W", "F", "I", "UP", "B", "ANN201", "ANN202", "ANN204"]
```

To revert all code changes: `git revert <Ex14 commit hash>`.
No data-file or migration changes required.
