import json
import logging
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

import books
import resilience
from books import Book, BookCollection
from utils import (
    _book_status_label,
    _flag,
    _strict_year_enabled,
    _validate_year,
    get_book_details,
    get_user_choice,
    print_books,
    print_menu,
)


@pytest.fixture
def log_records():
    """Capture INFO records from the book_app.books logger."""
    log = logging.getLogger("book_app.books")
    records = []

    class _Collector(logging.Handler):
        def emit(self, record):
            records.append(record)

    collector = _Collector()
    log.addHandler(collector)
    log.setLevel(logging.INFO)
    yield records
    log.removeHandler(collector)
    log.setLevel(logging.WARNING)


@pytest.fixture(autouse=True)
def use_temp_data_file(tmp_path, monkeypatch):
    """Use a temporary data file for each test."""
    temp_file = tmp_path / "data.json"
    temp_file.write_text("[]")
    monkeypatch.setattr(books, "DATA_FILE", str(temp_file))


# ---------------------------------------------------------------------------
# books.BookCollection
# ---------------------------------------------------------------------------

def test_add_book():
    collection = BookCollection()
    initial_count = len(collection.books)
    collection.add_book("1984", "George Orwell", 1949)
    assert len(collection.books) == initial_count + 1
    book = collection.find_book_by_title("1984")
    assert book is not None
    assert book.author == "George Orwell"
    assert book.year == 1949
    assert book.read is False

def test_mark_book_as_read():
    collection = BookCollection()
    collection.add_book("Dune", "Frank Herbert", 1965)
    result = collection.mark_as_read("Dune")
    assert result is True
    book = collection.find_book_by_title("Dune")
    assert book.read is True

def test_mark_book_as_read_invalid():
    collection = BookCollection()
    result = collection.mark_as_read("Nonexistent Book")
    assert result is False

def test_remove_book():
    collection = BookCollection()
    collection.add_book("The Hobbit", "J.R.R. Tolkien", 1937)
    result = collection.remove_book("The Hobbit")
    assert result is True
    book = collection.find_book_by_title("The Hobbit")
    assert book is None

def test_remove_book_invalid():
    collection = BookCollection()
    result = collection.remove_book("Nonexistent Book")
    assert result is False


def test_find_books_by_author():
    """find_books_by_author returns all books matching the author, case-insensitive."""
    collection = BookCollection()
    collection.add_book("Dune", "Frank Herbert", 1965)
    collection.add_book("Dune Messiah", "Frank Herbert", 1969)
    collection.add_book("1984", "George Orwell", 1949)

    results = collection.find_books_by_author("frank herbert")
    assert len(results) == 2
    titles = {b.title for b in results}
    assert titles == {"Dune", "Dune Messiah"}


def test_find_books_by_author_no_match():
    """find_books_by_author returns an empty list when no books match."""
    collection = BookCollection()
    collection.add_book("1984", "George Orwell", 1949)
    assert collection.find_books_by_author("Unknown Author") == []


# ---------------------------------------------------------------------------
# utils.print_books
# ---------------------------------------------------------------------------

def test_print_books_empty(capsys):
    """Empty list prints the fallback message."""
    print_books([])
    captured = capsys.readouterr()
    assert "No books in your collection." in captured.out


def test_print_books_unread(monkeypatch, capsys):
    """Unread book displays the 📖 Unread label (BOOK_EMOJI default=ON)."""
    monkeypatch.delenv("BOOK_EMOJI", raising=False)  # Ex13: ensure default ON state
    book = Book(title="Dune", author="Frank Herbert", year=1965, read=False)
    print_books([book])
    captured = capsys.readouterr()
    assert "Dune" in captured.out
    assert "Frank Herbert" in captured.out
    assert "1965" in captured.out
    assert "📖 Unread" in captured.out


def test_print_books_read(monkeypatch, capsys):
    """Read book displays the ✅ Read label (BOOK_EMOJI default=ON)."""
    monkeypatch.delenv("BOOK_EMOJI", raising=False)  # Ex13: ensure default ON state
    book = Book(title="1984", author="George Orwell", year=1949, read=True)
    print_books([book])
    captured = capsys.readouterr()
    assert "1984" in captured.out
    assert "✅ Read" in captured.out


def test_print_books_unread_emoji_off(monkeypatch, capsys):
    """BOOK_EMOJI=0: print_books uses plain-text '[Unread]' label, no emoji."""
    monkeypatch.setenv("BOOK_EMOJI", "0")
    book = Book(title="Dune", author="Frank Herbert", year=1965, read=False)
    print_books([book])
    captured = capsys.readouterr()
    assert "Dune" in captured.out
    assert "[Unread]" in captured.out
    assert "\U0001f4d6" not in captured.out  # no 📖


def test_print_books_read_emoji_off(monkeypatch, capsys):
    """BOOK_EMOJI=0: print_books uses plain-text '[Read]' label, no emoji."""
    monkeypatch.setenv("BOOK_EMOJI", "0")
    book = Book(title="1984", author="George Orwell", year=1949, read=True)
    print_books([book])
    captured = capsys.readouterr()
    assert "1984" in captured.out
    assert "[Read]" in captured.out
    assert "\u2705" not in captured.out  # no ✅


def test_book_status_label(monkeypatch):
    """_book_status_label returns emoji labels when BOOK_EMOJI is unset (default)."""
    monkeypatch.delenv("BOOK_EMOJI", raising=False)  # Ex13: ensure default ON state
    assert _book_status_label(Book("X", "Y", 2000, read=True))  == "✅ Read"
    assert _book_status_label(Book("X", "Y", 2000, read=False)) == "📖 Unread"


def test_book_status_label_emoji_off(monkeypatch):
    """BOOK_EMOJI=0 switches labels to plain-text '[Read]' / '[Unread]'."""
    monkeypatch.setenv("BOOK_EMOJI", "0")
    assert _book_status_label(Book("X", "Y", 2000, read=True))  == "[Read]"
    assert _book_status_label(Book("X", "Y", 2000, read=False)) == "[Unread]"


def test_book_status_label_emoji_explicit_on(monkeypatch):
    """BOOK_EMOJI=1 (explicit) still returns emoji labels."""
    monkeypatch.setenv("BOOK_EMOJI", "1")
    assert _book_status_label(Book("X", "Y", 2000, read=True))  == "✅ Read"
    assert _book_status_label(Book("X", "Y", 2000, read=False)) == "📖 Unread"


# ---------------------------------------------------------------------------
# utils._validate_year
# ---------------------------------------------------------------------------

def test_validate_year_valid():
    """A well-formed year string is parsed to the correct integer."""
    assert _validate_year("2000") == 2000
    assert _validate_year("1984") == 1984


def test_validate_year_non_numeric():
    """Non-numeric input returns 0 instead of raising."""
    assert _validate_year("abc") == 0
    assert _validate_year("19.5") == 0


def test_validate_year_empty():
    """Empty string input returns 0 instead of raising."""
    assert _validate_year("") == 0
    assert _validate_year("   ") == 0


# ---------------------------------------------------------------------------
# books.BookCollection — structured logging
# ---------------------------------------------------------------------------

def test_add_book_emits_log(log_records):
    """add_book emits a structured log with op=add_book, status=ok."""
    collection = BookCollection()
    log_records.clear()  # discard the load_books record from __init__
    collection.add_book("Dune", "Frank Herbert", 1965)
    # Run Ex9: save_books also emits a record now; filter by op.
    matching = [r for r in log_records if json.loads(r.getMessage())["op"] == "add_book"]
    assert len(matching) == 1
    record = json.loads(matching[0].getMessage())
    assert record["op"] == "add_book"
    assert record["status"] == "ok"
    assert "elapsed_ms" in record
    assert record["title"] == "Dune"


def test_remove_book_ok_emits_log(log_records):
    """remove_book emits status=ok when the book exists."""
    collection = BookCollection()
    collection.add_book("1984", "George Orwell", 1949)
    log_records.clear()
    collection.remove_book("1984")
    # Run Ex9: save_books also emits; find the remove_book record explicitly.
    matching = [r for r in log_records if json.loads(r.getMessage())["op"] == "remove_book"]
    assert len(matching) == 1
    record = json.loads(matching[0].getMessage())
    assert record["op"] == "remove_book"
    assert record["status"] == "ok"


def test_remove_book_not_found_emits_log(log_records):
    """remove_book emits status=not_found when the title is absent."""
    collection = BookCollection()
    log_records.clear()  # discard the load_books record from __init__
    collection.remove_book("Ghost Title")
    record = json.loads(log_records[0].getMessage())
    assert record["op"] == "remove_book"
    assert record["status"] == "not_found"


def test_mark_as_read_not_found_emits_log(log_records):
    """mark_as_read emits status=not_found when the title is absent."""
    collection = BookCollection()
    log_records.clear()  # discard the load_books record from __init__
    collection.mark_as_read("Ghost Title")
    record = json.loads(log_records[0].getMessage())
    assert record["op"] == "mark_as_read"
    assert record["status"] == "not_found"


# ---------------------------------------------------------------------------
# books.BookCollection — load_books structured logging (Walk Ex9)
# ---------------------------------------------------------------------------

def test_load_books_ok_emits_log(log_records, tmp_path, monkeypatch):
    """load_books emits status=ok with count of books loaded."""
    data_file = tmp_path / "books.json"
    data_file.write_text(
        '[{"title":"Dune","author":"Frank Herbert","year":1965,"read":false}]'
    )
    monkeypatch.setattr(books, "DATA_FILE", str(data_file))
    BookCollection()
    record = json.loads(log_records[0].getMessage())
    assert record["op"] == "load_books"
    assert record["status"] == "ok"
    assert record["count"] == 1
    assert "elapsed_ms" in record


def test_load_books_file_not_found_emits_log(log_records, tmp_path, monkeypatch):
    """load_books emits status=file_not_found when data.json is absent."""
    monkeypatch.setattr(books, "DATA_FILE", str(tmp_path / "no_such_file.json"))
    BookCollection()
    record = json.loads(log_records[0].getMessage())
    assert record["op"] == "load_books"
    assert record["status"] == "file_not_found"
    assert "elapsed_ms" in record


def test_load_books_corrupt_emits_log(log_records, tmp_path, monkeypatch, capsys):
    """load_books emits status=corrupt when data.json is not valid JSON."""
    data_file = tmp_path / "data.json"
    data_file.write_text("NOT VALID JSON {{")
    monkeypatch.setattr(books, "DATA_FILE", str(data_file))
    BookCollection()
    record = json.loads(log_records[0].getMessage())
    assert record["op"] == "load_books"
    assert record["status"] == "corrupt"
    assert "elapsed_ms" in record


def test_load_books_unknown_field_does_not_crash(tmp_path, monkeypatch, capsys):
    """load_books treats records with unrecognised fields as corrupt (Run Ex8).

    If data.json was written by a newer version of the app that added a field
    not present in the current Book dataclass, Book(**record) raises TypeError.
    The guard catches it, prints a warning, and starts with an empty collection
    rather than crashing.
    """
    data_file = tmp_path / "data.json"
    data_file.write_text(
        '[{"title": "Dune", "author": "Herbert", "year": 1965, "read": false, "mystery_field": "x"}]'
    )
    monkeypatch.setattr(books, "DATA_FILE", str(data_file))
    col = BookCollection()
    assert col.books == []
    captured = capsys.readouterr()
    assert "unrecognised fields" in captured.out


# ---------------------------------------------------------------------------
# books.BookCollection — resilience (atomic save)
# ---------------------------------------------------------------------------

def test_save_books_preserves_original_on_write_error(monkeypatch):
    """A failing json.dump does not corrupt the existing data file.

    Simulates a mid-write OSError (e.g. disk full) and confirms that the
    original data file is left intact — the atomic temp-file rename was never
    completed so the old content survives.  _SLEEP is patched to avoid real
    delays from the retry loop.
    """
    monkeypatch.setattr(resilience, "_SLEEP", lambda s: None)  # Ex15: skip retry delays
    collection = BookCollection()
    collection.add_book("Dune", "Frank Herbert", 1965)

    with open(books.DATA_FILE) as f:
        content_before = f.read()
    assert "Dune" in content_before

    def fail_dump(*args, **kwargs):
        raise OSError("simulated disk full")

    monkeypatch.setattr(books.json, "dump", fail_dump)

    with pytest.raises(OSError):
        collection.save_books()

    with open(books.DATA_FILE) as f:
        content_after = f.read()
    assert content_after == content_before


def test_save_books_no_tmp_file_left_after_error(monkeypatch):
    """A failed save_books() cleans up the .tmp file so it does not accumulate.

    After an OSError during the write, DATA_FILE + '.tmp' must not exist.
    _SLEEP is patched to avoid real delays from the retry loop.
    """
    monkeypatch.setattr(resilience, "_SLEEP", lambda s: None)  # Ex15: skip retry delays
    collection = BookCollection()
    collection.add_book("1984", "George Orwell", 1949)

    def fail_dump(*args, **kwargs):
        raise OSError("simulated write error")

    monkeypatch.setattr(books.json, "dump", fail_dump)

    with pytest.raises(OSError):
        collection.save_books()

    assert not os.path.exists(books.DATA_FILE + ".tmp")


# ---------------------------------------------------------------------------
# books.BookCollection — save_books resilience (Walk Ex15)
# ---------------------------------------------------------------------------

def test_save_books_retries_transient_oserror(monkeypatch):
    """save_books succeeds after one transient OSError (retry path).

    Simulates a single disk-busy failure on the first attempt; the second
    attempt succeeds.  Verifies the book is persisted and the collection is
    intact after the transient failure.
    """
    monkeypatch.setattr(resilience, "_SLEEP", lambda s: None)  # skip retry delay
    collection = BookCollection()
    collection.add_book("Dune", "Frank Herbert", 1965)  # seeds the file

    call_count = {"n": 0}
    original_dump = books.json.dump

    def flaky_dump(*args, **kwargs):
        call_count["n"] += 1
        if call_count["n"] == 1:
            raise OSError("simulated transient disk error")
        return original_dump(*args, **kwargs)

    monkeypatch.setattr(books.json, "dump", flaky_dump)
    collection.add_book("1984", "George Orwell", 1949)  # triggers save_books

    # Both books are in memory and persisted to disk
    assert len(collection.books) == 2
    with open(books.DATA_FILE) as f:
        data = books.json.load(f)
    assert len(data) == 2
    assert call_count["n"] == 2  # first attempt failed, second succeeded


# ---------------------------------------------------------------------------
# books._write_json_atomic  (Run Ex3)
# ---------------------------------------------------------------------------

def test_write_json_atomic_creates_file(tmp_path):
    """_write_json_atomic writes records to a new file; no .tmp file left behind."""
    target = str(tmp_path / "out.json")
    records = [{"title": "Dune", "author": "Frank Herbert", "year": 1965, "read": False}]
    books._write_json_atomic(target, records)
    with open(target) as f:
        data = json.load(f)
    assert len(data) == 1
    assert data[0]["title"] == "Dune"
    assert not os.path.exists(target + ".tmp")


# ---------------------------------------------------------------------------
# Observability — structured log emission  (Run Ex9)
# ---------------------------------------------------------------------------

def test_retry_logs_retry_attempt(monkeypatch):
    """retry_with_backoff emits a structured WARNING to book_app.resilience on each retry.

    Verifies that transient failures are observable: the log record contains
    op=retry, the attempt number, delay_s, and the exception class name.
    """
    import logging as _logging

    records: list[_logging.LogRecord] = []

    class _Collector(_logging.Handler):
        def emit(self, record: _logging.LogRecord) -> None:
            records.append(record)

    log = _logging.getLogger("book_app.resilience")
    collector = _Collector()
    log.addHandler(collector)
    log.setLevel(_logging.WARNING)

    monkeypatch.setattr(resilience, "_SLEEP", lambda s: None)

    call_count = {"n": 0}

    def flaky() -> str:
        call_count["n"] += 1
        if call_count["n"] == 1:
            raise OSError("transient")
        return "ok"

    result = resilience.retry_with_backoff(flaky, max_retries=1)
    assert result == "ok"
    assert len(records) == 1
    payload = json.loads(records[0].getMessage())
    assert payload["op"] == "retry"
    assert payload["attempt"] == 1
    assert "delay_s" in payload
    assert payload["exc"] == "OSError"

    log.removeHandler(collector)
    log.setLevel(_logging.WARNING)


def test_save_books_emits_ok_log(log_records):
    """save_books emits a structured save_books ok log record (Run Ex9).

    The record includes op=save_books, status=ok, elapsed_ms, and count
    (number of records written), consistent with the load_books schema.
    """
    col = BookCollection()
    col.add_book("Dune", "Frank Herbert", 1965)
    save_logs = [
        json.loads(r.getMessage())
        for r in log_records
        if json.loads(r.getMessage())["op"] == "save_books"
    ]
    assert len(save_logs) >= 1
    first = save_logs[0]
    assert first["status"] == "ok"
    assert "elapsed_ms" in first
    assert first["count"] == 1




def test_print_menu(capsys):
    """print_menu() prints all five numbered options to stdout."""
    print_menu()
    out = capsys.readouterr().out
    assert "1." in out
    assert "2." in out
    assert "3." in out
    assert "4." in out
    assert "5." in out


def test_get_user_choice(monkeypatch):
    """get_user_choice() returns the stripped value from stdin."""
    monkeypatch.setattr("builtins.input", lambda _: "  3  ")
    assert get_user_choice() == "3"


def test_get_book_details_valid(monkeypatch):
    """get_book_details() returns (title, author, year) for valid input."""
    responses = iter(["Dune", "Frank Herbert", "1965"])
    monkeypatch.setattr("builtins.input", lambda _: next(responses))
    title, author, year = get_book_details()
    assert title == "Dune"
    assert author == "Frank Herbert"
    assert year == 1965


def test_get_book_details_invalid_year_warns(monkeypatch, capsys):
    """get_book_details() defaults year to 0 and prints a warning on bad input."""
    responses = iter(["Dune", "Frank Herbert", "not-a-year"])
    monkeypatch.setattr("builtins.input", lambda _: next(responses))
    title, author, year = get_book_details()
    assert year == 0
    assert "Invalid year" in capsys.readouterr().out


# ---------------------------------------------------------------------------
# books.BookCollection — list_books  (Run Ex2)
# ---------------------------------------------------------------------------

def test_list_books_returns_books():
    """list_books() returns the same collection as .books."""
    collection = BookCollection()
    collection.add_book("1984", "George Orwell", 1949)
    result = collection.list_books()
    assert len(result) == 1
    assert result[0].title == "1984"


# ---------------------------------------------------------------------------
# books.BookCollection — contract / boundary tests  (Run Ex5)
#
# These tests document the CURRENT contract at key boundaries.  If behaviour
# changes intentionally, update the assertions here in the same PR so the
# contract stays in sync with the implementation.
# ---------------------------------------------------------------------------

def test_add_book_empty_title_is_stored():
    """Contract: add_book() accepts an empty string title without raising.

    Rationale: no validation guard exists today.  This test pins the current
    behaviour so any future change (e.g. raising ValueError) is a deliberate,
    visible contract break.
    """
    collection = BookCollection()
    book = collection.add_book("", "Some Author", 2000)
    assert book.title == ""
    assert len(collection.books) == 1


def test_add_book_empty_author_is_stored():
    """Contract: add_book() accepts an empty string author without raising.

    Rationale: mirrors the empty-title contract above for the author field.
    """
    collection = BookCollection()
    book = collection.add_book("Dune", "", 1965)
    assert book.author == ""
    assert len(collection.books) == 1


def test_find_book_by_title_empty_string_returns_none():
    """Contract: find_book_by_title('') returns None when no book has an empty title.

    Rationale: an empty query must not accidentally match a real book.  If a
    book with title='' is later stored, this constraint must be re-evaluated.
    """
    collection = BookCollection()
    collection.add_book("Dune", "Frank Herbert", 1965)
    assert collection.find_book_by_title("") is None


def test_find_books_by_author_empty_string_returns_empty():
    """Contract: find_books_by_author('') returns [] — exact match, not substring.

    Rationale: the implementation uses ``book.author.lower() == key`` (exact
    case-insensitive match), so an empty query only matches books whose author
    field is literally ''.  This pins the exact-match contract so a future
    switch to substring matching is a visible, deliberate change.
    """
    collection = BookCollection()
    collection.add_book("Dune", "Frank Herbert", 1965)
    collection.add_book("1984", "George Orwell", 1949)
    result = collection.find_books_by_author("")
    assert result == []


# ---------------------------------------------------------------------------
# Feature flags — _flag helper + BOOK_STRICT_YEAR  (Run Ex13)
# ---------------------------------------------------------------------------

def test_flag_default_true_when_unset(monkeypatch):
    """_flag(name, default=True) returns True when the env var is absent."""
    monkeypatch.delenv("TEST_FLAG_EX13", raising=False)
    assert _flag("TEST_FLAG_EX13", default=True) is True


def test_flag_off_when_zero(monkeypatch):
    """_flag(name) returns False when the env var is set to '0'."""
    monkeypatch.setenv("TEST_FLAG_EX13", "0")
    assert _flag("TEST_FLAG_EX13", default=True) is False


def test_validate_year_strict_on_rejects_out_of_range(monkeypatch):
    """BOOK_STRICT_YEAR=1: _validate_year returns 0 for year < 1 or implausibly large.

    Verifies the ON mode of the BOOK_STRICT_YEAR flag gates year-range
    validation correctly — year 5000 and year 0 are both rejected.
    """
    monkeypatch.setenv("BOOK_STRICT_YEAR", "1")
    assert _validate_year("5000") == 0
    assert _validate_year("0") == 0
    assert _validate_year("-5") == 0
    # boundary: current year is valid
    import datetime
    assert _validate_year(str(datetime.date.today().year)) != 0


def test_validate_year_strict_off_accepts_any_integer(monkeypatch):
    """BOOK_STRICT_YEAR=0 (default): _validate_year accepts large years unchanged.

    Verifies the OFF mode preserves backward-compatible behaviour — year 5000
    is silently accepted as before Run Ex13.
    """
    monkeypatch.setenv("BOOK_STRICT_YEAR", "0")
    assert _validate_year("5000") == 5000
    assert _validate_year("1") == 1


def test_list_books_returns_live_reference():
    """Contract: list_books() returns the live internal list, not a copy.

    Rationale: callers must not mutate the returned list; this test documents
    the current encapsulation behaviour.  If a defensive copy is added later,
    update this test and note the change in the PR.
    """
    collection = BookCollection()
    collection.add_book("Dune", "Frank Herbert", 1965)
    result = collection.list_books()
    assert result is collection.books


def test_load_books_unknown_field_raises_type_error(tmp_path, monkeypatch, capsys):
    """Contract update (Run Ex8): load_books() no longer raises TypeError on unknown fields.

    Previously, Book(**b) with extra JSON keys caused an unhandled TypeError that
    crashed the app on startup.  The TypeError guard added in Run Ex8 catches it and
    treats the file as corrupt (empty collection + warning message) — same behaviour
    as JSONDecodeError — rather than crashing.

    This test was originally named to document the raising behaviour.  Its name is
    preserved for traceability but the assertion is updated to reflect the fix.
    See also: test_load_books_unknown_field_does_not_crash (added in same PR).
    """
    data_file = tmp_path / "data.json"
    data_file.write_text(
        '[{"title":"Dune","author":"Frank Herbert","year":1965,"read":false,"unknown_field":"surprise"}]'
    )
    monkeypatch.setattr(books, "DATA_FILE", str(data_file))
    col = BookCollection()  # must NOT raise
    assert col.books == []
    captured = capsys.readouterr()
    assert "unrecognised fields" in captured.out


# ---------------------------------------------------------------------------
# books.BookCollection — load_books resilience (Run Ex15)
# ---------------------------------------------------------------------------

def test_load_books_retries_transient_permission_error(monkeypatch):
    """load_books() retries on PermissionError and loads data on the second attempt.

    Simulates a Windows-style file-lock (PermissionError) on the first open()
    call; confirms the retry path invokes _read_json_from_disk a second time
    and loads the collection successfully from the empty temp file.
    _SLEEP is patched to skip real delays.
    """
    monkeypatch.setattr(resilience, "_SLEEP", lambda s: None)

    call_count = {"n": 0}
    original_read = books._read_json_from_disk

    def flaky_read(path: str) -> list[dict]:
        call_count["n"] += 1
        if call_count["n"] == 1:
            raise PermissionError("simulated file lock")
        return original_read(path)

    monkeypatch.setattr(books, "_read_json_from_disk", flaky_read)

    collection = BookCollection()

    assert call_count["n"] == 2  # retried once, then succeeded
    assert collection.books == []  # empty temp file loaded successfully


def test_load_books_exhausts_retries_starts_empty(monkeypatch, capsys):
    """load_books() starts with an empty collection when all retries are exhausted.

    Simulates persistent file-lock (PermissionError every attempt) and confirms
    the collection is empty and a warning is printed to stdout.
    """
    monkeypatch.setattr(resilience, "_SLEEP", lambda s: None)

    def always_locked(path: str) -> list[dict]:
        raise PermissionError("file always locked")

    monkeypatch.setattr(books, "_read_json_from_disk", always_locked)

    collection = BookCollection()

    assert collection.books == []
    assert "could not be read after retries" in capsys.readouterr().out


def test_load_books_io_error_emits_log(monkeypatch, log_records):
    """load_books() emits op=load_books, status=io_error on exhausted retries."""
    monkeypatch.setattr(resilience, "_SLEEP", lambda s: None)

    def always_locked(path: str) -> list[dict]:
        raise PermissionError("file always locked")

    monkeypatch.setattr(books, "_read_json_from_disk", always_locked)

    BookCollection()

    matching = [
        json.loads(r.getMessage())
        for r in log_records
        if json.loads(r.getMessage())["op"] == "load_books"
    ]
    assert len(matching) == 1
    assert matching[0]["status"] == "io_error"


def test_load_books_deadline_exceeded_starts_empty(monkeypatch, capsys):
    """load_books() starts with an empty collection when the deadline is exceeded.

    Mocks _MONOTONIC to return a large elapsed value (99 s) so the deadline
    guard fires on the first retry attempt.  With LOAD_DEADLINE_S=5.0:
    elapsed(99.0) + delay(0.1) >= 5.0 → TimeoutError → empty collection + warning.
    """
    monkeypatch.setattr(resilience, "_SLEEP", lambda s: None)
    time_values = iter([0.0, 99.0])
    monkeypatch.setattr(resilience, "_MONOTONIC", lambda: next(time_values))

    def always_locked(path: str) -> list[dict]:
        raise PermissionError("file always locked")

    monkeypatch.setattr(books, "_read_json_from_disk", always_locked)

    collection = BookCollection()

    assert collection.books == []
    assert "time limit" in capsys.readouterr().out
