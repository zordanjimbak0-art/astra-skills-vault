---
name: secure-code-review-pro
description: "Audit kode statis (SAST): identifikasi kerentanan injeksi."
---

# 🔍 Secure Code Review & SAST Auditing

Modul keahlian review kode sumber untuk menemukan kelemahan keamanan sebelum dirilis ke produksi.

## 1. Fokus Keahlian
- Audit kode otomatis dan manual berbasis OWASP Top 10 dan CWE Top 25.
- Deteksi kunci API, token OAuth, dan kredensial yang tidak sengaja ter-commit ke git.
- Analisis sanitasi input untuk mencegah XSS, SQLi, dan Command Injection.

## 2. Praktik Terbaik
1. Gunakan regex pattern matching untuk mendeteksi string berkepala rahasia (`AKIA...`, `Bearer ...`).
2. Prioritaskan sanitasi konteks eksplisit daripada sekadar blacklist karakter sederhana.
