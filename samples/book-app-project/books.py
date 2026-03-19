import json
import logging
import time
from dataclasses import dataclass, asdict
from typing import List, Optional

DATA_FILE = "data.json"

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


def _log(op: str, status: str, elapsed_ms: float, **extra) -> None:
    """Emit one structured INFO record with standard fields."""
    logger.info(
        json.dumps({"op": op, "status": status, "elapsed_ms": round(elapsed_ms, 3), **extra})
    )


@dataclass
class Book:
    title: str
    author: str
    year: int
    read: bool = False


class BookCollection:
    def __init__(self):
        self.books: List[Book] = []
        self.load_books()

    def load_books(self):
        """Load books from the JSON file if it exists."""
        try:
            with open(DATA_FILE, "r") as f:
                data = json.load(f)
                self.books = [Book(**b) for b in data]
        except FileNotFoundError:
            self.books = []
        except json.JSONDecodeError:
            print("Warning: data.json is corrupted. Starting with empty collection.")
            self.books = []

    def save_books(self):
        """Save the current book collection to JSON."""
        with open(DATA_FILE, "w") as f:
            json.dump([asdict(b) for b in self.books], f, indent=2)

    def add_book(self, title: str, author: str, year: int) -> Book:
        t0 = time.monotonic()
        book = Book(title=title, author=author, year=year)
        self.books.append(book)
        self.save_books()
        _log("add_book", "ok", (time.monotonic() - t0) * 1000, title=title)
        return book

    def list_books(self) -> List[Book]:
        return self.books

    def find_book_by_title(self, title: str) -> Optional[Book]:
        for book in self.books:
            if book.title.lower() == title.lower():
                return book
        return None

    def mark_as_read(self, title: str) -> bool:
        t0 = time.monotonic()
        book = self.find_book_by_title(title)
        if book:
            book.read = True
            self.save_books()
            _log("mark_as_read", "ok", (time.monotonic() - t0) * 1000, title=title)
            return True
        _log("mark_as_read", "not_found", (time.monotonic() - t0) * 1000, title=title)
        return False

    def remove_book(self, title: str) -> bool:
        """Remove a book by title."""
        t0 = time.monotonic()
        book = self.find_book_by_title(title)
        if book:
            self.books.remove(book)
            self.save_books()
            _log("remove_book", "ok", (time.monotonic() - t0) * 1000, title=title)
            return True
        _log("remove_book", "not_found", (time.monotonic() - t0) * 1000, title=title)
        return False

    def find_by_author(self, author: str) -> List[Book]:
        """Find all books by a given author."""
        return [b for b in self.books if b.author.lower() == author.lower()]
