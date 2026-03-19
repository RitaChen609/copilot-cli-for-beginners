# Performance Baseline — `utils.py`

**Recorded:** 2026-03-19  
**Environment:** Python 3.13.2 (CPython, MSC v.1942 64-bit, Windows)  
**Method:** `timeit` — 5 runs × 100,000 calls each; per-call time in µs  
**Script:** `samples/book-app-project/benchmarks/bench_utils.py`

---

## Results

| Function             | Input path                                   | mean (µs) | stdev (µs) | min (µs) | max (µs) |
| -------------------- | -------------------------------------------- | --------- | ---------- | -------- | -------- |
| `_validate_year`     | valid integer string `"1984"`                | 0.058     | 0.008      | 0.050    | 0.065    |
| `_validate_year`     | non-numeric string `"abc"` (ValueError path) | 0.589     | 0.057      | 0.532    | 0.657    |
| `_validate_year`     | empty string `""`                            | 0.524     | 0.014      | 0.513    | 0.547    |
| `_book_status_label` | `read=True`                                  | 0.036     | 0.001      | 0.034    | 0.038    |
| `_book_status_label` | `read=False`                                 | 0.038     | 0.000      | 0.038    | 0.038    |

---

## Observations

### `_validate_year`

- **Happy path is ~10× faster than the error paths.** `int("1984")` succeeds in ~0.06 µs; `int("abc")` and `int("")` both trigger a `ValueError` and land at ~0.52–0.59 µs. This is expected — Python's exception machinery has overhead.
- **The error paths are still fast in absolute terms.** 0.6 µs per call is negligible for an interactive CLI that calls this function at most once per user action.
- **stdev is highest on the ValueError path** (0.057 µs / ~10% relative). This reflects OS scheduler noise amplified by exception unwinding. Not a concern at this call frequency.

### `_book_status_label`

- **Extremely stable** (~0.036–0.038 µs, stdev < 0.001 µs). Single ternary on a boolean attribute — essentially just an attribute lookup and a branch. Both `True` and `False` paths are indistinguishable.

---

## Variance Notes

- `timeit` results on Windows can show ±5–15% variance between runs due to process scheduling and CPU boost states. Always use `min` as the floor estimate and treat `mean` as the representative value.
- These numbers are for **CPython 3.13.2 on Windows**. PyPy or Linux will differ.
- Re-run the benchmark on the target deployment environment before using these numbers to justify any optimization decision.

---

## How to re-run

```bash
cd samples/book-app-project
python benchmarks/bench_utils.py
```

Paste updated output into this file, keeping the previous run in a `## History` section below for comparison.

---

## Decision

**No optimization needed.** The slowest measured path (`_validate_year` on invalid input) is 0.6 µs — called once per user keystroke in an interactive CLI. There is no performance problem to solve. This baseline exists purely as a reference point for future changes.
