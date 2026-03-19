# Build & Test Reference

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
pip install pytest          # one-time if not already installed
pytest                      # run all tests
pytest -v                   # verbose output
pytest tests/test_books.py  # target specific file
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
