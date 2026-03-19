# Build & Test Reference

## Quick Reference

| Task                      | Command                                                        |
| ------------------------- | -------------------------------------------------------------- |
| Run all Python tests      | `cd samples/book-app-project && pytest -v`                     |
| Run one test file         | `cd samples/book-app-project && pytest tests/test_books.py -v` |
| Run tests matching a name | `cd samples/book-app-project && pytest -v -k "test_add"`       |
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
collected 5 items

tests/test_books.py::test_add_book PASSED
tests/test_books.py::test_mark_book_as_read PASSED
tests/test_books.py::test_mark_book_as_read_invalid PASSED
tests/test_books.py::test_remove_book PASSED
tests/test_books.py::test_remove_book_invalid PASSED

5 passed in 0.XXs
```

No additional pytest configuration is required beyond `pyproject.toml`.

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
