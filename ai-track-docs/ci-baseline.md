# CI Baseline — `book-app-project`

## GitHub Actions (primary)

**Workflow file:** `.github/workflows/python-tests.yml`

Triggers on `push` and `pull_request` to `main` or any `learn/crawl/**` branch when files under `samples/book-app-project/**` change.

Matrix: Python **3.10** and **3.12** on `ubuntu-latest`.

Steps:

1. `actions/checkout@v4`
2. `actions/setup-python@v5` (matrix version)
3. `pip install "pytest>=9,<10"`
4. `pytest tests/test_books.py -v --tb=short`

The workflow **only runs when relevant files change** — pushing doc-only changes to other paths does not trigger it.

---

## Local fallback script

**Script:** `samples/book-app-project/scripts/run-tests.py`

Mirrors the CI steps locally. Run from the repo root:

```bash
python samples/book-app-project/scripts/run-tests.py
```

Or from the project directory:

```bash
cd samples/book-app-project
python scripts/run-tests.py
```

Expected output:

```
Python 3.13.2 ...
Project: .../samples/book-app-project

>>> python -m pip install --quiet pytest>=9,<10
>>> python -m pytest tests/test_books.py -v --tb=short
...
16 passed in 0.12s

[PASS] All checks passed.
```

Exit code `0` = pass. Any non-zero = failure. Safe to use in shell chains:

```bash
python scripts/run-tests.py && echo "Ready to push"
```

---

## Quick pytest-only command (no script)

```bash
cd samples/book-app-project
pytest tests/test_books.py -v --tb=short
```

---

## Current test count

| Suite                 | Tests | Last run                       |
| --------------------- | ----- | ------------------------------ |
| `tests/test_books.py` | 16    | 2026-03-19, 16 passed in 0.12s |

---

## Adding new tests

1. Add test functions to `tests/test_books.py`.
2. Run `pytest tests/test_books.py -v` locally.
3. The CI workflow picks them up automatically on next push — no workflow changes needed.
