---
name: ssrf-csrf-file-upload-defense
description: Architectural security review and defensive patterns against SSRF, CSRF, and unsafe file upload pipelines
tags: [ssrf, csrf, file-upload, web-security, defense, architecture, owasp]
tier: on-demand
version: 1.0.0
---

# SSRF, CSRF & File Upload Defense Patterns

## 1. Server-Side Request Forgery (SSRF) Mitigation
Occurs when server-side code fetches a user-supplied URL (webhooks, avatar URLs, PDF renderers, link previews) without validating resolved IP addresses and protocols.

### Defensive Checklist
- Allow only `https://` schemes (block `file://`, `gopher://`, `http://` if unneeded).
- Disable automatic HTTP redirects or re-validate every redirect target IP before connecting.
- Resolve the hostname once and block all non-public IP ranges (`loopback`, `private`, `link-local` including cloud metadata `169.254.169.254`):

```python
import ipaddress
import socket
from urllib.parse import urlparse


def validate_outbound_url(raw_url: str, allowed_hosts: set[str] | None = None) -> str:
    parsed = urlparse(raw_url)
    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError("Only HTTPS URLs with valid hostnames are allowed")

    host = parsed.hostname.lower()
    if allowed_hosts is not None and host not in allowed_hosts:
        raise ValueError("Host not in outbound allowlist")

    infos = socket.getaddrinfo(host, parsed.port or 443, proto=socket.IPPROTO_TCP)
    for _, _, _, _, sockaddr in infos:
        ip = ipaddress.ip_address(sockaddr[0])
        if not ip.is_global:  # Rejects private, loopback, link-local, multicast, reserved
            raise ValueError(f"Blocked non-public destination IP: {ip}")
    return raw_url
```

## 2. Cross-Site Request Forgery (CSRF) Defense
- Prefer stateless `Authorization: Bearer <token>` headers (not auto-sent by browsers) for pure APIs, **or** keep state-changing endpoints protected when cookie auth is used:
  - Set `SameSite=Lax` (or `Strict`) on session cookies.
  - Require unpredictable, per-session or per-request CSRF tokens validated with constant-time comparison (`hmac.compare_digest`) on all `POST`/`PUT`/`PATCH`/`DELETE` routes.
  - Enforce JSON `Content-Type: application/json` plus strict CORS preflight allowlists.

## 3. Secure File Upload Architecture
- **Never trust `Content-Type` header or original filename** sent by the client.
- **Detect content type via magic bytes** (e.g., `python-magic` or Pillow verification for images) and enforce strict extension allowlists.
- **Re-encode uploaded images** with Pillow/libvips to strip embedded metadata/EXIF and neutralize polyglot structures.
- **Store outside the web root** (private S3/object storage) with generated UUID filenames, serving downloads from a separate sandboxed domain with `Content-Disposition: attachment` and `X-Content-Type-Options: nosniff`.
- Avoid parsing user-uploaded SVG/XML inline in trusted origins; sanitize or render as static raster images when possible.
