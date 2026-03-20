# Feature Flags — `book-app-project`

Generated: 2026-03-20 (Walk Ex13)  
Scope: `samples/book-app-project/`

This document records all feature flags (environment-variable toggles) used in the
book-app-project, their lifecycle, and how to validate both ON and OFF states.

---

## Overview

| Flag             | Module     | Default      | ON value           | OFF value | Since              |
| ---------------- | ---------- | ------------ | ------------------ | --------- | ------------------ |
| `BOOK_EMOJI`     | `utils.py` | ON (emoji)   | unset or `1`       | `0`       | Crawl Ex (initial) |
| `BOOK_LOG_LEVEL` | `books.py` | OFF (silent) | `INFO`, `DEBUG`, … | unset     | Walk Ex9           |

---

## Flag: `BOOK_EMOJI`

### Purpose

Controls whether `print_books()` renders status labels as Unicode emoji or
plain ASCII text. This is a **display-only flag** — it has no effect on
data storage, search, or any other `BookCollection` method.

### Implementation

```python
# utils.py — lines 10-17
def _emoji_enabled() -> bool:
    return os.environ.get("BOOK_EMOJI", "1") != "0"

def _book_status_label(book) -> str:
    if _emoji_enabled():
        return "✅ Read" if book.read else "📖 Unread"
    return "[Read]" if book.read else "[Unread]"
```

`print_books()` calls `_book_status_label()` for every book, so the flag
affects every line of output.

### Lifecycle

| Stage                  | Description                                                                                                                                                                                                                                    |
| ---------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Creation**           | Added when emoji labels were introduced. The `os.environ.get("BOOK_EMOJI", "1")` default means existing deployments keep emoji ON with no action required.                                                                                     |
| **Default state**      | **ON** — `"1"` (emoji). Any deployment that does not set the variable gets emoji output.                                                                                                                                                       |
| **Enable (turn ON)**   | Unset `BOOK_EMOJI`, or set `BOOK_EMOJI=1`.                                                                                                                                                                                                     |
| **Disable (turn OFF)** | Set `BOOK_EMOJI=0`. Append-only terminals, log aggregators, or screen-readers that cannot render UTF-8 emoji benefit from this.                                                                                                                |
| **When to remove**     | When all deployment environments support emoji rendering, or when the entire `print_books` function is replaced by a richer UI layer. Remove `_emoji_enabled()`, `_book_status_label()`, fold the emoji strings directly into `print_books()`. |

### How to set / unset

**bash / macOS / Linux:**

```bash
# ON (default — same as unset)
BOOK_EMOJI=1 python book_app.py list
# or just: python book_app.py list

# OFF
BOOK_EMOJI=0 python book_app.py list
```

**PowerShell (Windows):**

```powershell
# ON (default — same as unset)
$env:BOOK_EMOJI = "1"; python book_app.py list
# or just: python book_app.py list

# OFF
$env:BOOK_EMOJI = "0"; python book_app.py list

# Unset when done
Remove-Item Env:BOOK_EMOJI
```

### ON vs OFF output comparison

```
# BOOK_EMOJI=1 (or unset) — emoji ON
Your Books:
1. Dune by Frank Herbert (1965) - 📖 Unread
2. 1984 by George Orwell (1949) - ✅ Read

# BOOK_EMOJI=0 — emoji OFF
Your Books:
1. Dune by Frank Herbert (1965) - [Unread]
2. 1984 by George Orwell (1949) - [Read]
```

### Test coverage

All tests live in `samples/book-app-project/tests/test_books.py`.

| Test                                       | Flag state               | What is verified                          |
| ------------------------------------------ | ------------------------ | ----------------------------------------- |
| `test_book_status_label`                   | OFF cleared (default ON) | `_book_status_label` returns emoji        |
| `test_book_status_label_emoji_off`         | `BOOK_EMOJI=0`           | `_book_status_label` returns plain text   |
| `test_book_status_label_emoji_explicit_on` | `BOOK_EMOJI=1`           | `_book_status_label` returns emoji        |
| `test_print_books_unread`                  | OFF cleared (default ON) | `print_books` outputs `📖 Unread`         |
| `test_print_books_read`                    | OFF cleared (default ON) | `print_books` outputs `✅ Read`           |
| `test_print_books_unread_emoji_off`        | `BOOK_EMOJI=0`           | `print_books` outputs `[Unread]`, no `📖` |
| `test_print_books_read_emoji_off`          | `BOOK_EMOJI=0`           | `print_books` outputs `[Read]`, no `✅`   |

All flag-sensitive tests explicitly control the flag via `monkeypatch.setenv` /
`monkeypatch.delenv`, so they are correct regardless of the ambient environment
value set by CI or the developer's shell.

### CI matrix (Walk Ex13)

`.github/workflows/python-tests.yml` includes a `book_emoji` matrix dimension
that runs the full test suite twice per Python version:

```yaml
strategy:
  matrix:
    python-version: ["3.10", "3.12"]
    book_emoji: ["1", "0"] # ON and OFF
```

The ambient `BOOK_EMOJI` environment variable is set on the test step via
`env: BOOK_EMOJI: ${{ matrix.book_emoji }}`. This gives 4 CI jobs:

| Job                    | Python | BOOK_EMOJI |
| ---------------------- | ------ | ---------- |
| pytest (3.10, emoji=1) | 3.10   | ON         |
| pytest (3.10, emoji=0) | 3.10   | OFF        |
| pytest (3.12, emoji=1) | 3.12   | ON         |
| pytest (3.12, emoji=0) | 3.12   | OFF        |

All 4 jobs are expected to pass: tests use `monkeypatch` to own their flag
state, so the ambient matrix value cannot cause false failures.

---

## Flag: `BOOK_LOG_LEVEL`

### Purpose

Activates structured JSON logging from `BookCollection` operations without
requiring any code change. The logger is a `NullHandler` sink by default;
setting this flag attaches a `StreamHandler` at the requested level.

### Implementation

```python
# books.py — lines 22-31
_env_level = os.environ.get("BOOK_LOG_LEVEL", "").upper()
if _env_level:
    _handler = logging.StreamHandler()
    _handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(_handler)
    logger.setLevel(getattr(logging, _env_level, logging.INFO))
```

### Lifecycle

| Stage              | Description                                                                                                                                                         |
| ------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Creation**       | Added in Walk Ex9 to allow log activation without code changes.                                                                                                     |
| **Default state**  | **OFF** — `NullHandler`; no output. This is the correct Python library default (avoids log noise in applications that do not configure logging).                    |
| **Enable**         | Set `BOOK_LOG_LEVEL=INFO` (or `DEBUG`, `WARNING`, …).                                                                                                               |
| **Disable**        | Unset `BOOK_LOG_LEVEL` (or restart the process without it).                                                                                                         |
| **When to remove** | When the application is refactored to configure logging centrally (e.g. via `logging.config.dictConfig`), or when a log-management framework absorbs handler setup. |

### How to set / unset

**bash:**

```bash
BOOK_LOG_LEVEL=INFO python book_app.py add
```

**PowerShell:**

```powershell
$env:BOOK_LOG_LEVEL = "INFO"; python book_app.py add
Remove-Item Env:BOOK_LOG_LEVEL  # unset when done
```

### Test coverage

See `tests/test_books.py` — the `log_records` fixture captures records
regardless of `BOOK_LOG_LEVEL` (it attaches its own handler + sets level
directly, making flag state irrelevant for unit tests).

---

## Local validation — both modes

Run the test suite locally with each flag state to confirm all 34 tests pass:

```bash
cd samples/book-app-project

# BOOK_EMOJI ON (default)
BOOK_EMOJI=1 pytest tests/ -q --tb=short
# expected: 34 passed

# BOOK_EMOJI OFF
BOOK_EMOJI=0 pytest tests/ -q --tb=short
# expected: 34 passed
```

**PowerShell equivalent:**

```powershell
$env:BOOK_EMOJI = "1"; pytest tests/ -q --tb=short  # 34 passed
$env:BOOK_EMOJI = "0"; pytest tests/ -q --tb=short  # 34 passed
Remove-Item Env:BOOK_EMOJI
```

See the PR description for captured output of both runs.

---

## Rollback

All flag logic is additive — removing a flag requires only deleting the env
var from the deployment environment. No database migration or data-file
change is required.

To remove `BOOK_EMOJI` entirely from the codebase:

1. Delete `_emoji_enabled()` from `utils.py`
2. Inline `"✅ Read" if book.read else "📖 Unread"` into `_book_status_label` (or fold into `print_books`)
3. Delete the 4 emoji-related tests (keep `test_print_books_unread`, `test_print_books_read`)
4. Remove `book_emoji` matrix dimension from `.github/workflows/python-tests.yml`
