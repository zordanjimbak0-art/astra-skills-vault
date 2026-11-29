---
name: web-security-owasp-audit
description: Web application security assessment and remediation guide aligned with OWASP Top 10
tags: [owasp, web-security, security-audit, code-review, remediation, hardening]
tier: on-demand
version: 2.0.0
---

# Web Application Security & OWASP Top 10 Audit

## 1. Core OWASP Audit Domains
1. **Broken Access Control:** Verify object ownership checks on every route, deny-by-default middleware, and strict CORS/tenant isolation.
2. **Cryptographic Failures:** Enforce TLS everywhere, Argon2id/bcrypt password hashing, and eliminate hardcoded secrets in client bundles or repositories.
3. **Injection Risks:** Audit SQL queries, OS command wrappers, and template engines for string concatenation; enforce parameterized bindings and context-aware output encoding.
4. **Insecure Design & Misconfiguration:** Remove debug endpoints, default credentials, exposed `.git`/env files, and verbose stack traces in production.
5. **Vulnerable & Outdated Components:** Audit `package-lock.json`, `requirements.txt`, and container base images (`npm audit`, `pip-audit`, `trivy`).
6. **Authentication & Session Integrity:** Require MFA for privileged roles, secure cookie attributes (`HttpOnly`, `Secure`, `SameSite`), and strict token expiration.
7. **SSRF & Integrity Failures:** Validate outbound URLs against public IP allowlists and verify webhook HMAC signatures/CI artifact checksums.

## 2. Safe Assessment Workflow
1. **Architecture & Threat Modeling:** Map trust boundaries, authentication flows, user roles, and sensitive data stores before inspecting endpoints.
2. **Source & Config Review:** Run SAST (`semgrep`, `bandit`) and review middleware ordering, routing decorators, and HTTP response headers.
3. **Non-Destructive Verification:** Confirm weaknesses safely inside authorized scope using minimal, read-only test-account checks.
4. **Root-Cause Remediation:** Recommend concrete code fixes rather than fragile blocklists, and re-verify once patched.
