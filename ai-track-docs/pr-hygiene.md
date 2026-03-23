# PR Hygiene — Crawl Track

A PR that a reviewer can approve in five minutes beats one they spend thirty minutes decoding.
This document defines the **PR body template** and **commit message conventions** used in the crawl track.

---

## PR Body Template

Paste this into every crawl-track PR and fill in each section.

````markdown
## Summary

One sentence: what changed and why.
Bullet list of files/modules touched (no prose padding).

## Review Focus

> Tell the reviewer exactly where to look and what to verify.

- **`<file>`** — `<what changed>`: confirm `<specific invariant>`.
- **`<file>`** — `<what changed>`: confirm `<specific invariant>`.

## Risks

| Risk            | Likelihood       | Impact           | Mitigation        |
| --------------- | ---------------- | ---------------- | ----------------- |
| <describe risk> | low / med / high | low / med / high | <what reduces it> |

## Verification Steps

Exact, copy-paste commands. The reviewer should be able to run these without reading any other doc.

```bash
cd samples/book-app-project
pytest tests/test_books.py -v --tb=short
# expected: N passed in X.XXs
```
````

## Rollback

```bash
git revert <commit-sha>   # or: git reset --hard <prev-sha> (force-push only on personal branches)
```

Revert is safe here because: <reason — additive change, no schema migration, etc.>.

````

---

## Filled Example — ex10 CI Baseline (retrospective)

> This is what PR #11 would look like under the new template.

---

**Title:** `Copilot Track — Crawl: ex10 CI Baseline`

---

## Summary

Add GitHub Actions CI workflow and a local fallback script so the test suite runs automatically on every relevant push.

- `.github/workflows/python-tests.yml` — matrix CI: Python 3.10 + 3.12 on `ubuntu-latest`
- `samples/book-app-project/scripts/run-tests.py` — local mirror of CI steps, exit-code contract
- `ai-track-docs/ci-baseline.md` — workflow docs and quick reference

## Review Focus

- **`.github/workflows/python-tests.yml`** — `paths:` filter: confirm it covers `samples/book-app-project/**` so unrelated doc changes do **not** trigger runs.
- **`python-tests.yml` → `pip install` step**: version pin is `"pytest>=9,<10"` — confirm it matches `pyproject.toml` dependency.
- **`scripts/run-tests.py`** — exit-code contract: confirm `sys.exit(result.returncode)` propagates pytest's exit code correctly.

## Risks

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| Workflow runs on every push, inflating CI quota | low | low | `paths:` filter limits triggers to relevant file changes |
| Local script hides pip stderr causing false-pass | low | med | Script prints explicitly on failure; pytest non-zero propagated via `sys.exit` |
| Matrix Python version drifts from local (3.13.2) | med | low | Tests use no version-specific APIs; `--tb=short` exposes version-specific failures clearly |

## Verification Steps

```bash
# Local
cd samples/book-app-project
python scripts/run-tests.py
# expected: [PASS] All checks passed.

# Or direct pytest
pytest tests/test_books.py -v --tb=short
# expected: 16 passed in 0.12s
````

## Rollback

```bash
git revert 88b593c
```

Safe: all three files are additive. No application logic was modified. Reverting removes CI and the local script but leaves the test suite intact.

---

## Commit Message Conventions

### Current practice (what was used through ex10)

```
ghcp(crawl): ex10 CI baseline and local script fallback
```

**Gaps:**

- `ghcp` is not a standard conventional-commit type; tools like `commitlint`, `semantic-release`, and `git log --grep` won't recognise it.
- The subject doubles as the only context — no body to explain _why_, no footer for traceability.
- No `!` breaking-change marker convention defined.

### Proposed improvement

Use [Conventional Commits](https://www.conventionalcommits.org/) with a crawl-track footer:

```
<type>(<scope>): <imperative subject, ≤72 chars>

<optional body: why, not what — what is in the diff>

track: crawl/ex<N>
copilot-prompt: "<prompt that produced this change>"
```

**Types used in this track:**

| Type       | When to use                                      |
| ---------- | ------------------------------------------------ |
| `feat`     | New functionality visible to users of the module |
| `fix`      | Corrects a bug                                   |
| `refactor` | Code restructure with no behaviour change        |
| `test`     | Adds or updates tests only                       |
| `docs`     | Documentation-only change                        |
| `ci`       | CI/CD workflow changes                           |
| `chore`    | Maintenance (deps, config, ignore files)         |

### Retroactive rewrites — ex10 example

**Before:**

```
ghcp(crawl): ex10 CI baseline and local script fallback
```

**After:**

```
ci(book-app): add GitHub Actions workflow and local test runner

Matrix: Python 3.10 + 3.12 on ubuntu-latest.
Triggered only when samples/book-app-project/** changes (paths filter).
Local script (scripts/run-tests.py) mirrors CI steps; propagates pytest
exit code so it is safe in shell chains.

track: crawl/ex10
```

### Other retroactive examples

| Exercise          | Before                                                         | After                                                            |
| ----------------- | -------------------------------------------------------------- | ---------------------------------------------------------------- |
| ex3 tiny refactor | `ghcp(crawl): ex3 tiny refactor — extract _book_status_label`  | `refactor(utils): extract _book_status_label helper`             |
| ex5 validation    | `ghcp(crawl): ex5 minimal validation — extract _validate_year` | `refactor(utils): extract _validate_year input helper`           |
| ex9 logging       | `ghcp(crawl): ex9 structured logging — JSON log …`             | `feat(books): add structured JSON logging to BookCollection ops` |

---

## Checklist — Before Opening a PR

- [ ] Subject ≤ 72 chars, imperative mood (`add`, `fix`, `extract` — not `added`, `fixing`)
- [ ] Body explains _why_, not _what_ (git diff already shows what)
- [ ] `track: crawl/ex<N>` footer present
- [ ] PR body: all four sections filled (Summary, Review Focus, Risks, Verification Steps)
- [ ] Verification steps are copy-paste runnable from repo root
- [ ] Rollback command is a single `git revert <sha>` where possible

---

## Related

- [.copilot-track/crawl/README.md](../.copilot-track/crawl/README.md) — chain PR conventions and evidence checklist
- [ai-track-docs/ci-baseline.md](ci-baseline.md) — CI workflow reference

---

## Walk Track — PR Hygiene (Walk Ex11)

The Walk track formalises the PR body as a **machine-readable template** committed to `.github/PULL_REQUEST_TEMPLATE.md`. GitHub pre-fills the PR body with this template whenever a PR is opened in the browser or via `gh pr create`.

### Template sections

| Section                | Purpose                                        | Required? |
| ---------------------- | ---------------------------------------------- | --------- |
| **Summary**            | One sentence + bullet list of files touched    | ✅        |
| **Review Focus**       | 3–5 bullets pointing to exact file+invariant   | ✅        |
| **Verification Steps** | Copy-paste commands a reviewer can run locally | ✅        |
| **Risk & Rollback**    | Risk table + single `git revert` command       | ✅        |
| **Track**              | Walk exercise number, branch, base, commit SHA | ✅        |

### Review Focus — writing guide

Good focus bullets answer "what should the reviewer _check_, not just _read_?":

```markdown
# ✅ Good

- **`books.py` `load_books`** — 3 new `_log` calls: confirm each exception
  branch (ok / file_not_found / corrupt) emits the correct `status` field.

# ❌ Too vague

- Look at books.py — I added some logging.
```

**Formula:** `**\`<file>\` \`<function/section>\`\*\* — \`<change>\`: confirm \`<invariant>\`.`

### Verification Steps — writing guide

Rules:

1. Start from a clean directory state — don't assume what the reviewer has installed.
2. Every command must be copy-paste runnable from repo root or `cd samples/book-app-project`.
3. State the **expected output** (test count, coverage %, ruff result).
4. Add exercise-specific steps _after_ the standard quality-gate block.

Standard quality-gate block (always include):

```bash
cd samples/book-app-project
pip install -e ".[dev]"
ruff check .              # expected: All checks passed!
pytest tests/ --cov --cov-report=term-missing
# expected: N passed, TOTAL ≥ 75%
```

### Rollback — writing guide

- Prefer `git revert <sha>` (creates a new commit, safe on shared branches).
- Explain _why_ revert is safe: "additive only", "no schema migration", "no data.json format change", etc.
- If the rollback requires more than one command, list them sequentially.

### Retrospective example — Ex10 (CI Soft Gate)

> PR #26, commit `106eb6e`

---

**Title:** `GHCP -- Walk: Ex10 CI/CD Baseline (Coverage Soft Gate)`

**Summary**

Add a non-blocking coverage soft-gate to CI. After the existing hard-gate test run, a new advisory step reads `coverage.json` and writes a Markdown table to `$GITHUB_STEP_SUMMARY`, warning if < 85% but never blocking merges (`continue-on-error: true`).

- `.github/workflows/python-tests.yml` — expand discovery to `tests/`, add `--cov-report=json`, add soft-gate step
- `samples/book-app-project/scripts/cov_summary.py` — local simulation script
- `ai-track-docs/ci-baseline.md` — threshold table, where-to-view instructions, rollback

**Review Focus**

- **`.github/workflows/python-tests.yml` soft-gate step** — `continue-on-error: true` is present: confirm the step can never block a merge even if the Python inline script raises an exception.
- **`python-tests.yml` `if: always()`** — confirm the summary step runs even when the test step fails, so evidence is always posted.
- **`scripts/cov_summary.py` SOFT_THRESHOLD** — value is `85`; confirm the comparison is `<` (not `<=`) so exactly 85% is a pass, not a warning.
- **`python-tests.yml` test discovery** — `tests/` (not `tests/test_books.py`): confirm contract tests are now included in CI.
- **`ci-baseline.md` gate levels table** — two rows (75% hard, 85% soft); confirm descriptions are accurate.

**Verification Steps**

```bash
cd samples/book-app-project

pip install -e ".[dev]"
ruff check .
# expected: All checks passed!

pytest tests/ -q --cov --cov-report=term-missing --cov-report=json
# expected: 32 passed, TOTAL 83%

python scripts/cov_summary.py
# expected: table + "WARNING: 83.3% below advisory target 85% (advisory — merge not blocked)"
```

**Risk & Rollback**

| Risk                                       | Likelihood | Impact | Mitigation                                                                       |
| ------------------------------------------ | ---------- | ------ | -------------------------------------------------------------------------------- |
| `coverage.json` missing (test step failed) | low        | none   | `if: always()` + `continue-on-error: true` + `FileNotFoundError` guard in script |

```bash
git revert 106eb6e
# Safe: continue-on-error step is purely additive. No application code changed.
```

---

### Walk track checklist — updated

- [ ] Subject ≤ 72 chars, imperative mood
- [ ] Body uses all 5 Walk template sections (Summary, Review Focus, Verification Steps, Risk & Rollback, Track)
- [ ] Review Focus has 3–5 bullets, each naming a specific file + invariant
- [ ] Verification steps include the standard quality-gate block (`ruff`, `pytest --cov`)
- [ ] Expected output stated for every command
- [ ] Rollback is `git revert <sha>` with a reason
- [ ] Track footer has exercise number, branch, base branch, commit SHA
- [ ] `python scripts/validate-arch.py` passes (if arch diagram was touched)
- [ ] gitleaks CI job green (no new secrets outside allowlist)

---

## Run Track — PR Hygiene (Run Ex11)

The Run track adds a systematic **AI / Reviewer Checklist** and a **Findings & Responses** section to the PR body template. These two sections close the gap between "PR written" and "PR reviewed" by making the author walk through five risk domains before any human reviewer looks at the code.

The template lives in `.github/PULL_REQUEST_TEMPLATE.md` (upgraded from Walk track in Run Ex11).

---

### New sections

#### AI / Reviewer Checklist

Five domains, each represented as a checkbox group:

| Domain            | What to check                                                                 |
| ----------------- | ----------------------------------------------------------------------------- |
| **Correctness**   | Logic changes have tests; edge cases covered; no silent failures              |
| **Test Coverage** | New paths tested; hard-gate (75%) not dropped; brittle assertions replaced    |
| **Security**      | No secrets; no unvalidated external input; gitleaks scan clean                |
| **Performance**   | No O(n²) loop added; timing log records show no regression; benchmarks stable |
| **Documentation** | Relevant `ai-track-docs/` doc updated; Run ExN validation section added       |

**Workflow:** Author walks through the checklist before opening the PR. Any box that cannot be ticked triggers a code change or an explicit note explaining why it is N/A.

#### Findings & Responses

A bulleted list of every non-trivial checklist finding with the action taken:

```markdown
## Findings & Responses

- **[Test Coverage] Finding**: `test_add_book_emits_log` asserted `len(log_records)==1`
  but after `save_books` started emitting, the count became 2.
  → **Response**: Replaced `len` assertion with `op`-field filter; test now
  future-proof against additional log records from other operations.

- **[Security] Finding**: No new external inputs introduced.
  → **Response**: N/A — checklist passes.
```

If every domain passes cleanly, write: `No findings — all checklist items passed.`

---

### Writing guide — Findings & Responses

- **One bullet per distinct finding.** Do not bundle unrelated observations.
- **Format:** `**[Domain] Finding**: <description>  →  **Response**: <action taken or reasoning>.`
- **Be specific:** name the file, function, and line count affected. Reviewers use this to verify the fix.
- **Document tradeoffs:** if two valid approaches exist and you chose one, explain why.

---

### Retrospective example — Run Ex11 (this exercise)

> Applied to PR #42, commit `<sha>`

**Review Focus**

- **`.github/PULL_REQUEST_TEMPLATE.md` — new checklist section**: confirm `continue-on-error` is NOT present (template is a human checklist, not CI automation).
- **`.github/PULL_REQUEST_TEMPLATE.md` — Track footer**: confirm wording updated from "Walk" to "Run".
- **`ai-track-docs/pr-hygiene.md` — Run Ex11 section**: confirm it explains both new sections, includes the writing guide, and the retrospective example is filled in.

**AI / Reviewer Checklist — Run Ex11 self-assessment**

| Domain        | Finding                                                                                | Response |
| ------------- | -------------------------------------------------------------------------------------- | -------- |
| Correctness   | Template is a doc-only change; no logic to test. All existing tests unaffected.        | ✅ Pass  |
| Test Coverage | No code changed; 55 tests still pass, 96% coverage.                                    | ✅ Pass  |
| Security      | No secrets or external inputs. Template comments contain no credentials.               | ✅ Pass  |
| Performance   | Doc-only; no runtime code path altered.                                                | ✅ Pass  |
| Documentation | `pr-hygiene.md` updated with Run Ex11 section. No new terms requiring GLOSSARY update. | ✅ Pass  |

**Findings & Responses** — No findings — all checklist items passed.

---

### Run track checklist — full

- [ ] Subject ≤ 72 chars, imperative mood
- [ ] Body uses all 7 Run template sections (Summary, Review Focus, Verification Steps, Risk & Rollback, AI/Reviewer Checklist, Findings & Responses, Track)
- [ ] Review Focus has 3–5 bullets, each naming a specific file + invariant
- [ ] Verification steps include the standard quality-gate block (`ruff`, `pytest --cov`)
- [ ] Expected output stated for every command
- [ ] AI / Reviewer Checklist — all 5 domains checked or explicitly N/A
- [ ] Findings & Responses — every non-trivial finding documented with action taken
- [ ] Rollback is `git revert <sha>` with a reason
- [ ] Track footer has exercise number, branch, base branch, commit SHA
- [ ] `python scripts/refresh-arch.py --check` passes (if source imports changed)
- [ ] gitleaks CI job green (no new secrets outside allowlist)
