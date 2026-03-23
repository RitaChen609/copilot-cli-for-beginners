"""Display helpers for the Book Collection CLI.

All functions in this module are pure I/O (print / input) with no side effects
on the book data. They can be replaced or extended without touching business
logic in books.py.
"""
import os


def _emoji_enabled() -> bool:
    """Return True when emoji display is enabled (default).

    Set the environment variable BOOK_EMOJI=0 to disable emoji in status labels.
    Any other value (or absent) leaves emoji on.
    """
    return os.environ.get("BOOK_EMOJI", "1") != "0"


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

    Args:
        year_str: Raw string from user input.

    Returns:
        Parsed year as int, or 0 on invalid input.
    """
    candidate = year_str[1:] if year_str.startswith("-") else year_str
    return int(year_str) if candidate.isdigit() else 0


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


def _book_status_label(book) -> str:
    """Return the status label for a book.

    Returns emoji labels ('✅ Read' / '📖 Unread') when BOOK_EMOJI is enabled
    (the default), or plain-text labels ('[Read]' / '[Unread]') when
    BOOK_EMOJI=0 is set in the environment.
    Private helper used by print_books(); controlled by _emoji_enabled().
    """
    if _emoji_enabled():
        return "✅ Read" if book.read else "📖 Unread"
    return "[Read]" if book.read else "[Unread]"


def print_books(books):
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
