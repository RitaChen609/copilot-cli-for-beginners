# Security Notes — `samples/book-app-project`

Last reviewed: 2026-03-23

---

## Findings summary

| #   | Severity | Finding                                                                   | Status                                                           |
| --- | -------- | ------------------------------------------------------------------------- | ---------------------------------------------------------------- |
| 1   | Low      | `data.json` committed to source control                                   | Accepted — intentional sample data; documented below             |
| 2   | Info     | No private key / cert patterns in `.gitignore`                            | Remediated — patterns added                                      |
| 3   | Info     | Python venv directories not in `.gitignore`                               | Remediated — `.venv/`, `venv/`, `env/` added                     |
| 4   | Info     | `.pytest_cache/` not in `.gitignore`                                      | Remediated — added                                               |
| 5   | None     | No hardcoded secrets, tokens, or passwords found in source                | Clean                                                            |
| 6   | Medium   | Stripe test API key hardcoded in `samples/buggy-code/`                    | Justified ignore — intentional teaching artifact; see §Finding 6 |
| 7   | Info     | No automated secret scanner in CI                                         | Remediated (Walk Ex8) — gitleaks added; see §Secret Scanning     |
| 8   | Medium   | `load_books` crashes on unknown JSON fields (unhandled `TypeError`)       | Remediated (Run Ex8) — TypeError guard added; see §Run Ex8       |
| 9   | Info     | CI workflows (`python-tests`, `secret-scan`) miss `learn/run/**` branches | Remediated (Run Ex8) — `learn/run/**` trigger added              |
| 10  | Info     | CI installs `pytest-cov>=4,<7` after local was upgraded to `>=7,<8`       | Remediated (Run Ex8) — CI pin synced; see §Run Ex8               |

---

## Finding 1 — `data.json` committed (accepted risk)

**File:** `samples/book-app-project/data.json`

**Observation:** The persistence file is committed to the repository. It contains book records (title, author, year, read status) — no PII or credentials.

**Why this is intentional here:** This is an educational sample. Committing `data.json` gives learners a working starting state without any setup step.

**Risk pattern to know:** If you copy this pattern into a real application, `data.json` (or any local persistence file) **must** be added to `.gitignore` to avoid accidentally committing user data. The correct production pattern:

```gitignore
# In a real app — keep the file local only
data.json
*.json.local
```

**Action for this repo:** No change — the committed file is intentional sample data.

---

## Remediation — `.gitignore` additions (applied)

The root `.gitignore` was updated to block the following categories that were previously missing:

### Private keys & certificates

```gitignore
*.pem
*.key
*.p12
*.pfx
*.cer
*.crt
secrets/
.secrets
.secret
*_secret*
*_credentials*
```

### Python virtual environments

```gitignore
.venv/
venv/
env/
*.egg-info/
```

These directories can contain pip's credential store (`keyring`) and cached auth tokens. They should never be committed.

### pytest cache

```gitignore
.pytest_cache/
```

Contains test run metadata. No secrets risk but should not be committed.

---

## No secrets found in production code

A search across all source files (`books.py`, `utils.py`, `book_app.py`, `tests/test_books.py`, and all `ai-track-docs/`) found **no hardcoded secrets, API keys, passwords, tokens, or credentials**.

Search command used (PowerShell):

```powershell
Get-ChildItem -Recurse -Include "*.py","*.js","*.cs","*.json" `
  samples/book-app-project,samples/book-app-project-js,samples/book-app-project-cs |
  Select-String -Pattern "api_key|apikey|password|secret|token|sk_test|private_key"
```

Result: **zero matches** in production sample directories.

---

## Finding 6 — Stripe test API key in `samples/buggy-code/` (justified ignore)

**Files:**

- `samples/buggy-code/python/payment_processor.py` — line 10
- `samples/buggy-code/js/paymentProcessor.js` — line 8

**Pattern found:** `sk_test_4eC39HqLyjWDarjtT1zdp7dc`

**Why this is intentional:** These files are debugging exercises that deliberately demonstrate security anti-patterns (BUG 1: API key hardcoded). They are not application code. The key is a well-known synthetic Stripe test-mode value that appears widely across public tutorials; it has no real payment capability.

**Per AGENTS.md:** Bugs in `samples/buggy-code/` must not be fixed — they are teaching material.

**Action:** Allowlisted in `.gitleaks.toml` under the `[allowlist]` block; rationale comment is inline. gitleaks CI scans the rest of the repo fully.

---

## Secret Scanning (Walk Ex8)

### Tool: gitleaks v8 via `gitleaks/gitleaks-action@v2`

**Why gitleaks:**

- First-party GitHub Action (`gitleaks/gitleaks-action@v2`) — zero setup overhead
- Detects 100+ secret patterns out of the box (API keys, tokens, certs, private keys)
- `.gitleaks.toml` supports per-path allowlists for documented exceptions
- Scans full commit history (`fetch-depth: 0`) so secrets can't hide in old commits

**CI job:** `.github/workflows/secret-scan.yml`  
**Config:** `.gitleaks.toml` at repo root

### Allowlist: `samples/buggy-code`

The only active allowlist entry covers the `samples/buggy-code` directory tree. Rationale: the files in that directory are intentional debugging exercises (Finding #6). Any file **outside** `samples/buggy-code` that triggers a gitleaks rule will block the branch.

### What gets scanned

| Scope                            | Scanned?                          |
| -------------------------------- | --------------------------------- |
| `samples/book-app-project/**`    | ✅ Yes                            |
| `samples/book-app-project-cs/**` | ✅ Yes                            |
| `samples/book-app-project-js/**` | ✅ Yes                            |
| `samples/buggy-code/**`          | ⛔ Allowlisted (intentional bugs) |
| `.github/workflows/**`           | ✅ Yes                            |
| `ai-track-docs/**`               | ✅ Yes                            |
| `docs/**`                        | ✅ Yes                            |

### Rollback

To remove the scanner: delete `.github/workflows/secret-scan.yml` and `.gitleaks.toml`.  
No other files are affected.

---

## Ongoing hygiene checklist

Before each PR, verify:

- [ ] No `.env` files staged: `git diff --cached --name-only | grep -i "\.env"`
- [ ] No key/cert files staged: `git diff --cached --name-only | grep -E "\.(pem|key|p12|pfx)$"`
- [ ] `data.json` changes are intentional (sample data updates only)
- [ ] No credentials in commit messages: review `git log --oneline -5`
- [ ] gitleaks CI job passes on the branch before merging

---

## Run Ex8 Security Improvements (2026-03-23)

### Fix 8 — `load_books` TypeError guard (`books.py`)

**Finding:** `Book(**b)` unpacks every key in a JSON record directly onto the `Book` dataclass constructor. If `data.json` contains any unrecognised field (e.g. a forward-compat record from a newer app version, or a manually edited file), Python raises `TypeError: __init__() got an unexpected keyword argument`. This exception was **not caught** by `load_books`, causing an unhandled crash on app startup.

**OWASP category:** A05 — Security Misconfiguration (improper error handling leading to application crash / denial of service via crafted input file).

**Fix:** Added `except TypeError` handler in `load_books`, mirroring the existing `json.JSONDecodeError` handler — prints a warning and starts with an empty collection rather than crashing.

```python
except TypeError:
    # Raised by Book(**b) when data.json contains an unrecognised field
    print("Warning: data.json has unrecognised fields. Starting with empty collection.")
    self.books = []
    _log("load_books", "corrupt", _elapsed_ms(t0))
```

**Test added:** `test_load_books_unknown_field_does_not_crash` — verifies that a record with an extra field does not raise and produces an empty collection.  
**Contract test updated:** `test_load_books_unknown_field_raises_type_error` — previously pinned the crashing behaviour; updated with rationale note.

**Rollback:** Remove the `except TypeError` block from `load_books`. Revert contract test.

---

### Fix 9 — CI branch coverage for `learn/run/**`

**Finding:** Both `python-tests.yml` and `secret-scan.yml` only triggered on `learn/crawl/**`, `learn/walk/**`, and `main`. All `learn/run/**` branches and their PRs received **no CI protection** — no test validation and no gitleaks secret scanning.

**Impact:** A secret accidentally committed to a run-track branch would not be caught by CI before the PR was reviewed. Tests could regress silently.

**Fix:** Added `"learn/run/**"` to the `push:` and `pull_request:` branch triggers in both workflows.

**Scripted check** — verify branch coverage with:

```bash
grep -E '"learn/run/\*\*"' .github/workflows/python-tests.yml .github/workflows/secret-scan.yml
# Expected: 4 matches (push + PR in each file)
```

**Rollback:** Remove the `- "learn/run/**"` lines from both workflow files.

---

### Fix 10 — CI/local dependency pin sync

**Finding:** After Run Ex7 upgraded `pytest-cov` to `>=7,<8` locally, `python-tests.yml` still installed `pytest-cov>=4,<7` and `scripts/run-tests.py` didn't install `pytest-cov` at all. This created a **shadow dependency mismatch**: CI ran tests under a different version than local dev, violating reproducibility.

**Fix:** Updated both files to install `pytest-cov>=7,<8`:

- `.github/workflows/python-tests.yml` — CI install step
- `scripts/run-tests.py` — local fallback script

**Scripted check** — verify pins are in sync:

```powershell
Select-String "pytest-cov" `
  samples/book-app-project/pyproject.toml, `
  .github/workflows/python-tests.yml, `
  samples/book-app-project/scripts/run-tests.py
# All three should show the same constraint band (>=7,<8)
```

**Rollback:** Revert the `pytest-cov` constraint string in both files.

---

### Evidence

```
53 passed in 0.69s
Total coverage: 96%  (books 94%, utils 100%, resilience 100%)
ruff: All checks passed!
refresh-arch.py --check: [OK] Diagram PrimaryApp subgraph is already up to date.
```
