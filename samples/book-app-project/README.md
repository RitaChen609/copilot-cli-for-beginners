# Book Collection App

_(This README is intentionally rough so you can improve it with GitHub Copilot CLI)_

A Python app for managing books you have or want to read.
It can add, remove, and list books. Also mark them as read.

---

## Current Features

- Reads books from a JSON file (our database)
- Input checking is weak in some areas
- Some tests exist but probably not enough

---

## Files

- `book_app.py` - Main CLI entry point
- `books.py` - BookCollection class with data logic
- `utils.py` - Helper functions for UI and input
- `data.json` - Sample book data
- `tests/test_books.py` - Starter pytest tests

---

## Running the App

```bash
python book_app.py list
python book_app.py add
python book_app.py find
python book_app.py remove
python book_app.py help
```

## Running Tests

```bash
python -m pytest tests/
```

## Running Coverage

Install dev dependencies first:

```bash
pip install "pytest-cov>=4,<6"
```

Then run with coverage (uses `[tool.coverage.*]` config in `pyproject.toml`):

```bash
# Summary with missing-line numbers
pytest tests/ --cov --cov-report=term-missing

# HTML report (opens in browser)
pytest tests/ --cov --cov-report=html
open htmlcov/index.html   # macOS / Linux
start htmlcov/index.html  # Windows
```

Coverage is measured over `books.py` and `utils.py`. The baseline is **80 %**
(books.py 89 %, utils.py 61 %). Interactive-I/O helpers in `utils.py`
(`print_menu`, `get_user_choice`, `get_book_details`) are excluded from the
threshold because they require stdin mocking. The minimum threshold is **75 %**
(configured via `fail_under` in `pyproject.toml`).

---

## Notes

- Not production-ready (obviously)
- Some code could be improved
- Could add more commands later

---

## Contributing & Walk Track

See the repo-level [CONTRIBUTING.md](../../CONTRIBUTING.md) for:

- Branching strategy (`learn/walk/<user>-ex<N>-<name>`)
- PR template (plan + evidence + rollback)
- Local quality gates (ruff, pytest --cov, validate-arch.py)

For a ready-to-paste Copilot onboarding prompt, see
[docs/onboarding-walk.md](../../docs/onboarding-walk.md).
