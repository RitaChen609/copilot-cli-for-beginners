"""Display helpers for the Book Collection CLI.

All functions in this module are pure I/O (print / input) with no side effects
on the book data. They can be replaced or extended without touching business
logic in books.py.
"""
import datetime
import logging
import os
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from books import Book

# ---------------------------------------------------------------------------
# Feature-flag telemetry logger
# Off by default (NullHandler); activated by BOOK_LOG_LEVEL=DEBUG.
# Consistent with the book_app.books and book_app.resilience loggers.
# ---------------------------------------------------------------------------
_flag_logger = logging.getLogger("book_app.utils")
_flag_logger.addHandler(logging.NullHandler())

_env_level = os.environ.get("BOOK_LOG_LEVEL", "").upper()
if _env_level:
    _handler = logging.StreamHandler()
    _handler.setFormatter(logging.Formatter("%(message)s"))
    _flag_logger.addHandler(_handler)
    _flag_logger.setLevel(getattr(logging, _env_level, logging.INFO))


def _flag(name: str, *, default: bool = True) -> bool:
    """Read a boolean feature flag from an environment variable.

    Convention:
      - env var absent        → returns ``default``
      - env var value == "0"  → returns ``False``
      - any other value       → returns ``True``

    Emits a DEBUG telemetry record to ``book_app.utils`` on every evaluation
    so flag state changes are visible when BOOK_LOG_LEVEL=DEBUG.

    Args:
        name:    Name of the environment variable (e.g. "BOOK_EMOJI").
        default: Value returned when the variable is not set.

    Returns:
        Resolved boolean flag state.
    """
    raw = os.environ.get(name)
    result = default if raw is None else raw != "0"
    import json as _json  # local import — only needed at DEBUG level
    _flag_logger.debug(_json.dumps({"op": "flag_eval", "flag": name, "value": result, "raw": raw}))
    return result


def _emoji_enabled() -> bool:
    """Return True when emoji display is enabled (default).

    Set the environment variable BOOK_EMOJI=0 to disable emoji in status labels.
    Any other value (or absent) leaves emoji on.
    Delegates to _flag() for consistent resolution and telemetry.
    """
    return _flag("BOOK_EMOJI", default=True)


def _strict_year_enabled() -> bool:
    """Return True when strict year-range validation is enabled.

    When ON (BOOK_STRICT_YEAR=1), _validate_year rejects years outside
    [1, current_year + 1] and returns 0 for out-of-range values.
    Default: OFF — the legacy behaviour (any positive integer accepted) is
    preserved so existing deployments are unaffected.
    """
    return _flag("BOOK_STRICT_YEAR", default=False)


def print_menu():
    """Print the numbered main-menu options to stdout."""
    print("\n📚 Book Collection App")
    print("1. Add a book")
    print("2. List books")
    print("3. Mark book as read")
    print("4. Remove a book")
    print("5. Exit")


def get_user_choice() -> str:
    """Prompt the user to pick a menu option and return the stripped input."""
    return input("Choose an option (1-5): ").strip()


def _validate_year(year_str: str) -> int:
    """Parse a publication year string into an integer.

    Returns the integer value when the input is a valid whole number.
    Returns 0 for any non-numeric or empty input — never raises.
    This is the single validation boundary for all user-supplied year values.

    When BOOK_STRICT_YEAR=1 is set, also returns 0 for years outside the
    range [1, current_year + 1].  The default behaviour (OFF) accepts any
    positive integer so existing deployments are unaffected.

    Args:
        year_str: Raw string from user input.

    Returns:
        Parsed year as int, or 0 on invalid input (or out-of-range when strict).
    """
    candidate = year_str[1:] if year_str.startswith("-") else year_str
    if not candidate.isdigit():
        return 0
    year = int(year_str)
    if _strict_year_enabled():
        max_year = datetime.date.today().year + 1
        if year < 1 or year > max_year:
            return 0
    return year


def get_book_details():
    """Interactively collect title, author, and year from the user.

    Returns:
        tuple[str, str, int]: (title, author, year); year defaults to 0 on
        invalid input.
    """
    title = input("Enter book title: ").strip()
    author = input("Enter author: ").strip()

    year_input = input("Enter publication year: ").strip()
    year = _validate_year(year_input)
    if year == 0 and year_input:
        print("Invalid year. Defaulting to 0.")

    return title, author, year


def _book_status_label(book: "Book") -> str:
    """Return the status label for a book.

    Returns emoji labels ('✅ Read' / '📖 Unread') when BOOK_EMOJI is enabled
    (the default), or plain-text labels ('[Read]' / '[Unread]') when
    BOOK_EMOJI=0 is set in the environment.
    Private helper used by print_books(); controlled by _emoji_enabled().
    """
    if _emoji_enabled():
        return "✅ Read" if book.read else "📖 Unread"
    return "[Read]" if book.read else "[Unread]"



def print_books(books: "list[Book]"):
    """Print a numbered list of books to stdout.

    Prints a 'no books' message when the list is empty. Each line is formatted
    as: '<n>. <title> by <author> (<year>) - <status>'.

    Args:
        books: Iterable of Book objects to display.
    """
    if not books:
        print("No books in your collection.")
        return

    print("\nYour Books:")
    for index, book in enumerate(books, start=1):
        print(f"{index}. {book.title} by {book.author} ({book.year}) - {_book_status_label(book)}")
