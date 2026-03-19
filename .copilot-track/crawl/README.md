# .copilot-track/crawl

This directory holds configuration and notes for the **crawl phase** of the Copilot-track workflow: the iterative, evidence-driven process for shipping AI-assisted changes through pull requests.

---

## What Is a Crawl Phase?

The crawl phase is the lowest-risk, most observable step in an AI-assisted development track. Changes are small, focused, and always submitted through pull requests so a human reviewer can verify every AI decision before it lands.

Think of it as "show your work" mode: every PR must contain enough evidence for a reviewer to confirm the AI reasoned correctly.

---

## Chain PRs

A **chain PR** is a sequence of pull requests where each PR depends on — and is merged into — the previous one, rather than all targeting `main` directly.

```
main
 └── crawl/step-1   ← PR 1 (merged first)
      └── crawl/step-2  ← PR 2 (targets step-1 branch)
           └── crawl/step-3  ← PR 3 (targets step-2 branch)
```

### Why chain PRs?

| Benefit                 | Explanation                                                      |
| ----------------------- | ---------------------------------------------------------------- |
| Small reviewable diffs  | Each PR covers one logical change, not a week of work            |
| Clear rollback boundary | A bad step can be reverted without touching earlier work         |
| Incremental validation  | Tests and CI run at every step, catching regressions early       |
| Traceability            | The chain creates a permanent record of how the solution evolved |

### Branch naming convention

```
crawl/<topic>/<step-number>-<short-description>
# examples:
crawl/book-app/01-add-search
crawl/book-app/02-add-tests
crawl/book-app/03-refactor-storage
```

---

## Evidence in PRs

Every PR in a crawl chain must include evidence that the AI-suggested change is correct. Paste evidence directly into the PR description.

### Required evidence checklist

- [ ] **Intent** — one sentence explaining what this PR does and why
- [ ] **Copilot prompt used** — the exact prompt or command that produced the change (see [Prompt Usage](#prompt-usage) below)
- [ ] **Test output** — copy-paste of `pytest` (or equivalent) passing locally
- [ ] **Diff summary** — brief human explanation of what changed and what was left unchanged
- [ ] **Reviewer note** — call out any area where the AI output was adjusted manually, and why

### Example PR description

```markdown
## Intent

Add `search_by_author` method to `BookCollection` so users can filter books by author name.

## Copilot prompt

> @terminal explain the search method in books.py and add a search_by_author variant

## Test output
```

collected 6 items
tests/test_books.py::test_add_book PASSED
tests/test_books.py::test_search_by_author PASSED
6 passed in 0.12s

```

## Diff summary
- `books.py`: added `search_by_author(author)` (12 lines)
- `tests/test_books.py`: added 1 test covering exact and partial author match
- No other files changed

## Reviewer note
Copilot used `lower()` comparison; I verified it matches the existing `search()` style.
```

---

## Prompt Usage

Record the prompts that produced each change so future contributors can reproduce or adapt the AI's reasoning.

### Where to record prompts

- In the PR description (required — see evidence checklist above)
- In commit messages using the `copilot-prompt:` footer (optional, useful for `git log` tracing)

```
feat(books): add search_by_author method

Implements author-name filtering in BookCollection.

copilot-prompt: "add a search_by_author method following the same pattern as search()"
```

### Prompt quality tips

- Be specific about the file and function you want changed: `"in books.py, add..."` not `"add a method"`
- Reference existing patterns: `"following the same style as search()"` reduces hallucination
- Ask for tests in the same prompt when possible: `"and add a pytest test for it"`
- If the output needs manual correction, note what you changed and why in the PR

---

## Files in This Directory

| File        | Purpose                             |
| ----------- | ----------------------------------- |
| `README.md` | This file — crawl phase conventions |

## Related (ai-track-docs)

- [ai-track-docs/pr-hygiene.md](../../ai-track-docs/pr-hygiene.md) — PR body template, commit message conventions, and checklist

Add step-specific notes (e.g., `step-01-notes.md`) here as the crawl progresses.

---

## Related

- [ai-track-docs/SYSTEM-OVERVIEW.md](../../ai-track-docs/SYSTEM-OVERVIEW.md) — repo structure and conventions
- [ai-track-docs/build-test.md](../../ai-track-docs/build-test.md) — how to build and run tests locally
- [ai-track-docs/architecture.mmd](../../ai-track-docs/architecture.mmd) — Mermaid architecture diagram
- [ai-track-docs/pr-hygiene.md](../../ai-track-docs/pr-hygiene.md) — PR body template, commit message conventions, checklist
