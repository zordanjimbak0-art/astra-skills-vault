---
name: owasp-asvs-source-audit
description: Source-code security auditing against OWASP ASVS using Semgrep/Bandit static analysis rules and secure remediation patterns
tags: [owasp, asvs, sast, semgrep, bandit, code-review, static-analysis]
tier: on-demand
version: 1.0.0
---

# OWASP ASVS Source-Code Security Audit

## Purpose
Systematically trace untrusted user input from sources (HTTP params, headers, bodies, webhooks) to sensitive sinks (SQL, shell, templates, filesystem, outbound HTTP) in web codebases and deliver verified fixes.

## 1. Automated Static Analysis Baseline
```bash
# Python SAST
pip install bandit semgrep
bandit -r app/ -ll -ii
semgrep --config auto --config p/owasp-top-ten .

# JavaScript / TypeScript SAST
npx semgrep --config p/typescript --config p/nodejs .
npm audit --omit=dev
```

## 2. Custom Semgrep Rules for Web Code Review
Create targeted rules (`.semgrep/web-audit.yml`) to flag risky patterns during review:

```yaml
rules:
  - id: python-raw-sql-format
    patterns:
      - pattern-either:
          - pattern: $CURSOR.execute(f"...")
          - pattern: $CURSOR.execute("..." % $VAR)
          - pattern: $CURSOR.execute("...".format(...))
    message: "Potential unparameterized SQL query; use bind parameters."
    languages: [python]
    severity: ERROR

  - id: python-subprocess-shell-true
    pattern: subprocess.$FUNC(..., shell=True, ...)
    message: "Avoid shell=True with dynamic arguments; pass a list of args instead."
    languages: [python]
    severity: ERROR

  - id: js-dangerously-set-inner-html
    pattern: dangerouslySetInnerHTML={{ __html: $VAL }}
    message: "Audit HTML source and enforce strict DOMPurify sanitization."
    languages: [javascript, typescript]
    severity: WARNING
```

## 3. Code Audit Checklist & Secure Remediations

### Database Queries
- **Audit Target:** String interpolation or concatenation inside ORM `.raw()`, `text()`, or DB cursor calls.
- **Fix:** Bind parameters natively (`cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))` or SQLAlchemy ORM bound variables).

### Template & DOM Rendering
- **Audit Target:** Disabled auto-escaping (`|safe`, `Markup(...)`, `v-html`, `dangerouslySetInnerHTML`, `innerHTML`).
- **Fix:** Keep framework auto-escaping enabled; use `textContent` instead of `innerHTML`; sanitize rich HTML via an allowlist sanitizer (`nh3` / `DOMPurify`).

### Command Execution & Filesystem Paths
- **Audit Target:** `os.system`, `shell=True`, `eval`, or `os.path.join(base, user_filename)` without boundary checks.
- **Fix:** Pass argument arrays with `shell=False` and enforce strict path containment:

```python
from pathlib import Path

BASE_DIR = Path("/srv/app/uploads").resolve()

def safe_resolve_path(user_filename: str) -> Path:
    candidate = (BASE_DIR / Path(user_filename).name).resolve()
    if not candidate.is_relative_to(BASE_DIR):
        raise ValueError("Path escapes allowed base directory")
    return candidate
```

### Cryptography & Randomness
- **Audit Target:** `random` module used for tokens/OTPs, hardcoded secrets, `MD5`/`SHA1` for passwords, or disabled TLS verification (`verify=False`).
- **Fix:** Use `secrets.token_urlsafe(32)`, Argon2id/bcrypt for passwords, and enforce TLS certificate verification everywhere.
