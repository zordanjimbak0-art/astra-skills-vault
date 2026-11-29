---
name: http-security-headers-csp
description: Auditing and hardening HTTP security headers including CSP, HSTS, strict CORS origin allowlists, and secure session cookies
tags: [http-headers, csp, cors, hsts, cookies, csrf, web-hardening]
tier: on-demand
version: 1.0.0
---

# HTTP Security Headers, CSP & CORS Hardening

## 1. Recommended Production Response Headers
Apply these headers consistently across reverse proxies (Nginx/Cloudflare) and application middleware:

```nginx
# Enforce HTTPS (enable preload only after verifying all subdomains support TLS)
add_header Strict-Transport-Security "max-age=63072000; includeSubDomains; preload" always;

# Prevent MIME-type sniffing and clickjacking
add_header X-Content-Type-Options "nosniff" always;
add_header X-Frame-Options "DENY" always;

# Strict Content Security Policy (prefer nonces/hashes over 'unsafe-inline')
add_header Content-Security-Policy "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' https:; object-src 'none'; base-uri 'self'; frame-ancestors 'none'; form-action 'self';" always;

# Limit referrer leakage and powerful browser features
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
add_header Permissions-Policy "geolocation=(), microphone=(), camera=()" always;
```

## 2. Common Security Misconfigurations to Audit
- **Reflected Wildcard / Arbitrary CORS (`Access-Control-Allow-Origin`):**
  - Reflecting the incoming `Origin` header directly while setting `Access-Control-Allow-Credentials: true` exposes authenticated API responses to untrusted third-party sites.
  - **Fix:** Validate `Origin` against an exact static allowlist (`ALLOWED_ORIGINS = {"https://app.example.com"}`) and never combine `*` with credentials.
- **Weak Content-Security-Policy Directives:**
  - Presence of `'unsafe-inline'`, `'unsafe-eval'`, overly broad CDN wildcards (`https://*`), or missing `object-src 'none'` / `base-uri 'self'` significantly reduces CSP effectiveness.
- **Insecure Cookie Attributes:**
  - Authentication/session cookies lacking `HttpOnly`, `Secure`, and `SameSite=Lax` (or `SameSite=Strict`).

## 3. Defensive Header & Cookie Audit Script (Python)
Inspect public HTTP response headers non-intrusively to verify hardening baseline:

```python
import urllib.request

REQUIRED_HEADERS = [
    "strict-transport-security",
    "content-security-policy",
    "x-content-type-options",
    "referrer-policy",
]


def audit_headers(url: str) -> dict:
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "header-auditor/1.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        headers = {k.lower(): v for k, v in resp.headers.items()}

    missing = [h for h in REQUIRED_HEADERS if h not in headers]
    acao = headers.get("access-control-allow-origin", "")
    acac = headers.get("access-control-allow-credentials", "").lower()

    warnings = []
    if acao == "*" and acac == "true":
        warnings.append("Wildcard ACAO paired with Allow-Credentials=true")
    csp = headers.get("content-security-policy", "")
    if "'unsafe-inline'" in csp or "'unsafe-eval'" in csp:
        warnings.append("CSP contains unsafe-inline or unsafe-eval")

    return {"url": url, "missing": missing, "warnings": warnings}
```
