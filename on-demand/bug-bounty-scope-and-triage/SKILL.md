---
name: bug-bounty-scope-and-triage
description: Bug bounty program scope governance, Safe Harbor rules, Python scope matcher, duplicate avoidance, and impact triage workflow
tags: [bug-bounty, scope, triage, safe-harbor, security-audit, governance]
tier: on-demand
version: 1.0.0
---

# Bug Bounty Scope & Triage Workflow

## 1. Pre-Assessment Governance (Safe Harbor & Scope)
Before reviewing any asset, verify the program's published policy:
- **In-Scope Domains & Wildcards:** Distinguish exact hosts (`app.example.com`), wildcards (`*.example.com`), and specific API versions or mobile app identifiers.
- **Explicit Exclusions:** Never test out-of-scope third-party SaaS vendors, corporate email infrastructure, or listed excluded subdomains.
- **Prohibited Activities:** Strictly avoid automated high-rate traffic (DoS risk), social engineering/phishing, destructive state changes, or accessing other users' private PII beyond minimal read-only verification.
- **Safe Harbor:** Confirm legal safe-harbor language and disclosure timelines before starting.

## 2. Deterministic Python Scope Filter
Keep asset lists strictly filtered against program rules so out-of-scope hosts are never touched:

```python
import fnmatch
from dataclasses import dataclass


@dataclass
class BountyScope:
    include: list[str]
    exclude: list[str]

    def is_in_scope(self, host: str) -> bool:
        target = host.strip().lower().rstrip(".")
        if any(fnmatch.fnmatch(target, pat.lower()) for pat in self.exclude):
            return False
        return any(fnmatch.fnmatch(target, pat.lower()) for pat in self.include)


scope = BountyScope(
    include=["example.com", "*.api.example.com"],
    exclude=["status.api.example.com", "blog.example.com"],
)

candidates = ["api.example.com", "v2.api.example.com", "status.api.example.com", "vendor.com"]
allowed = [h for h in candidates if scope.is_in_scope(h)]
# -> ['v2.api.example.com']
```

## 3. High-Signal Triage Criteria (Avoiding "Informative" / Duplicates)
- **Demonstrable Impact:** Prioritize findings with concrete architectural or business impact (e.g., cross-tenant data access, broken authorization boundaries, leaked credentials) over theoretical missing flags.
- **Single-Account Proof:** Verify authorization issues between two **self-owned test accounts** rather than accessing real user data.
- **Known/Low-Impact Noise:** Check program exclusions before reporting self-XSS, missing best-practice headers without security impact, rate-limiting on non-sensitive forms, or public software version banners.
- **Chaining Root Causes:** Group multiple symptoms sharing one flawed middleware/endpoint into one comprehensive root-cause report.

## 4. Re-Test & Closure Workflow
1. Monitor status transitions (`Triaged` -> `Resolved` / `Pending Fix`).
2. When a fix is deployed, validate that the **root cause** (not merely a superficial input blocklist) was remediated across all equivalent endpoints.
3. Clean up any temporary test accounts or artifacts created during validation.
