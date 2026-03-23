# Ops Runbook — Book Collection App

`Last updated: 2026-03-23 (Run Ex15 — resilience helper applied to load_books; deadline guard added)`

---

## 1. Resilience Pattern Overview

The app wraps all I/O-bound operations (file reads and writes) in
`retry_with_backoff()` from `resilience.py`. This helper:

- Retries the operation up to `MAX_RETRIES` times after a transient failure
- Waits between attempts using exponential backoff (`BASE_DELAY × BACKOFF_FACTOR^attempt`)
- Raises `TimeoutError` if the wall-clock budget (`deadline_s`) would be exceeded
- Emits a structured WARNING log record on each retry (see §4 Log Signals)

**Protected call paths (as of Ex15):**

| Operation      | File       | Exceptions retried                   | Deadline                  |
| -------------- | ---------- | ------------------------------------ | ------------------------- |
| `load_books()` | `books.py` | `PermissionError`, `BlockingIOError` | `LOAD_DEADLINE_S = 5.0 s` |
| `save_books()` | `books.py` | `OSError` (all subtypes)             | none (no deadline)        |

---

## 2. Tuning Parameters

All constants are defined at module level and can be overridden per call-site or
via the `monkeypatch` test seam (`_SLEEP`, `_MONOTONIC`).

### `resilience.py`

| Constant         | Default | Description                                       |
| ---------------- | ------- | ------------------------------------------------- |
| `MAX_RETRIES`    | `3`     | Retry attempts after first failure (0 = no retry) |
| `BASE_DELAY`     | `0.1`   | Seconds before the first retry                    |
| `BACKOFF_FACTOR` | `2.0`   | Delay multiplier applied each retry               |

Default backoff sequence: `0.1 s → 0.2 s → 0.4 s` (total wait ≤ 0.7 s for 3 retries)

### `books.py`

| Constant          | Default | Description                                     |
| ----------------- | ------- | ----------------------------------------------- |
| `LOAD_DEADLINE_S` | `5.0`   | Wall-clock budget for `load_books()` retry loop |

### Tuning for your environment

```python
# Slow network-mounted volume: increase retries and delays
from resilience import retry_with_backoff
retry_with_backoff(fn, max_retries=5, base_delay=0.5, backoff_factor=2.0)

# Tight SLA: reduce deadline
from books import LOAD_DEADLINE_S  # reference; pass overridden value at call-site
retry_with_backoff(fn, deadline_s=1.0)
```

---

## 3. Failure Modes and Outcomes

### `load_books()` failures

| Failure                                               | Behaviour                                      | Log status         |
| ----------------------------------------------------- | ---------------------------------------------- | ------------------ |
| File absent (`FileNotFoundError`)                     | Empty collection — normal first-run state      | `file_not_found`   |
| Transient lock (`PermissionError`, `BlockingIOError`) | Retried up to 3×; success if lock clears       | `ok` (on recovery) |
| Lock persists (retries exhausted)                     | Empty collection; `Warning:` printed to stdout | `io_error`         |
| Deadline exceeded (`TimeoutError`)                    | Empty collection; `Warning:` printed to stdout | `timeout`          |
| Corrupt JSON (`JSONDecodeError`)                      | Empty collection; `Warning:` printed to stdout | `corrupt`          |
| Unknown field (`TypeError`)                           | Empty collection; `Warning:` printed to stdout | `corrupt`          |

### `save_books()` failures

| Failure                                   | Behaviour                                                    | Log status |
| ----------------------------------------- | ------------------------------------------------------------ | ---------- |
| Transient write error (`OSError`)         | Retried up to 3×; data file left intact until write succeeds | `ok`       |
| Permanent write error (retries exhausted) | `OSError` propagated to caller; original file intact         | `error`    |

---

## 4. Log Signals

Enable structured logging via the `BOOK_LOG_LEVEL` environment variable:

```powershell
# Windows PowerShell
$env:BOOK_LOG_LEVEL="WARNING"  # sees retry events only
$env:BOOK_LOG_LEVEL="INFO"     # sees all operations
```

### Key log records to watch

**Retry warning** — emitted by `book_app.resilience` on each retry attempt:

```json
{
  "op": "retry",
  "attempt": 1,
  "max_retries": 3,
  "delay_s": 0.1,
  "exc": "PermissionError"
}
```

**Load failure** — emitted by `book_app.books` after all retries exhausted:

```json
{"op": "load_books", "status": "io_error", "elapsed_ms": 750.4}
{"op": "load_books", "status": "timeout",  "elapsed_ms": 5010.2}
```

**Save failure** — emitted by `book_app.books` after all retries exhausted:

```json
{ "op": "save_books", "status": "error", "elapsed_ms": 720.1 }
```

### Alert thresholds (suggested)

| Signal                                                | Suggested action                                                                                      |
| ----------------------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| `status=io_error` or `status=timeout` on `load_books` | Check disk / antivirus / file permissions; app started with empty state — data may be lost if ignored |
| `status=error` on `save_books`                        | Data write failed; book added to in-memory collection only — **data will be lost on restart**         |
| Repeated `op=retry` (`attempt` > 1)                   | Investigate file-lock contention on `data.json`                                                       |

---

## 5. Escalation Steps

### Scenario A: App starts with empty collection (unexpected)

1. Check stdout/stderr for `Warning: data.json could not be read...`
2. Enable WARNING-level logging (`$env:BOOK_LOG_LEVEL="WARNING"`) and restart
3. Look for `op=retry` or `op=load_books status=io_error` records
4. Check if `data.json` is locked (Windows: `Handle.exe data.json`; Unix: `lsof data.json`)
5. Check file permissions: `icacls data.json` (Windows) or `ls -la data.json` (Unix)
6. If the file is intact but locked by antivirus/backup, add an exclusion for `data.json`
7. If the file is corrupt: restore from backup or run `python -c "import json; json.load(open('data.json'))"` to diagnose

### Scenario B: `save_books` write error (OSError propagated)

1. The app raised `OSError` — the CLI printed the Python traceback
2. Check that `data.json.tmp` does not exist (it is cleaned up on failure; if present, delete it)
3. Check disk space: `Get-PSDrive C` (Windows) or `df -h` (Unix)
4. Check file permissions on the directory containing `data.json`
5. Retry the operation manually after resolving the root cause — `data.json` is intact

### Scenario C: `TimeoutError` on load (deadline exceeded)

1. `LOAD_DEADLINE_S=5.0` means the file was locked for > 5 s
2. This is unusual; investigate long-running backup or antivirus scan on `data.json`
3. If this is expected in your environment, increase `LOAD_DEADLINE_S` at the `retry_with_backoff` call-site in `books.py`

---

## 6. Rollback

### Remove load retry (revert to direct open)

```python
# In books.py load_books() — replace:
data = retry_with_backoff(
    lambda: _read_json_from_disk(DATA_FILE),
    exceptions=(PermissionError, BlockingIOError),
    deadline_s=LOAD_DEADLINE_S,
)
# With:
with open(DATA_FILE) as f:
    data = json.load(f)
# And remove the TimeoutError / PermissionError except blocks.
```

### Remove deadline guard from retry_with_backoff

Remove the `deadline_s` parameter and all references to `_MONOTONIC`
from `resilience.py`. Remove `_MONOTONIC` from test seam docs.

### Remove the whole retry pattern

1. Remove `retry_with_backoff()` calls from `load_books()` and `save_books()`
2. Restore direct I/O in both methods
3. Delete `resilience.py` when no callers remain
4. Remove `from resilience import retry_with_backoff` from `books.py`

No data-file or schema changes are required for any rollback path.

---

## 7. Local Validation

```bash
cd samples/book-app-project
pytest tests/ -q --cov        # 65 tests, 96% coverage
ruff check .                  # All checks passed!
python scripts/fix-static.py  # All checks passed!
```
