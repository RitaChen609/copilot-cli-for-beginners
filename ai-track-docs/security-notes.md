# Security Notes — `samples/book-app-project`

Last reviewed: 2026-03-20

---

## Findings summary

| #   | Severity | Finding                                                    | Status                                                           |
| --- | -------- | ---------------------------------------------------------- | ---------------------------------------------------------------- |
| 1   | Low      | `data.json` committed to source control                    | Accepted — intentional sample data; documented below             |
| 2   | Info     | No private key / cert patterns in `.gitignore`             | Remediated — patterns added                                      |
| 3   | Info     | Python venv directories not in `.gitignore`                | Remediated — `.venv/`, `venv/`, `env/` added                     |
| 4   | Info     | `.pytest_cache/` not in `.gitignore`                       | Remediated — added                                               |
| 5   | None     | No hardcoded secrets, tokens, or passwords found in source | Clean                                                            |
| 6   | Medium   | Stripe test API key hardcoded in `samples/buggy-code/`     | Justified ignore — intentional teaching artifact; see §Finding 6 |
| 7   | Info     | No automated secret scanner in CI                          | Remediated (Walk Ex8) — gitleaks added; see §Secret Scanning     |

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
