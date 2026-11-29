---
name: api-security-auditing
description: REST and GraphQL API security architecture audit aligned with OWASP API Security Top 10
tags: [api-security, owasp-api, rest, graphql, bola, rate-limiting, access-control]
tier: on-demand
version: 2.0.0
---

# API Security Auditing — OWASP API Top 10

## 1. Key Assessment Areas
- **Broken Object Level Authorization (BOLA / API1):** Confirm every resource lookup filters by authenticated owner/tenant ID, not solely the requested resource ID.
- **Broken Authentication (API2):** Audit token lifetimes, refresh token rotation, strict JWT `algorithms` verification, and account-recovery flows.
- **Broken Object Property Level Authorization (API3):** Prevent mass assignment by binding request inputs through explicit allowlist DTOs/schemas and excluding internal fields from response models.
- **Unrestricted Resource Consumption (API4):** Enforce rate limits, pagination upper bounds (`limit <= 100`), GraphQL query depth/complexity caps, and payload size limits.
- **Broken Function Level Authorization (API5):** Separate administrative endpoints behind explicit role guards instead of relying on hidden routes.
- **Unsafe API Consumption & SSRF (API7/API10):** Validate outbound webhook URLs and enforce timeouts/schema checks on third-party API responses.

## 2. GraphQL Hardening Checklist
```python
# Enforce max query depth and disable schema introspection in production
import strawberry
from strawberry.extensions import QueryDepthLimiter

schema = strawberry.Schema(
    query=Query,
    extensions=[QueryDepthLimiter(max_depth=6)],
)
```
- Disable GraphQL introspection and GraphiQL UI in production environments unless intentionally public.
- Enforce authorization checks inside resolvers/service layer, not only at top-level routes.

## 3. Remediation Checklist
- Apply strict schema validation on all JSON request bodies (`extra="forbid"` in Pydantic where appropriate).
- Return consistent `401`/`403`/`404` responses without leaking internal stack traces or database schema names.
- Enforce centralized API gateway throttling per user ID and IP.
