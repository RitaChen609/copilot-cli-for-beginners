# Structured Logging — `book_app.books`

## Log format

Each log record is a single-line JSON object on `stderr` (when enabled). All records share these fields:

| Field        | Type   | Description                                                                                                            |
| ------------ | ------ | ---------------------------------------------------------------------------------------------------------------------- |
| `op`         | string | Operation name: `load_books`, `add_book`, `remove_book`, `mark_as_read`                                                |
| `status`     | string | `ok` — succeeded; `not_found` — title not in collection; `file_not_found` — data.json absent; `corrupt` — invalid JSON |
| `elapsed_ms` | float  | Wall-clock duration of the operation in milliseconds                                                                   |
| `title`      | string | Book title that was operated on (write operations only)                                                                |
| `count`      | int    | Number of books loaded (`load_books` only)                                                                             |

Example record:

```json
{"op": "load_books", "status": "ok", "elapsed_ms": 36.512, "count": 5}
{"op": "add_book", "status": "ok", "elapsed_ms": 1.243, "title": "Dune"}
{"op": "remove_book", "status": "not_found", "elapsed_ms": 0.031, "title": "Ghost Title"}
{"op": "load_books", "status": "file_not_found", "elapsed_ms": 0.045}
{"op": "load_books", "status": "corrupt", "elapsed_ms": 0.012}
```

---

## Logger name

```
book_app.books
```

Logging is **off by default** — the module registers only a `NullHandler`. This is the correct library pattern: calling code decides whether and where logs go.

---

## How to enable logs

### Option 0 — `BOOK_LOG_LEVEL` environment variable (no code change needed)

Set the `BOOK_LOG_LEVEL` env var before running the app. The module activates a `StreamHandler` to `stderr` at the specified level automatically.

```powershell
# Windows PowerShell
$env:BOOK_LOG_LEVEL="INFO"
python book_app.py list
# or inline for a single run:
$env:BOOK_LOG_LEVEL="INFO"; python book_app.py add
```

```bash
# macOS / Linux
BOOK_LOG_LEVEL=INFO python book_app.py list
```

Supported levels: `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`. Any unrecognised value defaults to `INFO`.

### Option 1 — from the CLI entry point (`book_app.py`)

Add these lines near the top of `book_app.py`, before importing `BookCollection`:

```python
import logging, sys

logging.basicConfig(
    stream=sys.stderr,
    level=logging.INFO,
    format="%(message)s",   # records are already JSON; skip extra wrapper
)
```

### Option 2 — one-liner with `python -c` (no code change to app files)

```bash
# Windows PowerShell
python -c "
import logging, sys
logging.basicConfig(stream=sys.stderr, level=logging.INFO, format='%(message)s')
from books import BookCollection
c = BookCollection()
c.add_book('Dune', 'Frank Herbert', 1965)
" 2>&1

# macOS / Linux (bash)
python -c "
import logging, sys
logging.basicConfig(stream=sys.stderr, level=logging.INFO, format='%(message)s')
from books import BookCollection
c = BookCollection()
c.add_book('Dune', 'Frank Herbert', 1965)
"
```

### Option 3 — targeted, in any script

```python
import logging, sys
log = logging.getLogger("book_app.books")
log.setLevel(logging.INFO)
log.addHandler(logging.StreamHandler(sys.stderr))
```

---

## How to view / filter logs

### Print all structured log lines

```bash
python book_app.py add "Dune" "Frank Herbert" 1965 2>&1 | grep '"op"'
```

### Pretty-print with `jq` (if installed)

```bash
python book_app.py add "1984" "George Orwell" 1949 2>&1 | jq .
```

### Filter to failures only

```bash
python book_app.py ... 2>&1 | python -c "
import sys, json
for line in sys.stdin:
    try:
        r = json.loads(line)
        if r.get('status') != 'ok':
            print(line, end='')
    except json.JSONDecodeError:
        pass
"
```

---

## Instrumented operations

| Operation              | Logged?                                                      |
| ---------------------- | ------------------------------------------------------------ |
| `load_books`           | Always: `ok` + count on success; `file_not_found`; `corrupt` |
| `add_book`             | Always logs `status=ok`                                      |
| `remove_book`          | `ok` when found; `not_found` otherwise                       |
| `mark_as_read`         | `ok` when found; `not_found` otherwise                       |
| `list_books`           | Not logged — read-only, no side effects                      |
| `find_book_by_title`   | Not logged — internal helper                                 |
| `find_books_by_author` | Not logged — read-only query                                 |

## Verification evidence (Walk Ex9)

Output captured on Windows (Python 3.13.2) with `BOOK_LOG_LEVEL=INFO`:

```
$env:BOOK_LOG_LEVEL="INFO"
python -c "
from books import BookCollection
c = BookCollection()
c.add_book('Dune', 'Frank Herbert', 1965)
c.mark_as_read('Dune')
c.remove_book('Dune')
"
```

```json
{"op": "load_books", "status": "ok", "elapsed_ms": 36.512, "count": 5}
{"op": "add_book", "status": "ok", "elapsed_ms": 2.514, "title": "Dune"}
{"op": "mark_as_read", "status": "ok", "elapsed_ms": 2.726, "title": "Dune"}
{"op": "remove_book", "status": "ok", "elapsed_ms": 1.694, "title": "Dune"}
```

Not-found path:

```json
{"op": "load_books", "status": "ok", "elapsed_ms": 26.957, "count": 5}
{"op": "mark_as_read", "status": "not_found", "elapsed_ms": 0.007, "title": "NoSuchBook"}
```

### Where to view logs in production / staging

| Environment                               | How                                                                                                                           |
| ----------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| **Local (one-shot)**                      | `BOOK_LOG_LEVEL=INFO python book_app.py <cmd>` — output goes to `stderr`                                                      |
| **Redirected file**                       | `python book_app.py list 2>>app.log`                                                                                          |
| **Docker**                                | Set `BOOK_LOG_LEVEL=INFO` in the container env; logs appear on `stderr` and are captured by the container runtime             |
| **Cloud (Azure App Service, AWS Lambda)** | Set the env var in the service configuration; the `stderr` stream is forwarded to the platform's log aggregator automatically |
| **Log aggregator (Splunk, Datadog, ELK)** | Parse each line as JSON; filter on `op`, `status`, or `elapsed_ms` fields                                                     |

---

## Tests

Log emission is verified in `tests/test_books.py` using an in-process `_Collector` handler (no file I/O, no side effects):

```bash
cd samples/book-app-project
pytest tests/ -v -k "log"
```

Expected:

```
test_add_book_emits_log                  PASSED
test_remove_book_ok_emits_log            PASSED
test_remove_book_not_found_emits_log     PASSED
test_mark_as_read_not_found_emits_log    PASSED
test_load_books_ok_emits_log             PASSED
test_load_books_file_not_found_emits_log PASSED
test_load_books_corrupt_emits_log        PASSED
```
