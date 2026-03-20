"""Contract tests for the data.json persistence boundary.

The contract surface is the JSON document produced by BookCollection.save_books()
and consumed by BookCollection.load_books().  The canonical schema is defined in
tests/contracts/book_schema.json.

HOW TO UPDATE THE CONTRACT
--------------------------
If you intentionally change the Book dataclass (e.g., add a new field), do all
of the following in the same PR:
  1. Update the Book dataclass in books.py.
  2. Update tests/contracts/book_schema.json to reflect the new shape.
  3. Update the _validate_schema() helper below (REQUIRED_FIELDS, TYPE_MAP).
  4. Run this file: pytest tests/test_contract.py -v
     All tests must pass before merging.

No external dependencies are required — this module uses only stdlib json.
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

import books
from books import BookCollection

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(autouse=True)
def use_temp_data_file(tmp_path, monkeypatch):
    """Redirect DATA_FILE to a temp file so each test starts clean."""
    temp_file = tmp_path / "data.json"
    temp_file.write_text("[]")
    monkeypatch.setattr(books, "DATA_FILE", str(temp_file))


@pytest.fixture
def data_file_path(monkeypatch):
    """Return the current DATA_FILE path (after monkeypatching)."""
    return books.DATA_FILE


# ---------------------------------------------------------------------------
# Schema helpers  (stdlib-only, no jsonschema dependency)
# ---------------------------------------------------------------------------

#: Keys that MUST be present on every book record.
REQUIRED_FIELDS = {"title", "author", "year", "read"}

#: Expected Python type for each required field.
TYPE_MAP: dict[str, type] = {
    "title": str,
    "author": str,
    "year": int,
    "read": bool,
}


def _read_raw(path: str) -> list[dict]:
    """Read the raw JSON from *path* and return the parsed list."""
    with open(path) as fh:
        data = json.load(fh)
    return data


def _validate_schema(records: list[dict]) -> list[str]:
    """Return a list of violation strings; empty = contract satisfied."""
    errors: list[str] = []
    for i, record in enumerate(records):
        # Required fields present
        missing = REQUIRED_FIELDS - set(record.keys())
        if missing:
            errors.append(f"record[{i}]: missing fields {missing}")

        # No extra fields
        extra = set(record.keys()) - REQUIRED_FIELDS
        if extra:
            errors.append(f"record[{i}]: unexpected extra fields {extra}")

        # Correct types
        for field, expected_type in TYPE_MAP.items():
            if field in record and not isinstance(record[field], expected_type):
                actual = type(record[field]).__name__
                errors.append(
                    f"record[{i}]: field '{field}' expected {expected_type.__name__}, "
                    f"got {actual}"
                )
    return errors


# ---------------------------------------------------------------------------
# Contract tests
# ---------------------------------------------------------------------------

class TestBookSchema:
    """Verify that save_books() always writes records that satisfy the contract."""

    def test_schema_required_fields(self):
        """Every saved record contains all four required fields."""
        col = BookCollection()
        col.add_book("1984", "George Orwell", 1949)
        col.add_book("Dune", "Frank Herbert", 1965)

        records = _read_raw(books.DATA_FILE)
        assert len(records) == 2
        errors = _validate_schema(records)
        assert errors == [], f"Schema violations: {errors}"

    def test_schema_field_types(self):
        """Field types match the contract: title/author=str, year=int, read=bool."""
        col = BookCollection()
        col.add_book("The Hobbit", "J.R.R. Tolkien", 1937)

        record = _read_raw(books.DATA_FILE)[0]
        assert isinstance(record["title"], str)
        assert isinstance(record["author"], str)
        assert isinstance(record["year"], int)
        assert isinstance(record["read"], bool)

    def test_schema_no_extra_fields(self):
        """Saved records contain exactly the 4 expected fields — no accidental extras."""
        col = BookCollection()
        col.add_book("Brave New World", "Aldous Huxley", 1932)

        record = _read_raw(books.DATA_FILE)[0]
        assert set(record.keys()) == REQUIRED_FIELDS, (
            f"Extra fields found: {set(record.keys()) - REQUIRED_FIELDS}"
        )

    def test_schema_empty_collection_is_list(self):
        """An empty collection saves as '[]', not null or missing."""
        col = BookCollection()
        # No books added — save explicitly by calling save_books()
        col.save_books()

        raw = Path(books.DATA_FILE).read_text()
        parsed = json.loads(raw)
        assert isinstance(parsed, list), f"Expected list, got {type(parsed).__name__}"
        assert len(parsed) == 0

    def test_schema_read_flag_default_false(self):
        """A freshly added book is saved with read=false (the default)."""
        col = BookCollection()
        col.add_book("Fahrenheit 451", "Ray Bradbury", 1953)

        record = _read_raw(books.DATA_FILE)[0]
        assert record["read"] is False

    def test_schema_read_flag_persists(self):
        """After mark_as_read(), the persisted read flag is true on reload."""
        col = BookCollection()
        col.add_book("Fahrenheit 451", "Ray Bradbury", 1953)
        col.mark_as_read("Fahrenheit 451")

        # Reload from disk into a fresh collection
        fresh = BookCollection()
        book = fresh.find_book_by_title("Fahrenheit 451")
        assert book is not None
        assert book.read is True, "read flag was not persisted after mark_as_read"

    def test_round_trip_identity(self):
        """add → save → reload produces records identical to the originals."""
        col = BookCollection()
        col.add_book("1984", "George Orwell", 1949)
        col.add_book("Dune", "Frank Herbert", 1965)
        col.mark_as_read("1984")

        # Reload from the same DATA_FILE path
        fresh = BookCollection()
        assert len(fresh.books) == 2

        orwell = fresh.find_book_by_title("1984")
        assert orwell is not None
        assert orwell.author == "George Orwell"
        assert orwell.year == 1949
        assert orwell.read is True

        dune = fresh.find_book_by_title("Dune")
        assert dune is not None
        assert dune.author == "Frank Herbert"
        assert dune.year == 1965
        assert dune.read is False
