## Contributing

[fork]: https://github.com/RitaChen609/copilot-cli-for-beginners/fork
[pr]: https://github.com/RitaChen609/copilot-cli-for-beginners/compare

Hi there! We're thrilled that you'd like to contribute to this project. Your help is essential for keeping it great.

Contributions to this project are [released](https://help.github.com/articles/github-terms-of-service/#6-contributions-under-repository-license) to the public under the [project's open source license](LICENSE).

Please note that this project is released with a [Contributor Code of Conduct](CODE_OF_CONDUCT.md). By participating in this project you agree to abide by its terms.

---

## Walk Track — Plan-First, Evidence-Backed Workflow

This repo uses a structured **Walk track** for exercises that go beyond the basic Crawl steps. The workflow is designed to be used with GitHub Copilot CLI and VS Code Copilot Chat.

### Branching Strategy

All Walk exercise branches follow this convention:

```
learn/walk/<github-username>-ex<N>-<short-name>
```

Branches chain sequentially — each exercise branches from the previous one:

```
learn/crawl/.../ex15-resilience-tests   ← Crawl final branch
  └─ learn/walk/rita-ex1-repo-orientation
       └─ learn/walk/rita-ex2-coverage-baseline
            └─ learn/walk/rita-ex3-small-refactor
                 └─ ...
```

**PR base = previous exercise branch.** This keeps each diff small and focused on exactly one exercise's changes.

### PR Template

Every Walk exercise PR must include:

```
Title: GHCP -- Walk: <ex#> <name>

Summary
- What changed and why
- Plan: <inline summary or link>
- Files/paths touched

Evidence
- Tests/logs/metrics: <commands + output>
- Coverage: <percentage or contract evidence>

Risk & Rollback
- Risk: low / medium / high
- Rollback: revert <commit SHA> or toggle <flag>

Review Focus
- Key areas for reviewer attention
- Verification steps the reviewer can run

Track
- Level: Walk
- Exercise: <ex#>
```

### Working with GitHub Copilot

Use Copilot CLI or VS Code Copilot Chat to:

1. **Plan first** — ask Copilot to list files to change and reason before writing any code.
2. **Generate diffs file-by-file** — review each diff before accepting.
3. **Run evidence commands** — capture `pytest`, `ruff`, and coverage output before opening a PR.
4. **Include evidence in the PR** — paste command output directly into the PR body.

For a ready-to-paste onboarding prompt, see [`docs/onboarding-walk.md`](docs/onboarding-walk.md).

### Local Quality Gates

Run these from `samples/book-app-project/` before every PR:

```bash
# Lint
ruff check .

# Tests + coverage (must reach 75 % threshold)
pytest tests/ --cov --cov-report=term-missing

# Architecture diagram validation (from repo root)
python scripts/validate-arch.py
```

All three must exit 0 before opening a PR.
