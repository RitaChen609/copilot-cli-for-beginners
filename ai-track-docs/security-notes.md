# Security Notes — `samples/book-app-project`

Last reviewed: 2026-03-19

---

## Findings summary

| #   | Severity | Finding                                                    | Status                                               |
| --- | -------- | ---------------------------------------------------------- | ---------------------------------------------------- |
| 1   | Low      | `data.json` committed to source control                    | Accepted — intentional sample data; documented below |
| 2   | Info     | No private key / cert patterns in `.gitignore`             | Remediated — patterns added                          |
| 3   | Info     | Python venv directories not in `.gitignore`                | Remediated — `.venv/`, `venv/`, `env/` added         |
| 4   | Info     | `.pytest_cache/` not in `.gitignore`                       | Remediated — added                                   |
| 5   | None     | No hardcoded secrets, tokens, or passwords found in source | Clean                                                |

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

## No secrets found

A search across all source files (`books.py`, `utils.py`, `book_app.py`, `tests/test_books.py`, and all `ai-track-docs/`) found **no hardcoded secrets, API keys, passwords, tokens, or credentials**.

Search command used:

```bash
grep -rn "password\|secret\|token\|api_key\|apikey\|credential\|private_key" \
  samples/book-app-project/ --include="*.py"
```

Result: zero matches.

---

## Ongoing hygiene checklist

Before each PR, verify:

- [ ] No `.env` files staged: `git diff --cached --name-only | grep -i "\.env"`
- [ ] No key/cert files staged: `git diff --cached --name-only | grep -E "\.(pem|key|p12|pfx)$"`
- [ ] `data.json` changes are intentional (sample data updates only)
- [ ] No credentials in commit messages: review `git log --oneline -5`
