# Build & Test Reference

## Quick Reference

| Task                      | Command                                                        |
| ------------------------- | -------------------------------------------------------------- |
| Run all Python tests      | `cd samples/book-app-project && pytest -v`                     |
| Run one test file         | `cd samples/book-app-project && pytest tests/test_books.py -v` |
| Run tests matching a name | `cd samples/book-app-project && pytest -v -k "test_add"`       |
| **Lint (ruff)**           | `cd samples/book-app-project && ruff check .`                  |
| **Lint + auto-fix**       | `cd samples/book-app-project && ruff check . --fix`            |
| Run JS tests              | `cd samples/book-app-project-js && npm test`                   |
| Run C# tests              | `cd samples/book-app-project-cs && dotnet test Tests/`         |
| Full demo build           | `npm run release`                                              |

---

## Build (demo asset generation)

```bash
npm install          # install Node.js dependencies (first time only)
npm run release      # full pipeline: create tapes → generate VHS GIFs → verify GIFs
npm run release:ci   # CI-only: generate chapter header images
```

Individual steps:

```bash
npm run generate:headers   # rebuild chapter header images via Python script
npm run scan:demos         # scan for .tape files
npm run create:tapes       # write .tape files from templates
npm run generate:vhs       # render GIFs with VHS
npm run verify:gifs        # assert all expected GIFs exist
```

> VHS must be installed and on `$PATH` for GIF generation to succeed.

## Running the Primary Python Sample

```bash
cd samples/book-app-project

# Add a book
python book_app.py add "Clean Code" "Robert C. Martin" 2008

# List all books
python book_app.py list

# Search
python book_app.py search "Clean"

# Remove by ID
python book_app.py remove 1
```

## Tests (Python / pytest)

```bash
cd samples/book-app-project

# One-time setup (if pytest is not already installed)
pip install pytest

# Run all tests
pytest

# Run all tests with verbose output (recommended — shows each test name and result)
pytest -v

# Target a specific test file
pytest tests/test_books.py -v

# Run only tests whose name matches a keyword
pytest -v -k "test_add"
pytest -v -k "test_remove"

# Stop on first failure
pytest -x -v

# Show local variables on failure
pytest -v --tb=short
```

Expected passing output:

```
collected 34 items

tests/test_books.py::test_add_book PASSED
...
tests/test_books.py::test_list_books_returns_books PASSED

34 passed in ~1.0s
```

No additional pytest configuration is required beyond `pyproject.toml`.

### Persistence helper: `_write_json_atomic`

`books._write_json_atomic(path, records)` is the module-level function that performs the atomic JSON write used by `save_books()`. It:

1. Writes to `path + '.tmp'`
2. Renames over `path` via `os.replace()` (atomic on POSIX; best-effort on Windows)
3. On any `OSError`, removes the `.tmp` file and re-raises — the original `path` is never truncated

This helper is called inside `retry_with_backoff()` in `save_books()`. To test it in isolation, import and call it directly (see `test_write_json_atomic_creates_file` in `tests/test_books.py`).

## Lint (ruff)

**Tool:** [ruff](https://docs.astral.sh/ruff/) — fast Python linter (replaces flake8 + isort + pyupgrade).

```bash
# Install (dev dependency)
cd samples/book-app-project
pip install "ruff>=0.9,<1"   # or: pip install -e '.[dev]'

# Check — exit 0 = clean
ruff check .

# Check with readable output
ruff check . --output-format=concise

# Auto-fix all fixable findings
ruff check . --fix
```

### Rule set (configured in `pyproject.toml`)

| Prefix  | Ruleset        | Notes                                                               |
| ------- | -------------- | ------------------------------------------------------------------- |
| `E`/`W` | pycodestyle    | Style: whitespace, blank lines, imports                             |
| `F`     | pyflakes       | Correctness: unused imports, undefined names                        |
| `I`     | isort          | Import ordering                                                     |
| `UP`    | pyupgrade      | Modernise syntax (`list` not `List`, `X \| None` not `Optional[X]`) |
| `B`     | flake8-bugbear | Common bugs and design issues                                       |
| —       | `ANN`, `PTH`   | **excluded** — annotations optional; pathlib migration deferred     |

`E501` (line-too-long) is globally ignored; `ruff format` (formatter) is not yet enforced.

### What was fixed in ex14

`books.py` had 9 findings under the new rule set; 8 were auto-fixed by ruff:

| Finding                             | Rule           | Fix                                               |
| ----------------------------------- | -------------- | ------------------------------------------------- |
| `from typing import List, Optional` | UP035          | Removed — `list`/`X \| None` used directly        |
| `List[Book]` annotations            | UP006          | → `list[Book]`                                    |
| `Optional[Book]` annotation         | UP045          | → `Book \| None`                                  |
| `open(DATA_FILE, "r")`              | UP015          | → `open(DATA_FILE)` (mode `"r"` is the default)   |
| Import order                        | I001           | Sorted by ruff                                    |
| `_log()` line > 88 chars            | E501 (ignored) | Manually split into `payload =` + `logger.info()` |

### CI integration

`ruff check .` runs as a step in `.github/workflows/python-tests.yml` **before** pytest on every matrix Python version.

Locally, `python scripts/run-tests.py` runs lint then tests in one command.

## Resilience — atomic `save_books()`

`BookCollection.save_books()` writes via a temp file (`DATA_FILE + '.tmp'`) and renames it over `DATA_FILE` using `os.replace()`.

**Why it matters:** the previous `open(DATA_FILE, "w")` truncated the file immediately; a crash mid-write left an empty or partial file, destroying all book data.

**Failure contract:**

- If the write raises `OSError` (disk full, permission denied, …), the original `DATA_FILE` is **untouched**.
- The `.tmp` file is cleaned up before the error propagates.
- `os.replace()` is atomic on POSIX; on Windows it replaces in a single step with no window where both files are absent.

**Covered by:**

- `test_save_books_preserves_original_on_write_error` — monkeypatches `json.dump` to raise; asserts original content is unchanged.
- `test_save_books_no_tmp_file_left_after_error` — same setup; asserts `.tmp` is removed.

## Contract / boundary tests (`BookCollection`)

Contract tests pin the **current observable behaviour** at key boundaries so that intentional future changes are visible as explicit test updates. They live in the `# contract / boundary tests (Run Ex5)` section of `tests/test_books.py`.

### Pinned contracts

| Test                                                   | Boundary                            | Current behaviour                                                       | Rationale                                                                 |
| ------------------------------------------------------ | ----------------------------------- | ----------------------------------------------------------------------- | ------------------------------------------------------------------------- |
| `test_add_book_empty_title_is_stored`                  | `add_book(title="")`                | Accepted without raising                                                | No validation guard exists; pin so a future ValueError guard is visible   |
| `test_add_book_empty_author_is_stored`                 | `add_book(author="")`               | Accepted without raising                                                | Same as above for the author field                                        |
| `test_find_book_by_title_empty_string_returns_none`    | `find_book_by_title("")`            | Returns `None` (no match)                                               | Empty query must not accidentally match real books                        |
| `test_find_books_by_author_empty_string_returns_empty` | `find_books_by_author(\"\")`        | Returns `[]` (exact match — `\"\" == author` only when author is empty) | Pins exact-match contract; a future switch to substring would be explicit |
| `test_list_books_returns_live_reference`               | `list_books()` return value         | Returns the live internal list                                          | Callers must not mutate; documents encapsulation choice                   |
| `test_load_books_unknown_field_raises_type_error`      | `load_books()` with extra JSON keys | Raises `TypeError`                                                      | `Book(**b)` fails on unknown fields; no forward-compat guard today        |

### How to update a contract boundary

1. **Change the implementation** in `books.py`.
2. **Update the corresponding contract test** in the same PR with a comment explaining what changed and why.
3. **Update this table** to reflect the new behaviour.
4. If the change affects serialised data (e.g. new fields in `data.json`), update `dependency-notes.md` and the `ai-track-docs/SYSTEM-OVERVIEW.md` primary sample table.

## JavaScript Sample

```bash
cd samples/book-app-project-js
npm install
node book_app.js list
npm test            # runs tests/test_books.js via the package.json test script
```

## C# Sample

```bash
cd samples/book-app-project-cs
dotnet restore
dotnet run -- list
dotnet test Tests/
```

## Excluded Paths

Do **not** run builds or tests inside:

- `vendor/`
- `third_party/`
- paths registered as git submodules (see `.gitmodules` if present)
