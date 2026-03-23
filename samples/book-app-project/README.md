# Book Collection App

A Python CLI app for managing a personal book collection. Add, remove, find, and list books; track which ones you have read.

---

## Current Features

- Reads and writes books to `data.json` (atomic write via `os.replace` for safety)
- Year validation via `_validate_year` — returns `0` on invalid input, never raises
- Retry-with-exponential-backoff on save (`resilience.py`) to handle transient OS errors
- Structured JSON logging via `BOOK_LOG_LEVEL` env var (off by default)
- Emoji status labels (`📖 Unread` / `✅ Read`); disable with `BOOK_EMOJI=0`

---

## Files

| File                  | Role                                                                    |
| --------------------- | ----------------------------------------------------------------------- |
| `book_app.py`         | CLI entry point — `list`, `add`, `remove`, `find`, `help` commands      |
| `books.py`            | `BookCollection` class — add, remove, find, save, load                  |
| `utils.py`            | Display helpers — `print_menu`, `print_books`, `get_book_details`, etc. |
| `resilience.py`       | `retry_with_backoff()` — wraps save with exponential-backoff retry      |
| `data.json`           | JSON persistence file (auto-created on first `add`)                     |
| `pyproject.toml`      | Project config: pytest, ruff, coverage                                  |
| `tests/test_books.py` | pytest suite — 34 tests, 96 % coverage                                  |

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

Coverage is measured over `books.py`, `utils.py`, and `resilience.py`. Current baseline: **96 %** total (`books.py` 94 %, `utils.py` 100 %, `resilience.py` 100 %). The minimum enforced threshold is **75 %** (configured via `fail_under` in `pyproject.toml`).

---

---

## Contributing & Walk and Run Tracks

See the repo-level [CONTRIBUTING.md](../../CONTRIBUTING.md) for:

- Branching strategy (`learn/walk/<user>-ex<N>-<name>` / `learn/run/<user>-ex<N>-<name>`)
- PR template (plan + evidence + rollback)
- Local quality gates (ruff, pytest --cov, validate-arch.py)

For a ready-to-paste Copilot onboarding prompt, see
[docs/onboarding-walk.md](../../docs/onboarding-walk.md).
