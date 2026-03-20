"""Micro-benchmark for BookCollection lookup methods.

Measures the hot path in find_book_by_title() and find_books_by_author()
with a 500-book collection — the realistic worst-case for a single-user CLI.

Optimization under test
-----------------------
BEFORE: search-key `.lower()` is called once per book in the list.
  find_book_by_title:   title.lower()  evaluated N times
  find_books_by_author: author.lower() evaluated N times

AFTER: pre-compute `key = arg.lower()` once before the loop.
  find_book_by_title:   key computed 1 time, N comparisons use the cached value
  find_books_by_author: same

Run from samples/book-app-project/:

    python benchmarks/bench_lookup.py

Results are printed to stdout; copy the "Evidence" block into the PR.
"""
import os
import statistics
import sys
import timeit

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import books
from books import Book, BookCollection

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

COLLECTION_SIZE = 500
REPEATS = 5
NUMBER = 10_000


def _make_collection(size: int) -> BookCollection:
    """Return a BookCollection populated with *size* dummy books."""
    col = BookCollection()
    col.books = [
        Book(title=f"Book {i}", author=f"Author {i % 50}", year=2000 + (i % 30))
        for i in range(size)
    ]
    return col


def bench(label: str, fn, *args) -> list[float]:
    times = [
        timeit.timeit(lambda: fn(*args), number=NUMBER)
        for _ in range(REPEATS)
    ]
    per_call_us = [t / NUMBER * 1e6 for t in times]
    mean  = statistics.mean(per_call_us)
    stdev = statistics.stdev(per_call_us)
    low   = min(per_call_us)
    print(f"{label}")
    print(f"  {REPEATS}x{NUMBER:,}  mean={mean:.3f} µs  stdev={stdev:.3f} µs  min={low:.3f} µs")
    return per_call_us


# ---------------------------------------------------------------------------
# BEFORE implementation (inline, not touching books.py)
# Simulates the current code for fair comparison.
# ---------------------------------------------------------------------------

def find_book_by_title_before(col: BookCollection, title: str):
    """Original: title.lower() evaluated on every iteration."""
    return next(
        (b for b in col.books if b.title.lower() == title.lower()),
        None,
    )


def find_books_by_author_before(col: BookCollection, author: str):
    """Original: author.lower() evaluated on every iteration."""
    return [b for b in col.books if b.author.lower() == author.lower()]


# ---------------------------------------------------------------------------
# AFTER implementation (pre-compute key once)
# ---------------------------------------------------------------------------

def find_book_by_title_after(col: BookCollection, title: str):
    """Optimised: key computed once, reused for every comparison."""
    key = title.lower()
    return next((b for b in col.books if b.title.lower() == key), None)


def find_books_by_author_after(col: BookCollection, author: str):
    """Optimised: key computed once, reused for every comparison."""
    key = author.lower()
    return [b for b in col.books if b.author.lower() == key]


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print(f"Python {sys.version}")
    print(f"Collection size: {COLLECTION_SIZE} books")
    print(f"Benchmark: {REPEATS} runs × {NUMBER:,} calls each\n")

    col = _make_collection(COLLECTION_SIZE)

    # --- find_book_by_title (worst case: not found — scans all N books) ----
    print("=== find_book_by_title  [worst case: title not in collection] ===")
    before_title = bench(
        "BEFORE  (title.lower() called N times per call)",
        find_book_by_title_before, col, "Nonexistent Title",
    )
    after_title = bench(
        "AFTER   (key = title.lower() pre-computed once)",
        find_book_by_title_after, col, "Nonexistent Title",
    )
    speedup_title = statistics.mean(before_title) / statistics.mean(after_title)
    print(f"  → speedup: {speedup_title:.2f}x\n")

    # --- find_books_by_author (collects all matching books) -----------------
    print("=== find_books_by_author  [author with 10 matches in 500 books] ===")
    before_author = bench(
        "BEFORE  (author.lower() called N times per call)",
        find_books_by_author_before, col, "Author 0",
    )
    after_author = bench(
        "AFTER   (key = author.lower() pre-computed once)",
        find_books_by_author_after, col, "Author 0",
    )
    speedup_author = statistics.mean(before_author) / statistics.mean(after_author)
    print(f"  → speedup: {speedup_author:.2f}x\n")

    # --- Correctness check --------------------------------------------------
    print("=== Correctness sanity checks ===")
    assert find_book_by_title_before(col, "Book 0") == find_book_by_title_after(col, "Book 0")
    assert find_book_by_title_before(col, "BOOK 0") == find_book_by_title_after(col, "BOOK 0")
    assert find_books_by_author_before(col, "Author 0") == find_books_by_author_after(col, "Author 0")
    assert find_books_by_author_before(col, "AUTHOR 0") == find_books_by_author_after(col, "AUTHOR 0")
    print("  All assertions passed — BEFORE and AFTER return identical results.\n")
