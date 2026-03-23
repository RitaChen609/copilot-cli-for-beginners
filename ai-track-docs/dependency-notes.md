# Dependency Notes — `samples/book-app-project`

Last reviewed: 2026-03-20  
Python: 3.13.2 (CPython, Windows)

---

## Runtime dependencies

The book-app sample has **zero runtime dependencies** beyond the Python standard library.

All modules used by the application code (`books.py`, `utils.py`, `book_app.py`, `resilience.py`) rely exclusively on:

| stdlib module     | Used for                                                 |
| ----------------- | -------------------------------------------------------- |
| `json`            | Load/save `data.json`                                    |
| `dataclasses`     | `@dataclass` / `asdict` for `Book`                       |
| `collections.abc` | `Callable` type hint in `resilience.py`                  |
| `typing`          | `TypeVar` in `resilience.py`                             |
| `time`            | Monotonic timing (`_elapsed_ms`) and sleep in retry loop |
| `logging`         | Structured logger (`book_app.books`)                     |
| `sys`, `os`       | CLI args, atomic file rename, path manipulation          |

---

## Development / test dependencies

| Package      | Pinned constraint | Verified version | Role             |
| ------------ | ----------------- | ---------------- | ---------------- |
| `pytest`     | `>=9,<10`         | `9.0.2`          | Test runner      |
| `pytest-cov` | `>=4,<7`          | `6.3.0`          | Coverage plugin  |
| `ruff`       | `>=0.9,<1`        | `0.15.7`         | Linter/formatter |

### Why `>=9,<10`?

- `pytest` 9.x introduced the stable `tmp_path` fixture API used by `use_temp_data_file` in `tests/test_books.py`.
- The upper bound `<10` blocks silent breakage if a future major version changes fixture or collection behaviour.
- Patch releases (`9.0.x`, `9.1.x`, …) are allowed automatically.

---

### pytest-cov — coverage plugin

#### Why `>=4,<7`?

- `pytest-cov` provides the `--cov` flag and the `[tool.coverage.*]` TOML integration used in pyproject.toml.
- Pinned `<7` to allow 6.x patch releases while blocking unknown major changes.
- Requires `coverage>=7.5`; environment currently has `coverage 7.13.5` (satisfied).

#### Upgrade history

| Date       | From    | To      | Reason / evidence                                        |
| ---------- | ------- | ------- | -------------------------------------------------------- |
| 2026-03-20 | `5.0.0` | `6.3.0` | Walk Ex7 dep hygiene; 5.0.0 was outdated, 6.x is stable. |

**Rollback**: `pip install "pytest-cov==5.0.0"` and revert pin to `>=4,<6` in pyproject.toml.

**6.x compatibility notes**: Drop-in for 5.x. No configuration changes required. The `--cov`, `--cov-report`, and `fail_under` flags are unchanged. Verified: 29 tests pass, 81% coverage on Python 3.13.2 (Windows).

---

### ruff — linter / formatter

#### Why `>=0.9,<1`?

- `ruff` 0.9+ stabilised the rule IDs and select/ignore syntax used in pyproject.toml.
- The upper bound `<1` blocks a hypothetical 1.0 that may change default behavior.
- Currently at 0.15.7 (latest in the 0.x series as of 2026-03-20).

### pytest transitive dependencies (informational, not pinned)

These are installed automatically with pytest. No direct pinning needed — pytest manages its own compatibility:

| Package     | Installed version | Role                              |
| ----------- | ----------------- | --------------------------------- |
| `pluggy`    | 1.6.0             | Plugin system                     |
| `iniconfig` | 2.3.0             | Config file parsing               |
| `packaging` | 26.0              | Version specifier parsing         |
| `colorama`  | 0.4.6             | Terminal colour (Windows)         |
| `Pygments`  | 2.19.2            | Syntax highlighting in tracebacks |

---

## Packages present in the environment but NOT used by this sample

The following packages exist in the shared Python environment but are **not depended on** by the book-app:

`Flask`, `Werkzeug`, `Jinja2`, `click`, `redis`, `psutil`, `netifaces`, `blinker`, `itsdangerous`, `MarkupSafe`

These belong to other projects sharing the interpreter. The book-app sample is self-contained and will work in any clean `venv` with only `pytest>=9,<10` installed.

---

## How to upgrade pytest

1. Widen the constraint in `pyproject.toml`: `"pytest>=9,<11"` (example for next major).
2. `pip install --upgrade pytest`
3. `python -m pytest tests/test_books.py -v` — confirm 12 passed.
4. Update the **Verified version** row in this file.
5. Re-run the benchmark: `python benchmarks/bench_utils.py` and update `ai-track-docs/perf-baseline.md` if numbers change materially.

---

## How to create a clean isolated environment

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install "pytest>=9,<10"
pytest tests/test_books.py -v
```
