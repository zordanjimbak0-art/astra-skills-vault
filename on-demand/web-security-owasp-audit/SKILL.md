---
name: web-security-owasp-audit
description: "Audit kerentanan aplikasi web berbasis OWASP Top 10."
---

# 🌐 Web Application Security & OWASP Auditing

Modul keahlian pengujian penetrasi dan audit keamanan aplikasi web untuk mendeteksi serta memitigasi kerentanan situs web.

## 1. Lingkup Keahlian
- **Audit OWASP Top 10:**
  - Injection (SQL Injection, Command Injection, LDAP Injection)
  - Broken Authentication & Session Management
  - Sensitive Data Exposure & Cryptographic Failures
  - XML External Entities (XXE)
  - Broken Access Control & IDOR (Insecure Direct Object References)
  - Security Misconfigurations & Default Credentials
  - Cross-Site Scripting (XSS: Stored, Reflected, DOM-based)
  - Insecure Deserialization
  - Using Components with Known Vulnerabilities
  - Insufficient Logging & Monitoring

## 2. Metodologi Pengujian Web
1. **Reconnaissance & Mapping:** Memetakan arsitektur web, direktori tersembunyi, parameter URL, dan header HTTP menggunakan Burp Suite / browser devtools.
2. **Endpoint Vulnerability Assessment:** Mengidentifikasi kelemahan logika otentikasi, validasi input yang lemah, dan celah otorisasi antar-pengguna.
3. **Remediasi Defensif:** Memberikan rekomendasi perbaikan kode konkrit (parameterized queries, sanitasi konteks html/js, implementasi CSP, dan token CSRF).

## 3. Batasan & Etika
- Seluruh pengujian web wajib dilakukan di lingkungan lab lokal, staging terisolasi, atau situs web milik sendiri.
- Fokus utama adalah menemukan kelemahan sebelum dieksploitasi oleh pihak tidak berwenang dan memperkuat pertahanan server.
