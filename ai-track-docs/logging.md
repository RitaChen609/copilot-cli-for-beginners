# Structured Logging — `book_app.books`

## Log format

Each log record is a single-line JSON object on `stderr` (when enabled). All records share these fields:

| Field        | Type   | Description                                               |
| ------------ | ------ | --------------------------------------------------------- |
| `op`         | string | Operation name: `add_book`, `remove_book`, `mark_as_read` |
| `status`     | string | `ok` — succeeded; `not_found` — title not in collection   |
| `elapsed_ms` | float  | Wall-clock duration of the operation in milliseconds      |
| `title`      | string | Book title that was operated on                           |

Example record:

```json
{"op": "add_book", "status": "ok", "elapsed_ms": 1.243, "title": "Dune"}
{"op": "remove_book", "status": "not_found", "elapsed_ms": 0.031, "title": "Ghost Title"}
```

---

## Logger name

```
book_app.books
```

Logging is **off by default** — the module registers only a `NullHandler`. This is the correct library pattern: calling code decides whether and where logs go.

---

## How to enable logs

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

| Operation            | Log conditions                                            |
| -------------------- | --------------------------------------------------------- |
| `add_book`           | Always logs `status=ok`                                   |
| `remove_book`        | Logs `status=ok` when found; `status=not_found` otherwise |
| `mark_as_read`       | Logs `status=ok` when found; `status=not_found` otherwise |
| `list_books`         | Not logged — read-only, no side effects                   |
| `find_book_by_title` | Not logged — internal helper                              |
| `find_by_author`     | Not logged — read-only query                              |

---

## Tests

Log emission is verified in `tests/test_books.py` using an in-process `_Collector` handler (no file I/O, no side effects):

```bash
cd samples/book-app-project
pytest tests/test_books.py -v -k "log"
```

Expected:

```
test_add_book_emits_log              PASSED
test_remove_book_ok_emits_log        PASSED
test_remove_book_not_found_emits_log PASSED
test_mark_as_read_not_found_emits_log PASSED
```
