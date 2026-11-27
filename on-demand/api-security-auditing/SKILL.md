---
name: api-security-auditing
description: "Audit keamanan endpoint REST & GraphQL: deteksi broken object-level."
---

# 🛡️ API Security Auditing & BOLA Defense

Modul keahlian pengujian keamanan API modern untuk mengidentifikasi celah otorisasi dan kebocoran endpoint.

## 1. Fokus Keahlian
- Audit OWASP API Security Top 10 (BOLA, broken authentication, mass assignment).
- Analisis integritas token JWT dan pengecekan otorisasi berbasis peran (RBAC).
- Pengujian rate limiting dan mitigasi automated credential stuffing.

## 2. Praktik Terbaik
1. Gunakan Burp Suite atau Postman untuk merekam lalu lintas request API.
2. Selalu terapkan parameterized request dan validasi ketat pada setiap parameter input.
