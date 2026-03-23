# System Overview

## Purpose

**GitHub Copilot CLI for Beginners** is an open-source educational course (MIT, Microsoft) that teaches developers how to use GitHub Copilot CLI for AI-assisted terminal workflows. It is not a deployable application — it is a structured collection of Markdown lessons, runnable code samples, and demo scripts.

## Repository Layout

```
copilot-cli-for-beginners/
├── 00-quick-start/            # Chapter 0 – zero-to-first-command
├── 01-setup-and-first-steps/  # Chapter 1 – installation & orientation
├── 02-context-conversations/  # Chapter 2 – context & multi-turn chat
├── 03-development-workflows/  # Chapter 3 – code review, debug, test-gen
├── 04-agents-custom-instructions/ # Chapter 4 – custom agents
├── 05-skills/                 # Chapter 5 – skill templates
├── 06-mcp-servers/            # Chapter 6 – MCP server integration
├── 07-putting-it-together/    # Chapter 7 – capstone
├── appendices/                # Reference material
├── samples/
│   ├── book-app-project/      # PRIMARY sample: Python CLI book app
│   ├── book-app-project-cs/   # C# variant
│   ├── book-app-project-js/   # JavaScript variant
│   ├── book-app-buggy/        # Intentional bugs for Ch 03 exercises
│   ├── buggy-code/            # Security-focused bonus samples
│   ├── agents/                # Agent template examples
│   ├── skills/                # Skill template examples
│   └── mcp-configs/           # MCP server config examples
└── ai-track-docs/             # AI-agent reference docs (this folder)
```

## Primary Sample Application

All primary exercises reference `samples/book-app-project/` — a Python CLI book-collection app.

| File                  | Role                                                                                  |
| --------------------- | ------------------------------------------------------------------------------------- |
| `books.py`            | Core `BookCollection` class; add, remove, search, get-all                             |
| `book_app.py`         | CLI entry point (argparse)                                                            |
| `utils.py`            | Display helpers — `print_menu`, `print_books`, `get_book_details`, etc. (no file I/O) |
| `resilience.py`       | `retry_with_backoff()` — exponential-backoff retry wrapper for `save_books()`         |
| `data.json`           | Persistent storage for book records                                                   |
| `tests/test_books.py` | pytest-based test suite                                                               |
| `pyproject.toml`      | Project metadata and pytest config                                                    |

## Tech Stack

| Layer                     | Technology                          |
| ------------------------- | ----------------------------------- |
| Primary sample language   | Python 3                            |
| Test framework            | pytest                              |
| Demo tooling              | VHS (`.tape` files → animated GIFs) |
| Build scripts             | Node.js (npm scripts)               |
| Agent/skill customization | VS Code `.github/` YAML/Markdown    |

## Languages & Entry Points

| Language             | Entry Point                               | Purpose                                       |
| -------------------- | ----------------------------------------- | --------------------------------------------- |
| Python 3             | `samples/book-app-project/book_app.py`    | Primary sample — interactive CLI book manager |
| JavaScript (Node.js) | `samples/book-app-project-js/book_app.js` | JS variant of the same app                    |
| C#                   | `samples/book-app-project-cs/Program.cs`  | C# variant of the same app                    |
| Markdown             | `00-*/README.md` … `07-*/README.md`       | Course lessons (no runtime entry point)       |
| Node.js (build)      | `package.json` → `npm run release`        | Build pipeline: `.tape` → VHS → animated GIF  |

## Test Approach

| Sample        | Test file                                                  | Runner           | Notes                                                                                                                                                                                                                                                                                                   |
| ------------- | ---------------------------------------------------------- | ---------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Python        | `samples/book-app-project/tests/test_books.py`             | pytest           | `autouse` fixture redirects `DATA_FILE` to `tmp_path`; tests are fully isolated from `data.json`. 34 tests covering `BookCollection`, `utils` helpers, structured logging, resilience/retry, and `_write_json_atomic`. Total coverage: 96 % (`books.py` 94 %, `utils.py` 100 %, `resilience.py` 100 %). |
| JavaScript    | `samples/book-app-project-js/tests/test_books.js`          | Node test runner | Mirrors Python coverage.                                                                                                                                                                                                                                                                                |
| C#            | `samples/book-app-project-cs/Tests/BookCollectionTests.cs` | `dotnet test`    | xUnit-style.                                                                                                                                                                                                                                                                                            |
| Build tooling | —                                                          | —                | No automated tests for npm scripts or lesson Markdown.                                                                                                                                                                                                                                                  |

Run the Python suite:

```bash
cd samples/book-app-project
pytest -v
```

## Low-Risk Modules for Modification

The following three modules are safe starting points for crawl-phase changes. None touches shared infrastructure or CI.

### 1. `samples/book-app-project/utils.py`

Pure display helpers only: `print_menu()`, `print_books()`, `get_book_details()`. No business logic, no persistence.

- **Why low-risk:** The pytest suite never imports `utils.py` — changes here cannot break any passing test. The worst outcome is a cosmetic formatting difference visible only when running the app interactively.
- **Verify assumption:** `grep -r "import utils" samples/book-app-project/` should return only `book_app.py`. If a test file imports it, re-evaluate.

### 2. `samples/book-app-project/books.py` → `find_by_author()` method (lines ~70–72)

A single-line list comprehension added at the bottom of `BookCollection`. No existing test exercises it.

- **Why low-risk:** Self-contained, no I/O of its own. Adding or tightening the logic (e.g., partial-match support) only requires adding a new test — it can't regress existing ones.
- **Verify assumption:** `grep "find_by_author" samples/book-app-project/tests/test_books.py` should return nothing. If a test already covers it, treat it as medium-risk.

### 3. `ai-track-docs/build-test.md`

Documentation file, not executed by any pipeline step.

- **Why low-risk:** Editing it changes nothing at runtime. The only risk is introducing inaccurate instructions.
- **Verify assumption:** `grep -r "build-test" .github/` — if a CI workflow references this file directly, treat edits with care.

---

### Recommendation: start with `samples/book-app-project/utils.py`

**Rationale:**

1. **Zero test coupling** — pytest imports only from `books.py`; `utils.py` is never in scope during `pytest`.
2. **No side effects** — every function is pure print/input; you cannot corrupt `data.json`.
3. **Realistic exercise** — `utils.py:print_books()` and `book_app.py:show_books()` are slightly inconsistent (one uses emoji `📖 ✅`, the other uses plain `✓ `). Harmonising them is a concrete, reviewable crawl-step.
4. **Fast feedback loop** — run `python book_app.py` and the diff is immediately visible; no test infrastructure needed.

**Assumptions to verify before editing:**

- `utils.py` is not imported by any test file: `grep -rn "import utils" samples/book-app-project/tests/`
- No other sample variant imports from the Python `utils.py` directly: `grep -rn "from utils" samples/`

## Key Conventions

- **Do not fix intentional bugs** in `samples/book-app-buggy/` or `samples/buggy-code/` — they exist for learner exercises.
- **Do not modify submodules or vendor folders** (see `.github/instructions/exclude-submodules.instructions.md`).
- Bash examples in lessons must be copy-paste ready.
- Tone is friendly, encouraging, and beginner-accessible — explain AI/ML jargon when used.
- Adding a chapter requires updating `README.md` course table.
