# Backlog — `book-app-project`

Generated: 2026-03-19  
Last updated: 2026-03-23 (Run Ex12 — added ITEM-11 through ITEM-15, Run track epic)  
Scope: `samples/book-app-project/` — Python CLI book collection app  
Format: each item has a user story, acceptance criteria, code link(s), and a risk/effort estimate.

Azure DevOps import note: paste each item's **Title** and **Description** directly into a new Product Backlog Item (PBI). The Acceptance Criteria field maps to the "Acceptance Criteria" section below each story. Labels map to Area Path `book-app/crawl`.

---

## ITEM-1 — Duplicate-title guard in `add_book`

**Type:** Feature  
**Priority:** High  
**Effort:** S (small — one guard clause + one test)

### User Story

> As a reader, I want the app to reject adding a book with an identical title so that my collection stays free of accidental duplicates.

### Problem observed

[`books.py` → `BookCollection.add_book`](../samples/book-app-project/books.py) appends without checking for an existing title. Calling `add_book("Dune", ...)` twice silently creates two entries. [`tests/test_books.py` → `test_add_book`](../samples/book-app-project/tests/test_books.py) does not cover the duplicate path.

### Acceptance Criteria

- [ ] `add_book(title, ...)` returns `None` (or raises `ValueError`) when a book with the same title (case-insensitive) already exists in `self.books`.
- [ ] The duplicate is **not** appended and `save_books()` is **not** called.
- [ ] A log record is emitted: `{"op": "add_book", "status": "duplicate", ...}`.
- [ ] New test `test_add_book_duplicate` asserts the guard and confirms the collection length is unchanged.
- [ ] Existing tests all pass (16 → 17).

### Code pointers

| File                                                                     | Lines                 | Notes                                         |
| ------------------------------------------------------------------------ | --------------------- | --------------------------------------------- |
| [`books.py`](../samples/book-app-project/books.py)                       | `add_book` method     | Insert guard before `self.books.append(book)` |
| [`tests/test_books.py`](../samples/book-app-project/tests/test_books.py) | after `test_add_book` | Add `test_add_book_duplicate`                 |

---

## ITEM-2 — Search by author with partial-match support

**Type:** Feature  
**Priority:** Medium  
**Effort:** S

### User Story

> As a reader, I want to search for all books by a given author so that I can browse my collection by a favourite writer without scrolling the full list.

### Problem observed

[`books.py` → `BookCollection.find_by_author`](../samples/book-app-project/books.py) exists but performs an **exact, case-insensitive** match only (`book.author.lower() == author.lower()`). A search for `"tolkien"` misses `"J.R.R. Tolkien"`. The method is also not wired into [`book_app.py`](../samples/book-app-project/book_app.py) — there is no menu option to invoke it.

### Acceptance Criteria

- [ ] `find_by_author(author)` matches when `author` is a **substring** of `book.author` (case-insensitive).
- [ ] A new menu option **"6. Search by author"** is added in [`utils.py` → `print_menu`](../samples/book-app-project/utils.py) and handled in [`book_app.py`](../samples/book-app-project/book_app.py).
- [ ] [`utils.py` → `get_user_choice`](../samples/book-app-project/utils.py) prompt updated to `(1-6)`.
- [ ] New tests: exact match, partial match, no match, case variation — all in `test_books.py`.
- [ ] Existing 16 tests pass.

### Code pointers

| File                                                     | Lines                           | Notes                           |
| -------------------------------------------------------- | ------------------------------- | ------------------------------- |
| [`books.py`](../samples/book-app-project/books.py)       | `find_by_author`                | Change `==` to `in` (substring) |
| [`utils.py`](../samples/book-app-project/utils.py)       | `print_menu`, `get_user_choice` | Add option 6                    |
| [`book_app.py`](../samples/book-app-project/book_app.py) | main loop                       | Handle choice `"6"`             |

---

## ITEM-3 — Year-range validation in `_validate_year`

**Type:** Improvement  
**Priority:** Medium  
**Effort:** XS

### User Story

> As a reader, I want the app to reject obviously wrong years (e.g. `-5` or `9999`) so that my data stays plausible without manual cleanup.

### Problem observed

[`utils.py` → `_validate_year`](../samples/book-app-project/utils.py) returns `0` only on non-numeric input. Negative years (`-500`), year `0`, and far-future years (`3000`) are silently accepted. [`test_validate_year_valid`](../samples/book-app-project/tests/test_books.py) only covers well-formed integers without boundary testing.

### Acceptance Criteria

- [ ] `_validate_year(year_str)` returns `0` for any year < 1 or > current year + 1.
- [ ] The boundary check is expressed as named constants (e.g. `_YEAR_MIN = 1`, `_YEAR_MAX = datetime.date.today().year + 1`) so they are testable and documented.
- [ ] New tests: `test_validate_year_negative`, `test_validate_year_future`, `test_validate_year_boundary_min`, `test_validate_year_boundary_max`.
- [ ] `get_book_details()` error message updated to mention the valid range.
- [ ] Existing 16 tests pass.

### Code pointers

| File                                                                     | Lines                    | Notes                                          |
| ------------------------------------------------------------------------ | ------------------------ | ---------------------------------------------- |
| [`utils.py`](../samples/book-app-project/utils.py)                       | `_validate_year`         | Add range check after successful `int()` parse |
| [`utils.py`](../samples/book-app-project/utils.py)                       | `get_book_details`       | Update error message to include valid range    |
| [`tests/test_books.py`](../samples/book-app-project/tests/test_books.py) | `_validate_year` section | Add 4 boundary tests                           |

---

## ITEM-4 — Persist log output to a rotating file

**Type:** Observability  
**Priority:** Low  
**Effort:** M (medium — config + test + doc update)

### User Story

> As a developer running the app in a long-lived session, I want logs written to a rotating file so that I can audit recent operations after the fact without keeping the terminal open.

### Problem observed

[`books.py`](../samples/book-app-project/books.py) emits structured JSON logs via `logger.info(...)` but only when a handler is attached externally. [`ai-track-docs/logging.md`](logging.md) documents three manual enablement options, all requiring the caller to configure `logging`. There is no out-of-the-box path to durable log storage.

### Acceptance Criteria

- [ ] A new function `configure_file_logging(log_dir: str = "logs", max_bytes: int = 500_000, backup_count: int = 3)` is added to `books.py` (or a new `log_config.py`).
- [ ] The function attaches a `logging.handlers.RotatingFileHandler` to `logger` with JSON formatting consistent with the existing `_log()` output.
- [ ] `book_app.py` calls `configure_file_logging()` at startup (opt-in via env var `BOOK_LOG_FILE=1`).
- [ ] The `logs/` directory is added to `.gitignore`.
- [ ] `ai-track-docs/logging.md` "Enable options" section updated with File option.
- [ ] New test verifies `configure_file_logging` attaches a handler and the file contains valid JSON after one `add_book` call.

### Code pointers

| File                                                     | Lines                | Notes                                       |
| -------------------------------------------------------- | -------------------- | ------------------------------------------- |
| [`books.py`](../samples/book-app-project/books.py)       | top of file          | Add `configure_file_logging` function       |
| [`book_app.py`](../samples/book-app-project/book_app.py) | `main()` entry       | Conditionally call `configure_file_logging` |
| [`.gitignore`](../.gitignore)                            | —                    | Add `logs/`                                 |
| [`ai-track-docs/logging.md`](logging.md)                 | Enable options table | Add File option row                         |

---

## ITEM-5 — Export collection to CSV

**Type:** Feature  
**Priority:** Low  
**Effort:** M

### User Story

> As a reader, I want to export my book collection to a CSV file so that I can open it in Excel or share it with someone who does not have the app.

### Problem observed

The only persistence format is [`data.json`](../samples/book-app-project/data.json). There is no export path. [`BookCollection`](../samples/book-app-project/books.py) exposes `list_books()` and uses `dataclasses.asdict()` internally, making a CSV export straightforward to add without touching storage logic.

### Acceptance Criteria

- [ ] `BookCollection.export_csv(path: str)` writes one row per book with headers `title,author,year,read`.
- [ ] Uses `csv.DictWriter` from the standard library — no new dependencies.
- [ ] A new menu option **"7. Export to CSV"** prompts for a file path and calls `export_csv`.
- [ ] Export emits a log record: `{"op": "export_csv", "status": "ok", "path": ..., "count": ...}`.
- [ ] New tests: empty collection produces header-only file; non-empty collection round-trips correctly via `csv.DictReader`.
- [ ] `pyproject.toml` unchanged (stdlib only).

### Code pointers

| File                                                                     | Lines                           | Notes                   |
| ------------------------------------------------------------------------ | ------------------------------- | ----------------------- |
| [`books.py`](../samples/book-app-project/books.py)                       | after `find_by_author`          | Add `export_csv` method |
| [`utils.py`](../samples/book-app-project/utils.py)                       | `print_menu`, `get_user_choice` | Add option 7            |
| [`book_app.py`](../samples/book-app-project/book_app.py)                 | main loop                       | Handle choice `"7"`     |
| [`tests/test_books.py`](../samples/book-app-project/tests/test_books.py) | new section                     | 2 CSV round-trip tests  |

---

## Summary Table

### Crawl track items

| ID     | Title                                     | Type          | Priority | Effort | Risk                                                        |
| ------ | ----------------------------------------- | ------------- | -------- | ------ | ----------------------------------------------------------- |
| ITEM-1 | Duplicate-title guard in `add_book`       | Feature       | High     | S      | Low — additive guard, no schema change                      |
| ITEM-2 | Search by author with partial-match       | Feature       | Medium   | S      | Low — changes `==` to `in`, fully tested                    |
| ITEM-3 | Year-range validation in `_validate_year` | Improvement   | Medium   | XS     | Low — tightens existing helper, backward-compat return type |
| ITEM-4 | Persist log output to rotating file       | Observability | Low      | M      | Low — additive; off by default via env var                  |
| ITEM-5 | Export collection to CSV                  | Feature       | Low      | M      | Low — stdlib only, new method, no existing logic touched    |

### Walk track items (Epic: Observability, Quality, and Toolchain Hardening)

| ID      | Title                                    | Type          | Priority | Effort | Risk                                            |
| ------- | ---------------------------------------- | ------------- | -------- | ------ | ----------------------------------------------- |
| ITEM-6  | Raise `utils.py` coverage to ≥ 80 %      | Test quality  | High     | S      | Low — new tests only                            |
| ITEM-7  | Instrument `list_books` with count log   | Observability | Medium   | XS     | Low — 2-line change + 1 test                    |
| ITEM-8  | Contract tests for schema evolution      | Test quality  | Medium   | S      | Low — additive tests, existing schema unchanged |
| ITEM-9  | Tighten gitleaks allowlist to file-level | Security      | Medium   | XS     | Low — config only, no code change               |
| ITEM-10 | Configurable CI soft-gate threshold      | Toolchain     | Low      | S      | Low — script + YAML change, no logic change     |

All five items are **additive** — none require changing existing data structures or breaking the current 16-test baseline.

---

## Walk Track Epic — Observability, Quality, and Toolchain Hardening

**Epic scope:** Close the gaps exposed by Walk exercises Ex1–Ex11. All items are additive; none break existing tests or the data schema.  
**Baseline at epic creation:** 32 tests, books.py 92%, utils.py 61%, TOTAL 83%, Python 3.13.2, pytest-cov 6.3.0, ruff 0.15.7.  
**Tracker:** GitHub Issues are disabled for this repo. Items are tracked here in `backlog.md`. To enable Issues: repo Settings → Features → ☑ Issues.  
**Dependency order:** ITEM-7 before ITEM-6 (logging tests add a few % as a side-effect if done first); ITEM-8 independent; ITEM-9 independent; ITEM-10 independent.

---

## ITEM-6 — Raise `utils.py` coverage to ≥ 80 %

**Type:** Test quality  
**Priority:** High  
**Effort:** S  
**Depends on:** none (ITEM-7 may add a few covered lines as a side-effect if done first)

### User Story

> As a maintainer, I want `utils.py` to have ≥ 80 % test coverage so that display logic regressions are caught before they reach users.

### Problem observed

`utils.py` has been at **61 %** coverage since Ex2 (Walk). The uncovered lines are:

- `utils.py:21–26` — `print_menu()` body (prints to stdout)
- `utils.py:31` — `get_user_choice()` (reads from stdin)
- `utils.py:60–68` — `print_books()` formatting loop

These are untested because they write to stdout/stdin. [`tests/test_books.py`](../samples/book-app-project/tests/test_books.py) exercises `_validate_year` and `_book_status_label` but skips the I/O functions.

### Acceptance Criteria

- [ ] `print_menu()` is tested using `capsys` — assert the printed string contains all 5 option labels.
- [ ] `print_books()` is tested using `capsys` — non-empty list prints expected lines; empty list prints `"No books found"`.
- [ ] `get_user_choice()` is tested using `monkeypatch` on `builtins.input`.
- [ ] `utils.py` coverage reaches **≥ 80 %** (`pytest tests/ --cov --cov-report=term-missing`).
- [ ] TOTAL coverage reaches **≥ 85 %** (clears the soft-gate advisory threshold from Ex10).
- [ ] All existing 32 tests continue to pass.

### Code pointers

| File                                                                     | Lines            | Notes                                        |
| ------------------------------------------------------------------------ | ---------------- | -------------------------------------------- |
| [`utils.py`](../samples/book-app-project/utils.py)                       | 21–26, 31, 60–68 | Uncovered lines per coverage report          |
| [`tests/test_books.py`](../samples/book-app-project/tests/test_books.py) | end of file      | Add new `# utils.py — I/O functions` section |

---

## ITEM-7 — Instrument `list_books` with a count log record

**Type:** Observability  
**Priority:** Medium  
**Effort:** XS  
**Depends on:** none

### User Story

> As an operator, I want every `list_books` call to emit a structured log record so that I can track collection size over time without querying the data file.

### Problem observed

During Ex9 (Walk), `load_books` was instrumented and all write operations (`add_book`, `remove_book`, `mark_as_read`) already emit logs. `list_books()` remains silent — it is the only high-frequency operation with zero observability. In a long-running session this means collection-size trends are invisible.

### Acceptance Criteria

- [ ] `list_books()` calls `_log("list_books", "ok", _elapsed_ms(t0), count=len(self.books))` before returning.
- [ ] The log record includes `op`, `status`, `elapsed_ms`, and `count` fields consistent with `load_books`.
- [ ] New test `test_list_books_emits_log` asserts the record fields (using the existing `log_records` fixture).
- [ ] `ai-track-docs/logging.md` operations table updated: `list_books` row changes from `Not logged` to `Always: ok + count`.
- [ ] All existing 32 tests continue to pass.

### Code pointers

| File                                                                     | Lines               | Notes                                   |
| ------------------------------------------------------------------------ | ------------------- | --------------------------------------- |
| [`books.py`](../samples/book-app-project/books.py)                       | `list_books` method | Add `t0`, `_log` call, return unchanged |
| [`tests/test_books.py`](../samples/book-app-project/tests/test_books.py) | log section         | Add `test_list_books_emits_log`         |
| [`ai-track-docs/logging.md`](logging.md)                                 | operations table    | Update `list_books` row                 |

---

## ITEM-8 — Expand contract tests to cover schema evolution (optional fields)

**Type:** Test quality  
**Priority:** Medium  
**Effort:** S  
**Depends on:** none

### User Story

> As a maintainer, I want contract tests to verify that optional future fields in `data.json` are handled gracefully so that the app is forwards-compatible with schema extensions.

### Problem observed

During Ex5 (Walk), `tests/contracts/book_schema.json` was configured with `"additionalProperties": false`, and `test_contract.py` validates current records only. If a future version adds an optional field (e.g. `"genre"` or `"isbn"`) the contract test would incorrectly fail on records written by the newer version, creating a false-alarm barrier to schema evolution.

### Acceptance Criteria

- [ ] `book_schema.json` is updated to loosen `additionalProperties` **or** a sibling schema `book_schema_v2.json` is added that adds one optional field (`genre: string`), so the contract evolution path is explicitly documented.
- [ ] A new test `TestBookSchemaEvolution` in `test_contract.py` asserts that a record with an extra `genre` field **passes** validation against the v2 schema.
- [ ] A new test asserts that a record missing a **required** field still fails (regression guard).
- [ ] `tests/contracts/` README or inline comments explain the versioning strategy.
- [ ] All existing 29 contract + unit tests continue to pass.

### Code pointers

| File                                                                                               | Lines                  | Notes                                             |
| -------------------------------------------------------------------------------------------------- | ---------------------- | ------------------------------------------------- |
| [`tests/contracts/book_schema.json`](../samples/book-app-project/tests/contracts/book_schema.json) | `additionalProperties` | Change to `true` or add `$defs` with a v2 variant |
| [`tests/test_contract.py`](../samples/book-app-project/tests/test_contract.py)                     | `TestBookSchema` class | Add `TestBookSchemaEvolution` class               |

---

## ITEM-9 — Tighten gitleaks allowlist to file-level patterns

**Type:** Security  
**Priority:** Medium  
**Effort:** XS  
**Depends on:** none (builds on Ex8 gitleaks setup)

### User Story

> As a security-conscious maintainer, I want the gitleaks allowlist to target specific files rather than an entire directory so that any new file added under `samples/buggy-code/` is scanned unless it is explicitly allowed.

### Problem observed

During Ex8 (Walk), `.gitleaks.toml` allowlists the entire `samples/buggy-code` directory tree. If a learner creates a new file `samples/buggy-code-v2/real_credentials.py` the name would not match `samples/buggy-code` and would be scanned correctly — but a file at `samples/buggy-code/new_module.py` with an accidental real key would be silently skipped.

### Acceptance Criteria

- [ ] `.gitleaks.toml` `[allowlist]` `paths` is changed from `'''samples/buggy-code'''` to explicit file patterns targeting only the two known files:
  - `'''samples/buggy-code/python/payment_processor\.py'''`
  - `'''samples/buggy-code/js/paymentProcessor\.js'''`
- [ ] Inline comment explains why each path is allowlisted.
- [ ] `ai-track-docs/security-notes.md` Finding #6 updated to reference file-level allowlist.
- [ ] CI gitleaks job passes on the branch (the two synthetic keys are still suppressed).

### Code pointers

| File                                                   | Lines                           | Notes                                           |
| ------------------------------------------------------ | ------------------------------- | ----------------------------------------------- |
| [`.gitleaks.toml`](../.gitleaks.toml)                  | `[allowlist] paths`             | Replace directory glob with 2 file-path regexes |
| [`ai-track-docs/security-notes.md`](security-notes.md) | Finding #6, allowlist paragraph | Update description                              |

---

## ITEM-10 — Make CI soft-gate threshold configurable via `pyproject.toml`

**Type:** Toolchain  
**Priority:** Low  
**Effort:** S  
**Depends on:** Ex10 CI soft-gate (already merged)

### User Story

> As a maintainer, I want the soft-gate coverage threshold to be defined in `pyproject.toml` rather than hardcoded in the CI YAML so that I can adjust it with a single-file change without editing the workflow.

### Problem observed

During Ex10 (Walk), `SOFT_THRESHOLD = 85` is hardcoded in both the CI inline script (`.github/workflows/python-tests.yml`) and the local simulation script (`scripts/cov_summary.py`). If the project matures and 85% becomes too low (or too high), two files need to change in sync.

### Acceptance Criteria

- [ ] A new key is added to `pyproject.toml`: `[tool.coverage.soft_gate]` `threshold = 85` (or equivalent under `[tool.book-app]`).
- [ ] `scripts/cov_summary.py` reads the threshold from `pyproject.toml` using `tomllib` (Python ≥ 3.11) or `tomli` (backport), falling back to `85` if the key is absent.
- [ ] The CI inline Python script is updated to the same read-from-TOML logic.
- [ ] `ai-track-docs/ci-baseline.md` threshold table updated to note the TOML key.
- [ ] All existing 32 tests continue to pass; `ruff check .` clean.

### Code pointers

| File                                                                           | Lines            | Notes                                                   |
| ------------------------------------------------------------------------------ | ---------------- | ------------------------------------------------------- |
| [`pyproject.toml`](../samples/book-app-project/pyproject.toml)                 | new section      | Add `[tool.coverage.soft_gate]` or `[tool.book-app.ci]` |
| [`scripts/cov_summary.py`](../samples/book-app-project/scripts/cov_summary.py) | `SOFT_THRESHOLD` | Replace literal with TOML read                          |
| [`.github/workflows/python-tests.yml`](../.github/workflows/python-tests.yml)  | soft-gate step   | Replace literal with TOML read                          |
| [`ai-track-docs/ci-baseline.md`](ci-baseline.md)                               | threshold table  | Add TOML key column                                     |

---

## How to track in Azure DevOps

1. Navigate to **Boards → Backlogs → Product Backlog**.
2. Create a new **Product Backlog Item** for each item above.
3. Set **Area Path** to `book-app/crawl` and **Iteration** to the current sprint.
4. Paste the Acceptance Criteria list into the PBI's **Acceptance Criteria** field.
5. Add a **Description** link pointing to this file: `ai-track-docs/backlog.md` in the repo.
6. Link the PBI to the relevant source files using **Development → Add link → Commit/Branch**.

If you are using GitHub Issues instead, run:

```bash
gh issue create --title "ITEM-1: Duplicate-title guard in add_book" \
  --body "$(sed -n '/## ITEM-1/,/## ITEM-2/p' ai-track-docs/backlog.md)"
```

Repeat for each item, adjusting the `sed` range.

---

## Run Track Epic — Reliability, Observability, and Input Hardening

**Epic scope:** Close gaps identified by run-track analysis (Ex12 backlog grooming session, 2026-03-23).  
**Analysis method:** Copilot chat review of `books.py`, `book_app.py`, `utils.py`, `resilience.py`, and `tests/test_books.py` against the OWASP Top 10, current test coverage gaps, and UX failure modes.  
**Baseline at epic creation:** 55 tests, books.py 94%, utils.py 100%, resilience.py 100%, TOTAL 96%, Python 3.13.2.  
**Tracker:** GitHub Issues disabled for this repo. Items tracked here. See header for DevOps import instructions.  
**Priority order:** ITEM-11 (safety) → ITEM-12 (observability) → ITEM-13 (data integrity) → ITEM-14 (coverage) → ITEM-15 (performance).

---

## ITEM-11 — Graceful `OSError` handling in `book_app.py` CLI entry point

**Type:** Reliability  
**Priority:** High  
**Effort:** XS  
**Good first task:** Yes — single-file change, no test infrastructure changes required

### User Story

> As a CLI user, when the disk is full or permissions are wrong, I want a clear error message instead of a Python traceback so that I understand what went wrong and how to recover.

### Problem observed

[`book_app.py`](../samples/book-app-project/book_app.py) calls `collection.add_book(...)`, `collection.mark_as_read(...)`, and `collection.remove_book(...)` without catching `OSError`. If `save_books()` exhausts its retries (see [`resilience.py`](../samples/book-app-project/resilience.py)), the raw `OSError` propagates to the top-level loop and the user sees a Python traceback. This is a poor UX and leaks internal paths in the error message.

### Acceptance Criteria

- [ ] The `add_book`, `mark_as_read`, and `remove_book` handler clauses in [`book_app.py`](../samples/book-app-project/book_app.py) catch `OSError` and print: `"Error: could not save your changes ({err}). Check disk space and permissions."`.
- [ ] The collection is not corrupted — the in-memory state may be ahead of disk but the existing data file remains intact (already guaranteed by the atomic write in `_write_json_atomic`).
- [ ] A new test `test_add_book_save_ioerror_prints_message` in `tests/test_books.py` (or a new `tests/test_book_app.py`) patches `BookCollection.save_books` to raise `OSError("disk full")` and asserts that `capsys.readouterr().out` contains `"Error: could not save"`.
- [ ] `ruff check .` clean (no bare `except` — must be `except OSError as err:`).

### Code pointers

| File                                                                     | Lines                                                      | Notes                                       |
| ------------------------------------------------------------------------ | ---------------------------------------------------------- | ------------------------------------------- |
| [`book_app.py`](../samples/book-app-project/book_app.py)                 | `add_book` / `mark_as_read` / `remove_book` handler blocks | Wrap in `try: ... except OSError as err:`   |
| [`tests/test_books.py`](../samples/book-app-project/tests/test_books.py) | new section                                                | `test_add_book_save_ioerror_prints_message` |

### Delegation / Patch Plan for ITEM-11

This is the **fully worked delegation plan** demonstrating how this item would be handed to an agent or new contributor.

#### Context handed to the agent

> **Repo:** `copilot-cli-for-beginners` · **Branch base:** `learn/run/rita-ex12-backlog-grooming`  
> **File:** `samples/book-app-project/book_app.py`  
> **Goal:** Catch `OSError` from `save_books` in the CLI entry point and print a user-friendly message.

#### Step-by-step patch

1. In `book_app.py` locate the `"1"` (add book) handler block. Wrap the `collection.add_book(...)` call:

   ```python
   try:
       collection.add_book(title, author, year)
       print(f'Book "{title}" added.')
   except OSError as err:
       print(f"Error: could not save your changes ({err}). Check disk space and permissions.")
   ```

2. Repeat the same `try/except OSError` pattern for the `"3"` (mark as read) and `"4"` (remove book) handler blocks. The `except` branch in each case prints the message above (adjusted to match the operation) and does NOT call `sys.exit` — the user returns to the menu.

3. Add a test: create a `BookCollection` with a monkeypatched `save_books` that raises `OSError("disk full")`. Call the `add_book` handler path directly (or use a helper that invokes the top-level loop with mocked `input`). Assert `capsys.readouterr().out` contains `"Error: could not save"`.

#### Acceptance gate

```bash
cd samples/book-app-project
ruff check .                           # expected: All checks passed!
pytest tests/ -q --tb=short            # expected: N passed, ≥ 96 %
```

#### Risk

- **Low** — additive `try/except` around existing call sites; atomic write already protects the data file.
- **Rollback:** `git revert <sha>` — reverts three `try/except` wrappers in `book_app.py` and one test.

---

## ITEM-12 — `list_books` observability: add timing + structured log record

**Type:** Observability  
**Priority:** High  
**Effort:** XS  
**Good first task:** Yes — mirrors the existing `_log` pattern, two source lines + one test

### User Story

> As an operator, I want every `list_books` call to emit `{"op":"list_books","status":"ok","elapsed_ms":...,"count":...}` so that I can track collection-size trends without querying the data file.

### Problem observed

[`books.py` → `BookCollection.list_books`](../samples/book-app-project/books.py) returns `self.books` with no timing or log record. Every other read/write operation (`load_books`, `add_book`, `mark_as_read`, `remove_book`, `save_books`) is instrumented. `list_books` is the only public method with zero observability. At 96% coverage the two missing lines in `list_books` are a known gap.

### Acceptance Criteria

- [ ] `list_books()` wraps its body with `t0 = time.monotonic()` and calls `_log("list_books", "ok", _elapsed_ms(t0), count=len(self.books))` before returning.
- [ ] Log record includes `op`, `status`, `elapsed_ms`, `count` — consistent with `load_books`.
- [ ] New test `test_list_books_emits_log` in `tests/test_books.py` uses the existing `log_records` fixture and asserts `op == "list_books"`, `status == "ok"`, `"count" in record`.
- [ ] `ai-track-docs/logging.md` operations table: add `list_books` row (`Always: ok + count`).
- [ ] Coverage does not drop; ruff clean.

### Code pointers

| File                                                                     | Lines               | Notes                              |
| ------------------------------------------------------------------------ | ------------------- | ---------------------------------- |
| [`books.py`](../samples/book-app-project/books.py)                       | `list_books` method | Add `t0`, `_log`, return unchanged |
| [`tests/test_books.py`](../samples/book-app-project/tests/test_books.py) | log section         | Add `test_list_books_emits_log`    |
| [`ai-track-docs/logging.md`](logging.md)                                 | ops table           | Add `list_books` row               |

---

## ITEM-13 — Duplicate-title guard in `add_book` (priority escalation from ITEM-1)

**Type:** Data integrity  
**Priority:** High  
**Effort:** S  
**Good first task:** Yes — one guard clause + one new log status + one test

### User Story

> As a reader, I want `add_book` to reject a title that already exists (case-insensitive) so that my collection never contains silent duplicates.

### Problem observed

ITEM-1 identified this gap at the crawl-track stage. It remains unimplemented. [`books.py` → `add_book`](../samples/book-app-project/books.py) calls `self.books.append(book)` unconditionally. The existing `find_book_by_title` method already provides the correct lookup — the guard is a one-liner.

### Acceptance Criteria

- [ ] `add_book(title, ...)` calls `self.find_book_by_title(title)` before appending. If a match is found, emit `_log("add_book", "duplicate", _elapsed_ms(t0), title=title)` and return `None`.
- [ ] `save_books()` is NOT called on duplicate — no disk write.
- [ ] Return type updated to `Book | None` with annotation.
- [ ] New test `test_add_book_duplicate` asserts: collection length unchanged, return value is `None`, log record has `status == "duplicate"`.
- [ ] All 55 existing tests pass. Ruff clean (ANN applied to `books.py`).

### Code pointers

| File                                                                     | Lines                 | Notes                                         |
| ------------------------------------------------------------------------ | --------------------- | --------------------------------------------- |
| [`books.py`](../samples/book-app-project/books.py)                       | `add_book` method     | Insert guard before `self.books.append(book)` |
| [`tests/test_books.py`](../samples/book-app-project/tests/test_books.py) | after `test_add_book` | Add `test_add_book_duplicate`                 |

---

## ITEM-14 — `utils.py` I/O function coverage: `print_menu`, `print_books`, `get_user_choice`

**Type:** Test quality  
**Priority:** Medium  
**Effort:** S  
**Good first task:** Yes — pytest `capsys` and `monkeypatch` patterns already used in the suite

### User Story

> As a maintainer, I want `print_menu`, `print_books`, and `get_user_choice` to have test coverage so that display regressions (e.g. wrong option numbers, missing labels) are caught automatically.

### Problem observed

ITEM-6 documented this gap at the walk-track stage. Still unimplemented. The three I/O functions in [`utils.py`](../samples/book-app-project/utils.py) are tested indirectly at best. `print_menu` and `print_books` write to stdout; `get_user_choice` reads from stdin. All are testable with `capsys` and `monkeypatch.setattr("builtins.input", ...)` — both are already used in the test suite.

### Acceptance Criteria

- [ ] `test_print_menu_contains_all_options` asserts the captured stdout contains `"1."`, `"2."`, `"3."`, `"4."`, `"5."`.
- [ ] `test_print_books_empty` asserts captured stdout contains `"No books"` when the list is empty.
- [ ] `test_print_books_nonempty` asserts at least one book title appears in captured stdout.
- [ ] `test_get_user_choice_returns_stripped` patches `builtins.input` and asserts `get_user_choice()` strips whitespace.
- [ ] `utils.py` coverage reaches ≥ 90% (currently 100% due to prior run-track improvements — confirm no regression).
- [ ] All 55 existing tests pass.

### Code pointers

| File                                                                     | Lines                                          | Notes                 |
| ------------------------------------------------------------------------ | ---------------------------------------------- | --------------------- |
| [`utils.py`](../samples/book-app-project/utils.py)                       | `print_menu`, `print_books`, `get_user_choice` | Targeted by new tests |
| [`tests/test_books.py`](../samples/book-app-project/tests/test_books.py) | new `# utils.py I/O functions` section         | 4 new tests           |

---

## ITEM-15 — `retry_with_backoff` configurable parameters via function signature

**Type:** Reliability / Testability  
**Priority:** Medium  
**Effort:** S  
**Good first task:** No — requires care with ruff ANN rules and existing retry tests

### User Story

> As a developer, I want to override `max_retries`, `base_delay`, and `backoff_factor` per call site so that I can tune retry behaviour for different operations without changing module-level constants.

### Problem observed

[`resilience.py` → `retry_with_backoff`](../samples/book-app-project/resilience.py) hard-codes `MAX_RETRIES = 3`, `BASE_DELAY = 0.1`, `BACKOFF_FACTOR = 2.0` as module-level constants. The only way to test a single-retry scenario is to monkeypatch the constant, which is fragile. Accepting these as optional keyword arguments with the current defaults makes the function self-documenting and eliminates monkeypatching in tests.

### Acceptance Criteria

- [ ] `retry_with_backoff(fn, *, exceptions=(OSError,), max_retries=3, base_delay=0.1, backoff_factor=2.0)` — existing call sites (`books.py`) need no change (defaults match current constants).
- [ ] Module-level constants `MAX_RETRIES`, `BASE_DELAY`, `BACKOFF_FACTOR` removed (or kept as defaults fed into the signature).
- [ ] Existing test `test_retry_logs_retry_attempt` still passes unchanged.
- [ ] New test `test_retry_custom_max_retries` calls `retry_with_backoff(fn, max_retries=1)` and asserts exactly one retry attempt is logged.
- [ ] ANN annotations correct: `int`, `float`, `type[Exception] | tuple[type[Exception], ...]`.
- [ ] `ruff check .` clean. All 55 existing tests pass.

### Code pointers

| File                                                                     | Lines                                | Notes                                                                            |
| ------------------------------------------------------------------------ | ------------------------------------ | -------------------------------------------------------------------------------- |
| [`resilience.py`](../samples/book-app-project/resilience.py)             | `retry_with_backoff` signature, loop | Add keyword params; remove/alias module constants                                |
| [`tests/test_books.py`](../samples/book-app-project/tests/test_books.py) | resilience section                   | Add `test_retry_custom_max_retries`; update existing if monkeypatching constants |

---

## Run track — prioritized summary

| ID      | Title                                    | Type           | Priority | Effort | Good first task                        |
| ------- | ---------------------------------------- | -------------- | -------- | ------ | -------------------------------------- |
| ITEM-11 | `book_app.py` graceful OSError handling  | Reliability    | **High** | XS     | ✅ Yes — includes full delegation plan |
| ITEM-12 | `list_books` structured log record       | Observability  | **High** | XS     | ✅ Yes                                 |
| ITEM-13 | Duplicate-title guard in `add_book`      | Data integrity | **High** | S      | ✅ Yes                                 |
| ITEM-14 | `utils.py` I/O function coverage         | Test quality   | Medium   | S      | ✅ Yes                                 |
| ITEM-15 | `retry_with_backoff` configurable params | Reliability    | Medium   | S      | ⚠️ Requires ANN care                   |

**Execution order recommendation:** ITEM-12 first (smallest, unblocks observability), then ITEM-13 (data integrity, uses existing `find_book_by_title`), then ITEM-11 (resilience layer), then ITEM-14 (coverage), then ITEM-15 (API change, most review-intensive).
