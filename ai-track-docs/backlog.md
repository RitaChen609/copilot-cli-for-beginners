# Backlog — `book-app-project`

Generated: 2026-03-19  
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

| File | Lines | Notes |
|------|-------|-------|
| [`books.py`](../samples/book-app-project/books.py) | `add_book` method | Insert guard before `self.books.append(book)` |
| [`tests/test_books.py`](../samples/book-app-project/tests/test_books.py) | after `test_add_book` | Add `test_add_book_duplicate` |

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

| File | Lines | Notes |
|------|-------|-------|
| [`books.py`](../samples/book-app-project/books.py) | `find_by_author` | Change `==` to `in` (substring) |
| [`utils.py`](../samples/book-app-project/utils.py) | `print_menu`, `get_user_choice` | Add option 6 |
| [`book_app.py`](../samples/book-app-project/book_app.py) | main loop | Handle choice `"6"` |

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

| File | Lines | Notes |
|------|-------|-------|
| [`utils.py`](../samples/book-app-project/utils.py) | `_validate_year` | Add range check after successful `int()` parse |
| [`utils.py`](../samples/book-app-project/utils.py) | `get_book_details` | Update error message to include valid range |
| [`tests/test_books.py`](../samples/book-app-project/tests/test_books.py) | `_validate_year` section | Add 4 boundary tests |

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

| File | Lines | Notes |
|------|-------|-------|
| [`books.py`](../samples/book-app-project/books.py) | top of file | Add `configure_file_logging` function |
| [`book_app.py`](../samples/book-app-project/book_app.py) | `main()` entry | Conditionally call `configure_file_logging` |
| [`.gitignore`](../.gitignore) | — | Add `logs/` |
| [`ai-track-docs/logging.md`](logging.md) | Enable options table | Add File option row |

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

| File | Lines | Notes |
|------|-------|-------|
| [`books.py`](../samples/book-app-project/books.py) | after `find_by_author` | Add `export_csv` method |
| [`utils.py`](../samples/book-app-project/utils.py) | `print_menu`, `get_user_choice` | Add option 7 |
| [`book_app.py`](../samples/book-app-project/book_app.py) | main loop | Handle choice `"7"` |
| [`tests/test_books.py`](../samples/book-app-project/tests/test_books.py) | new section | 2 CSV round-trip tests |

---

## Summary Table

| ID | Title | Type | Priority | Effort | Risk |
|----|-------|------|----------|--------|------|
| ITEM-1 | Duplicate-title guard in `add_book` | Feature | High | S | Low — additive guard, no schema change |
| ITEM-2 | Search by author with partial-match | Feature | Medium | S | Low — changes `==` to `in`, fully tested |
| ITEM-3 | Year-range validation in `_validate_year` | Improvement | Medium | XS | Low — tightens existing helper, backward-compat return type |
| ITEM-4 | Persist log output to rotating file | Observability | Low | M | Low — additive; off by default via env var |
| ITEM-5 | Export collection to CSV | Feature | Low | M | Low — stdlib only, new method, no existing logic touched |

All five items are **additive** — none require changing existing data structures or breaking the current 16-test baseline.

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
