---
name: auth-rbac-security-review
description: Reviewing authentication, JWT signature verification, OAuth 2.0 state/PKCE, and object-level RBAC/ABAC authorization in code
tags: [auth, jwt, oauth2, rbac, bola, idor, access-control, code-audit]
tier: on-demand
version: 1.0.0
---

# Authentication, Session & Access Control Review

## 1. Object-Level Authorization (Preventing BOLA / IDOR)
A frequent web/API flaw occurs when an endpoint validates **who** is logged in (authentication) but fails to check **whether they own or are permitted** to act on the requested resource ID (authorization).

### Vulnerable Pattern (Missing Ownership Scope)
```python
@app.get("/api/invoices/{invoice_id}")
async def get_invoice(invoice_id: str, user=Depends(get_current_user)):
    # BUG: Queries only by primary key without tenant/owner constraint
    return await db.invoices.find_one({"id": invoice_id})
```

### Secure Remediation Pattern
```python
from fastapi import HTTPException

@app.get("/api/invoices/{invoice_id}")
async def get_invoice(invoice_id: str, user=Depends(get_current_user)):
    invoice = await db.invoices.find_one({
        "id": invoice_id,
        "organization_id": user.organization_id,  # Enforce tenant/owner boundary in query
    })
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return invoice
```

## 2. JWT Verification Audit Checklist
Inspect every `jwt.decode(...)` call in the codebase:
- **Explicit Algorithm Allowlist:** Always pass a fixed list such as `algorithms=["RS256"]` or `algorithms=["HS256"]`; never omit algorithms or derive them from the unverified token header.
- **Verify All Claims:** Require `exp`, `iss`, and `aud` validation; reject tokens missing expiration.
- **No Unverified Claims:** Never trust `jwt.get_unverified_claims(...)` or `verify_signature=False` in authorization decisions.
- **Secret Strength & Key Separation:** HS256 secrets must use high entropy (>=256 bits); RS256/ES256 verification must use only the public key, never passing an RSA public key to an HMAC verifier.

## 3. OAuth 2.0 / OIDC Architectural Review
- **Exact `redirect_uri` Validation:** Verify the authorization server matches `redirect_uri` strictly by full string equality rather than prefix, regex, or wildcard subdomain matching.
- **`state` & PKCE Enforcement:** Confirm `state` is cryptographically random, single-use, and bound to the user's browser session cookie; require PKCE (`S256`) for public/SPA/mobile clients.
- **Account Linking Hygiene:** Do not merge accounts solely by unverified email claims from third-party identity providers unless `email_verified` is strictly `true`.

## 4. Privilege & Mass Assignment Audit
- Use explicit Pydantic/DTO schemas for request bodies (deny-by-default) instead of passing raw request JSON dicts directly into ORM `create()`/`update()` calls where fields like `role`, `is_admin`, or `plan_tier` could be overwritten.
- Invalidate server-side session tokens on logout, password reset, and privilege changes.
