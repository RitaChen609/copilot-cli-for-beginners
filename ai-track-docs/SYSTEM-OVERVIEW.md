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

| File                  | Role                                                      |
| --------------------- | --------------------------------------------------------- |
| `books.py`            | Core `BookCollection` class; add, remove, search, get-all |
| `book_app.py`         | CLI entry point (argparse)                                |
| `utils.py`            | Shared helpers (file I/O, formatting)                     |
| `data.json`           | Persistent storage for book records                       |
| `tests/test_books.py` | pytest-based test suite                                   |
| `pyproject.toml`      | Project metadata and pytest config                        |

## Tech Stack

| Layer                     | Technology                          |
| ------------------------- | ----------------------------------- |
| Primary sample language   | Python 3                            |
| Test framework            | pytest                              |
| Demo tooling              | VHS (`.tape` files → animated GIFs) |
| Build scripts             | Node.js (npm scripts)               |
| Agent/skill customization | VS Code `.github/` YAML/Markdown    |

## Key Conventions

- **Do not fix intentional bugs** in `samples/book-app-buggy/` or `samples/buggy-code/` — they exist for learner exercises.
- **Do not modify submodules or vendor folders** (see `.github/instructions/exclude-submodules.instructions.md`).
- Bash examples in lessons must be copy-paste ready.
- Tone is friendly, encouraging, and beginner-accessible — explain AI/ML jargon when used.
- Adding a chapter requires updating `README.md` course table.
