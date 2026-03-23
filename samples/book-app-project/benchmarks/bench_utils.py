"""Micro-benchmarks for utils.py functions.

Run from the samples/book-app-project/ directory:

    python benchmarks/bench_utils.py

Uses only the standard-library timeit module — no extra dependencies.
Results are printed to stdout; copy them into ai-track-docs/perf-baseline.md.
"""

import os
import statistics
import sys
import timeit
from dataclasses import asdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from books import Book
from utils import _book_status_label, _validate_year, print_books

REPEATS = 5
NUMBER  = 100_000
NUMBER_SERIAL = 10_000  # serialization is heavier — fewer iterations


def bench(label: str, stmt: str, setup: str = "pass") -> list[float]:
    times = [
        timeit.timeit(stmt, setup=setup, globals={
            "_validate_year": _validate_year,
            "_book_status_label": _book_status_label,
            "print_books": print_books,
            "Book": Book,
        }, number=NUMBER)
        for _ in range(REPEATS)
    ]
    per_call_us = [t / NUMBER * 1e6 for t in times]
    mean   = statistics.mean(per_call_us)
    stdev  = statistics.stdev(per_call_us)
    low    = min(per_call_us)
    high   = max(per_call_us)
    print(f"{label}")
    print(f"  runs={REPEATS}x{NUMBER:,}  mean={mean:.3f} µs  stdev={stdev:.3f} µs  "
          f"min={low:.3f} µs  max={high:.3f} µs")
    print()
    return per_call_us


if __name__ == "__main__":
    print(f"Python {sys.version}")
    print(f"Benchmark: {REPEATS} runs × {NUMBER:,} calls each\n")

    bench(
        "_validate_year — valid integer string",
        '_validate_year("1984")',
    )
    bench(
        "_validate_year — non-numeric string (ValueError path)",
        '_validate_year("abc")',
    )
    bench(
        "_validate_year — empty string",
        '_validate_year("")',
    )
    bench(
        "_book_status_label — read=True",
        '_book_status_label(b)',
        setup='from books import Book; b = Book("X","Y",2000,read=True)',
    )
    bench(
        "_book_status_label — read=False",
        '_book_status_label(b)',
        setup='from books import Book; b = Book("X","Y",2000,read=False)',
    )

    # --- save_books serialization: asdict() vs manual dict ------------------
    print("=== save_books: book serialization (1-book collection) ===")
    _book = Book("My Title", "My Author", 2000, read=False)

    times_before = [
        timeit.timeit(
            "asdict(b)",
            globals={"asdict": asdict, "b": _book},
            number=NUMBER_SERIAL,
        )
        for _ in range(REPEATS)
    ]
    before_us = [t / NUMBER_SERIAL * 1e6 for t in times_before]
    print("BEFORE  (dataclasses.asdict)")
    print(f"  runs={REPEATS}x{NUMBER_SERIAL:,}  mean={statistics.mean(before_us):.3f} µs  "
          f"stdev={statistics.stdev(before_us):.3f} µs  min={min(before_us):.3f} µs\n")

    times_after = [
        timeit.timeit(
            '{"title": b.title, "author": b.author, "year": b.year, "read": b.read}',
            globals={"b": _book},
            number=NUMBER_SERIAL,
        )
        for _ in range(REPEATS)
    ]
    after_us = [t / NUMBER_SERIAL * 1e6 for t in times_after]
    print("AFTER   (manual dict literal)")
    print(f"  runs={REPEATS}x{NUMBER_SERIAL:,}  mean={statistics.mean(after_us):.3f} µs  "
          f"stdev={statistics.stdev(after_us):.3f} µs  min={min(after_us):.3f} µs\n")

    speedup = statistics.mean(before_us) / statistics.mean(after_us)
    print(f"  → speedup: {speedup:.2f}x\n")
