import contextlib
import json
import logging
import os
import time
from dataclasses import dataclass

from resilience import retry_with_backoff

DATA_FILE = "data.json"

# Wall-clock deadline for load_books() retries.  If repeated PermissionErrors
# (e.g. Windows file-lock) exhaust this budget, load_books() starts with an
# empty collection rather than blocking indefinitely.  Tune or override at
# call-site; see ai-track-docs/ops-runbook.md for guidance.
LOAD_DEADLINE_S: float = 5.0

# ---------------------------------------------------------------------------
# Structured logger
# Each log record emitted by this module carries consistent fields:
#   op          — the operation name  (e.g. "add_book")
#   status      — "ok" or "not_found"
#   elapsed_ms  — wall-clock duration of the operation in milliseconds
#
# Logging is OFF by default (NullHandler). To enable, configure from the
# calling application or set the BOOK_LOG_LEVEL env var (see docs/logging.md).
# ---------------------------------------------------------------------------
logger = logging.getLogger("book_app.books")
logger.addHandler(logging.NullHandler())

# Honour BOOK_LOG_LEVEL so the logger can be activated without code changes.
# Example (PowerShell):  $env:BOOK_LOG_LEVEL="INFO"; python book_app.py list
# Example (bash/macOS):  BOOK_LOG_LEVEL=INFO python book_app.py list
_env_level = os.environ.get("BOOK_LOG_LEVEL", "").upper()
if _env_level:
    _handler = logging.StreamHandler()
    _handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(_handler)
    logger.setLevel(getattr(logging, _env_level, logging.INFO))


def _elapsed_ms(t0: float) -> float:
    """Return wall-clock milliseconds elapsed since *t0* (from time.monotonic())."""
    return (time.monotonic() - t0) * 1000


def _log(op: str, status: str, elapsed_ms: float, **extra: object) -> None:
    """Emit one structured INFO record with standard fields."""
    payload = {"op": op, "status": status, "elapsed_ms": round(elapsed_ms, 3), **extra}
    logger.info(json.dumps(payload))


@dataclass
class Book:
    title: str
    author: str
    year: int
    read: bool = False


def _read_json_from_disk(path: str) -> list[dict]:
    """Read and parse JSON records from *path*.

    Raises OSError (including PermissionError) on I/O failure and
    json.JSONDecodeError on malformed content.  FileNotFoundError is an
    OSError subclass but is NOT in the retry set for load_books() — a
    missing file is a valid initial state, not a transient failure.
    """
    with open(path) as f:
        return json.load(f)


def _write_json_atomic(path: str, records: list[dict]) -> None:
    """Write *records* as JSON to *path* using an atomic temp-file rename.

    Writes to ``path + '.tmp'`` first, then renames it over *path* via
    ``os.replace()``.  On any OSError the .tmp file is removed (if it was
    created) and the error is re-raised, leaving the original *path* intact.
    Intended to be called inside ``retry_with_backoff()``.
    """
    tmp = path + ".tmp"
    try:
        with open(tmp, "w") as f:
            json.dump(records, f, indent=2)
        os.replace(tmp, path)
    except OSError:
        with contextlib.suppress(FileNotFoundError):
            os.remove(tmp)
        raise


class BookCollection:
    def __init__(self) -> None:
        self.books: list[Book] = []
        self.load_books()

    def load_books(self) -> None:
        """Load books from the JSON file if it exists.

        The file read is wrapped in retry_with_backoff() so transient
        PermissionErrors (e.g. Windows file-lock contention) are retried with
        exponential backoff.  FileNotFoundError is NOT retried — an absent file
        is a valid initial state (empty collection).  A LOAD_DEADLINE_S guard
        prevents the retry loop from blocking indefinitely.

        Failure modes and their outcomes:
          FileNotFoundError → empty collection (normal first-run state)
          PermissionError / BlockingIOError (transient) → retried up to
              MAX_RETRIES times; on exhaustion → empty collection + warning
          TimeoutError (deadline exceeded) → empty collection + warning
          json.JSONDecodeError → empty collection + warning (corrupt file)
          TypeError (unknown fields) → empty collection + warning
        """
        t0 = time.monotonic()
        try:
            data = retry_with_backoff(
                lambda: _read_json_from_disk(DATA_FILE),
                exceptions=(PermissionError, BlockingIOError),
                deadline_s=LOAD_DEADLINE_S,
            )
            self.books = [Book(**b) for b in data]
            _log("load_books", "ok", _elapsed_ms(t0), count=len(self.books))
        except FileNotFoundError:
            self.books = []
            _log("load_books", "file_not_found", _elapsed_ms(t0))
        except TimeoutError:
            print("Warning: data.json could not be read within the time limit. Starting with empty collection.")
            self.books = []
            _log("load_books", "timeout", _elapsed_ms(t0))
        except (PermissionError, BlockingIOError):
            print("Warning: data.json could not be read after retries. Starting with empty collection.")
            self.books = []
            _log("load_books", "io_error", _elapsed_ms(t0))
        except json.JSONDecodeError:
            print("Warning: data.json is corrupted. Starting with empty collection.")
            self.books = []
            _log("load_books", "corrupt", _elapsed_ms(t0))
        except TypeError:
            # Raised by Book(**b) when data.json contains an unrecognised field
            # (e.g. a forward-compat record written by a newer version of the app,
            # or a hand-edited / malformed file).  Treat the same as corrupt.
            print("Warning: data.json has unrecognised fields. Starting with empty collection.")
            self.books = []
            _log("load_books", "corrupt", _elapsed_ms(t0))

    def save_books(self) -> None:
        """Save the current book collection to JSON using an atomic temp-file write.

        The write is wrapped in retry_with_backoff() so transient OSErrors
        (e.g. file-lock contention on Windows) are retried with exponential
        backoff before propagating.  See resilience.py for tuning parameters
        (MAX_RETRIES=3, BASE_DELAY=0.1 s, BACKOFF_FACTOR=2.0).

        Writes to DATA_FILE + '.tmp' first, then renames it over DATA_FILE via
        os.replace().  This ensures the existing file is never truncated before
        the write succeeds — protecting against data loss if the process is
        killed or an OSError is raised mid-write.

        Raises:
            OSError: propagated from the underlying write or rename after all
                retries are exhausted; the original DATA_FILE is left intact
                and the .tmp file is removed.
        """
        records = [{"title": b.title, "author": b.author, "year": b.year, "read": b.read}
                   for b in self.books]
        t0 = time.monotonic()
        try:
            retry_with_backoff(lambda: _write_json_atomic(DATA_FILE, records))
        except OSError:
            _log("save_books", "error", _elapsed_ms(t0))
            raise
        _log("save_books", "ok", _elapsed_ms(t0), count=len(records))

    def add_book(self, title: str, author: str, year: int) -> Book:
        t0 = time.monotonic()
        book = Book(title=title, author=author, year=year)
        self.books.append(book)
        self.save_books()
        _log("add_book", "ok", _elapsed_ms(t0), title=title)
        return book

    def list_books(self) -> list[Book]:
        return self.books

    def find_book_by_title(self, title: str) -> Book | None:
        key = title.lower()  # pre-compute once; avoids N redundant .lower() calls
        return next((b for b in self.books if b.title.lower() == key), None)

    def mark_as_read(self, title: str) -> bool:
        t0 = time.monotonic()
        book = self.find_book_by_title(title)
        if book:
            book.read = True
            self.save_books()
            _log("mark_as_read", "ok", _elapsed_ms(t0), title=title)
            return True
        _log("mark_as_read", "not_found", _elapsed_ms(t0), title=title)
        return False

    def remove_book(self, title: str) -> bool:
        """Remove a book by title."""
        t0 = time.monotonic()
        book = self.find_book_by_title(title)
        if book:
            self.books.remove(book)
            self.save_books()
            _log("remove_book", "ok", _elapsed_ms(t0), title=title)
            return True
        _log("remove_book", "not_found", _elapsed_ms(t0), title=title)
        return False

    def find_books_by_author(self, author: str) -> list[Book]:
        """Find all books by a given author (case-insensitive)."""
        key = author.lower()  # pre-compute once; avoids N redundant .lower() calls
        return [b for b in self.books if b.author.lower() == key]
