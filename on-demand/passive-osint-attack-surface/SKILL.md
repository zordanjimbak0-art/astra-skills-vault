---
name: passive-osint-attack-surface
description: Passive OSINT asset inventory and web architecture mapping using Certificate Transparency, DNS records, and public API specifications
tags: [osint, asset-inventory, attack-surface, dns, ct-logs, openapi, architecture]
tier: on-demand
version: 1.0.0
---

# Passive OSINT & Web Attack Surface Mapping

## Purpose
Build an accurate inventory of public-facing web assets, API schemas, and DNS posture within an authorized scope **without** generating intrusive traffic or automated brute-force requests.

## 1. Certificate Transparency (CT) Asset Inventory
Public TLS certificates logged in CT servers (`crt.sh`) reveal historical and active subdomains passively:

```python
import json
import urllib.parse
import urllib.request


def fetch_ct_subdomains(domain: str) -> list[str]:
    query = urllib.parse.quote(f"%.{domain}")
    url = f"https://crt.sh/?q={query}&output=json"
    req = urllib.request.Request(url, headers={"User-Agent": "asset-inventory/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        rows = json.loads(resp.read().decode("utf-8"))

    names: set[str] = set()
    for row in rows:
        for entry in row.get("name_value", "").splitlines():
            clean = entry.strip().lower().lstrip("*.")
            if clean.endswith(domain.lower()):
                names.add(clean)
    return sorted(names)
```

## 2. Passive DNS & Email Posture Inspection
Inspect authoritative DNS records (`A`, `AAAA`, `CNAME`, `MX`, `TXT`) to identify orphaned CNAMEs (potential subdomain takeover risk when pointing to deprovisioned cloud services) and missing SPF/DMARC controls:

```bash
# Query public DNS records cleanly via dig or nslookup
dig +short CNAME sub.example.com
dig +short TXT example.com
dig +short TXT _dmarc.example.com
```

### Subdomain Takeover Assessment Checklist (Read-Only)
1. Identify `CNAME` records resolving to third-party hosting providers (cloud buckets, static site hosts, SaaS pages).
2. Confirm whether the DNS alias returns a provider-specific unclaimed-domain notice.
3. Report the **dangling DNS record** immediately with a recommendation to remove the DNS entry rather than claiming third-party resources.

## 3. Public Specification & Endpoint Cataloging
Review publicly exposed metadata files to understand the application's architecture and auth boundaries:
- `/robots.txt` and `/sitemap.xml` for route structure and legacy paths.
- Public OpenAPI / Swagger schemas (`/openapi.json`, `/swagger.json`) to catalog authentication requirements per route and identify deprecated endpoints.
- `/.well-known/security.txt` for official vulnerability disclosure contacts and encryption keys.
- `/.well-known/openid-configuration` for public OAuth/OIDC issuer metadata, supported flows, and JWKS endpoints.
