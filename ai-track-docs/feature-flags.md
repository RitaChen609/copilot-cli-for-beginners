# Feature Flags — `book-app-project`

Generated: 2026-03-20 (Walk Ex13)  
Last updated: 2026-03-23 (Run Ex13 — \_flag helper, BOOK_STRICT_YEAR)  
Scope: `samples/book-app-project/`

This document records all feature flags (environment-variable toggles) used in the
book-app-project, their lifecycle, and how to validate both ON and OFF states.

---

## Overview

| Flag               | Module     | Default       | ON value           | OFF value    | Since              |
| ------------------ | ---------- | ------------- | ------------------ | ------------ | ------------------ |
| `BOOK_EMOJI`       | `utils.py` | ON (emoji)    | unset or `1`       | `0`          | Crawl Ex (initial) |
| `BOOK_LOG_LEVEL`   | `books.py` | OFF (silent)  | `INFO`, `DEBUG`, … | unset        | Walk Ex9           |
| `BOOK_STRICT_YEAR` | `utils.py` | OFF (lenient) | `1`                | unset or `0` | Run Ex13           |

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

---

## Run Track — Flag Helper Pattern (Run Ex13)

The Run track introduces a **generic `_flag()` helper** in `utils.py` that replaces bespoke env-var reads throughout the module. All existing flags (`BOOK_EMOJI`) and new flags (`BOOK_STRICT_YEAR`) now share one resolution function with consistent semantics and telemetry.

### `_flag()` helper

```python
# utils.py
def _flag(name: str, *, default: bool = True) -> bool:
    raw = os.environ.get(name)
    if raw is None:
        result = default
    else:
        result = raw != "0"
    _flag_logger.debug(json.dumps({"op": "flag_eval", "flag": name, "value": result, "raw": raw}))
    return result
```

**Convention:** absent → `default`; `"0"` → `False`; any other value → `True`.

**Telemetry:** every evaluation emits a `DEBUG` record to `book_app.utils` logger. To see flag decisions:

```powershell
$env:BOOK_LOG_LEVEL = "DEBUG"; python book_app.py list
# stderr: {"op": "flag_eval", "flag": "BOOK_EMOJI", "value": true, "raw": null}
#         {"op": "flag_eval", "flag": "BOOK_EMOJI", "value": true, "raw": null}  (once per book in list)
```

---

## Flag: `BOOK_STRICT_YEAR`

### Purpose

Gates the **year-range validation** in `_validate_year()`. When ON, years outside `[1, current_year + 1]` are rejected (return `0`). Default is **OFF** to preserve backward compatibility: existing deployments that never set `BOOK_STRICT_YEAR` see no behaviour change.

### Implementation

```python
# utils.py
def _strict_year_enabled() -> bool:
    return _flag("BOOK_STRICT_YEAR", default=False)

def _validate_year(year_str: str) -> int:
    candidate = year_str[1:] if year_str.startswith("-") else year_str
    if not candidate.isdigit():
        return 0
    year = int(year_str)
    if _strict_year_enabled():
        max_year = datetime.date.today().year + 1
        if year < 1 or year > max_year:
            return 0
    return year
```

### Lifecycle

| Stage               | Description                                                                                                                                                                         |
| ------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Creation**        | Run Ex13 — gates stricter plausibility check behind a flag so no existing test or deployment is affected                                                                            |
| **Default state**   | **OFF** (`BOOK_STRICT_YEAR` unset) — `_validate_year("5000")` returns `5000` as before                                                                                              |
| **Enable (ON)**     | Set `BOOK_STRICT_YEAR=1`. `_validate_year("5000")` returns `0`; `_validate_year("-5")` returns `0`                                                                                  |
| **Disable (OFF)**   | Unset `BOOK_STRICT_YEAR` or set to `"0"`                                                                                                                                            |
| **When to promote** | When all deployments are satisfied with [1, current_year+1] as the permanent rule — remove the flag and the `if _strict_year_enabled():` branch, make the range check unconditional |
| **When to retire**  | If the strict validation is not adopted or causes user friction — delete `_strict_year_enabled()` and remove the `if` block                                                         |

### How to set / unset

```powershell
# ON — year 5000 rejected
$env:BOOK_STRICT_YEAR = "1"
python -c "from utils import _validate_year; print(_validate_year('5000'))"
# 0

# OFF (default) — year 5000 accepted
Remove-Item Env:BOOK_STRICT_YEAR
python -c "from utils import _validate_year; print(_validate_year('5000'))"
# 5000
```

```bash
# ON
BOOK_STRICT_YEAR=1 python -c "from utils import _validate_year; print(_validate_year('5000'))"
# 0

# OFF (default)
python -c "from utils import _validate_year; print(_validate_year('5000'))"
# 5000
```

### Before / after evidence (Run Ex13)

```
BEFORE (BOOK_STRICT_YEAR unset or 0):
  _validate_year('5000') → 5000   # out-of-range year silently accepted
  _validate_year('-5')   → 0      # negative string: isdigit() guard already catches this
  _validate_year('0')    → 0      # zero: isdigit() guard catches this

AFTER (BOOK_STRICT_YEAR=1):
  _validate_year('5000') → 0      # rejected by range guard [1, current_year+1]
  _validate_year('1965') → 1965   # valid historical year accepted
  _validate_year('1')    → 1      # boundary min accepted
```

### Test coverage

| Test                                                | Flag state              | What is verified                                  |
| --------------------------------------------------- | ----------------------- | ------------------------------------------------- |
| `test_flag_default_true_when_unset`                 | `TEST_FLAG_EX13` absent | `_flag(name, default=True)` returns `True`        |
| `test_flag_off_when_zero`                           | `TEST_FLAG_EX13=0`      | `_flag(name, default=True)` returns `False`       |
| `test_validate_year_strict_on_rejects_out_of_range` | `BOOK_STRICT_YEAR=1`    | years 5000, 0, -5 return 0; current year accepted |
| `test_validate_year_strict_off_accepts_any_integer` | `BOOK_STRICT_YEAR=0`    | year 5000 returns 5000 (backward compat)          |

### Rollback

To disable without touching code: `unset BOOK_STRICT_YEAR` (or set to `"0"`).

To remove from codebase entirely:

1. Delete `_strict_year_enabled()` from `utils.py`
2. Remove the `if _strict_year_enabled():` block from `_validate_year`
3. Remove `import datetime` if no longer used by other code
4. Delete the 4 `BOOK_STRICT_YEAR` tests from `test_books.py`

---

## Updated local validation — all three flags

```powershell
cd samples/book-app-project

# BOOK_EMOJI ON (default), BOOK_STRICT_YEAR OFF (default)
pytest tests/ -q --tb=short
# expected: 59 passed

# BOOK_EMOJI OFF, BOOK_STRICT_YEAR ON
$env:BOOK_EMOJI = "0"; $env:BOOK_STRICT_YEAR = "1"
pytest tests/ -q --tb=short
# expected: 59 passed
Remove-Item Env:BOOK_EMOJI; Remove-Item Env:BOOK_STRICT_YEAR
```
