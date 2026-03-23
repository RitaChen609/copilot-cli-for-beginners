# CI Baseline — `book-app-project`

## GitHub Actions (primary)

**Workflow file:** `.github/workflows/python-tests.yml`

Triggers on `push` and `pull_request` to `main` or any `learn/crawl/**` or `learn/walk/**` branch when files under `samples/book-app-project/**` change.

Matrix: Python **3.10** and **3.12** on `ubuntu-latest`.

Steps:

1. `actions/checkout@v4`
2. `actions/setup-python@v5` (matrix version)
3. `pip install "pytest>=9,<10" "ruff>=0.9,<1" "pytest-cov>=4,<7"`
4. Lint: `ruff check .`
5. Tests + coverage (hard gate): `pytest tests/ -v --tb=short --cov --cov-report=term-missing --cov-report=json` — fails if `fail_under=75` is breached
6. **Coverage soft-gate summary** (advisory): reads `coverage.json`, posts Markdown table to `$GITHUB_STEP_SUMMARY`; warns if < 85%; `continue-on-error: true` — **never blocks merges**

The workflow **only runs when relevant files change** — pushing doc-only changes to other paths does not trigger it.

---

## Local fallback script

**Script:** `samples/book-app-project/scripts/run-tests.py`

Mirrors the CI steps locally. Run from the repo root:

```bash
python samples/book-app-project/scripts/run-tests.py
```

Or from the project directory:

```bash
cd samples/book-app-project
python scripts/run-tests.py
```

Expected output:

```
Python 3.13.2 ...
Project: .../samples/book-app-project

>>> python -m pip install --quiet pytest>=9,<10
>>> python -m pytest tests/test_books.py -v --tb=short
...
16 passed in 0.12s

[PASS] All checks passed.
```

Exit code `0` = pass. Any non-zero = failure. Safe to use in shell chains:

```bash
python scripts/run-tests.py && echo "Ready to push"
```

---

## Quick pytest-only command (no script)

```bash
cd samples/book-app-project
pytest tests/ -v --tb=short
```

---

## Coverage soft-gate (Walk Ex10)

### What it does

After the hard-gate test run, an advisory step reads `coverage.json` and writes a Markdown table to the **GitHub Actions job summary**. The step uses `continue-on-error: true` so it never prevents a merge — it is informational only.

### Where to view the summary

**GitHub Actions UI:**

- Go to the **Actions** tab on the repository.
- Click the workflow run (e.g., _Python Tests_).
- Click a specific job (e.g., _pytest (Python 3.12)_).
- The coverage table appears in the **Summary** panel at the top of the job log, OR on the **Summary** tab of the run page.

### Threshold levels

| Gate                               | Threshold | Effect                                                        |
| ---------------------------------- | --------- | ------------------------------------------------------------- |
| Hard (pyproject.toml `fail_under`) | 75%       | Fails the `Run tests with coverage` step — blocks merge       |
| Soft (job summary)                 | 85%       | Posts a ⚠️ advisory warning in the summary — **never blocks** |

### Local simulation

```bash
cd samples/book-app-project
pytest tests/ -q --cov --cov-report=json
python scripts/cov_summary.py
```

Expected output (current baseline — 32 tests, walk exercise chain):

```
## Coverage report
| File | Stmts | Miss | Cover |
| ---- | ----: | ---: | ----: |
| books.py | 90 | 7 | 92% |
| utils.py | 36 | 14 | 61% |
| TOTAL | 126 | 21 | 83.3% |

WARNING: 83.3% below advisory target 85% (advisory - merge not blocked)
```

The warning is expected — 83% is above the 75% hard gate and the merge is not blocked. To clear the advisory warning, add tests for the uncovered lines in `utils.py`.

### Rollback

Remove the `Coverage soft-gate summary` step from `.github/workflows/python-tests.yml` and delete `scripts/cov_summary.py`. The hard-gate step and all other CI steps are unaffected.

## Current test count

| Suite                    | Tests  | Last run                       |
| ------------------------ | ------ | ------------------------------ |
| `tests/test_books.py`    | 25     | 2026-03-20, 25 passed          |
| `tests/test_contract.py` | 7      | 2026-03-20, 7 passed           |
| **Total**                | **32** | 2026-03-20, 32 passed in 0.63s |

---

## Adding new tests

1. Add test functions to `tests/test_books.py`.
2. Run `pytest tests/test_books.py -v` locally.
3. The CI workflow picks them up automatically on next push — no workflow changes needed.

---

## Run Ex10 — CI/CD Baseline reliability improvements

**Goal:** Reduce delivery friction and flaky failures without touching application code.

### Improvements applied

Two reliability improvements were made to `.github/workflows/python-tests.yml`, plus one to `arch-validate.yml`.

#### 1. pip dependency caching (`cache: "pip"`)

`actions/setup-python@v5` gained a built-in `cache:` key in v4+.  
Setting `cache: "pip"` with `cache-dependency-path` pointing at `pyproject.toml` makes Actions cache the pip download cache between runs:

```yaml
- name: Set up Python ${{ matrix.python-version }}
  uses: actions/setup-python@v5
  with:
    python-version: ${{ matrix.python-version }}
    cache: "pip"
    cache-dependency-path: "samples/book-app-project/pyproject.toml"
```

**Why it helps:**

- Eliminates re-downloading packages on every run
- Removes PyPI network availability as a source of flaky failures
- Speeds up each matrix job

#### 2. Concurrency group + cancel-in-progress

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
```

Added to both `python-tests.yml` and `arch-validate.yml`.

**Why it helps:**

- Rapid consecutive pushes to the same branch no longer queue up multiple full matrix runs
- Only the latest push runs to completion — older pending runs are cancelled automatically
- Reduces wasted CI minutes and queue pressure during active development

#### Bundled improvements (zero additional risk)

| Change                                | Effect                                                               |
| ------------------------------------- | -------------------------------------------------------------------- |
| `fail-fast: false` on matrix strategy | All 4 cells always complete; one flaky cell no longer kills siblings |
| `timeout-minutes: 10` on job          | Prevents a hung job from consuming the default 6-hour allocation     |

---

### Before / after — estimated per-push timing

| Scenario                          | Before                       | After (cache warm)                         |
| --------------------------------- | ---------------------------- | ------------------------------------------ |
| pip install per job               | ~25–35 s                     | ~2–5 s                                     |
| 4 matrix jobs total pip overhead  | ~100–140 s                   | ~8–20 s                                    |
| Rapid double-push (2 runs queued) | Both run fully (~8 min each) | Older run cancelled, only latest completes |
| Hung job drain                    | Up to 6 hours                | Max 10 minutes                             |

> **Note:** First-run timing is the same as before (cold cache, packages must download). Savings appear from the second run onward on the same branch.

---

### Rollback

Each improvement can be reverted independently:

| Improvement           | Rollback                                                                               |
| --------------------- | -------------------------------------------------------------------------------------- |
| pip caching           | Remove `cache: "pip"` and `cache-dependency-path:` lines from the `Set up Python` step |
| Concurrency group     | Remove the `concurrency:` block from the workflow top-level                            |
| `fail-fast: false`    | Remove the line (default is `fail-fast: true`)                                         |
| `timeout-minutes: 10` | Remove the line (GitHub default is 360 min)                                            |

Full rollback (revert the commit): `git revert <commit-sha>`

None of these changes touch application code or test logic — rollback carries zero risk of functional regression.

---

### Validation checklist

- [ ] Push to `learn/run/rita-ex10-ci-baseline` → Actions tab shows "Python Tests" run
- [ ] Check that pip install step shows "Cache restored" on second run
- [ ] Confirm all 4 matrix cells complete (`fail-fast: false` — no early cancellation on pass)
- [ ] Push two commits in rapid succession → only the newer run completes; older shows "Cancelled"
- [ ] All 55 tests pass, 96% coverage, ruff clean
