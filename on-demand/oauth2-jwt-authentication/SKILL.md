---
name: oauth2-jwt-authentication
description: "Implementasi autentikasi OAuth 2.0, JWT token management."
---

# OAuth 2.0 & JWT Authentication Engineering

Modul keahlian khusus untuk merancang, mengimplementasikan, dan mengaudit sistem autentikasi dan otorisasi modern berbasis protokol OAuth 2.0, OpenID Connect (OIDC), dan JSON Web Token (JWT).

## Deskripsi
Keahlian ini mencakup arsitektur Identity and Access Management (IAM), implementasi berbagai OAuth 2.0 Grant Types (Authorization Code Grant with PKCE, Client Credentials, Device Code Flow), siklus hidup JSON Web Tokens (JWS, JWE, JWKS), mekanisme rotasi Refresh Token dengan deteksi replay attack, Single Sign-On (SSO) dengan IdP (Google, GitHub, Microsoft, Okta, Keycloak), serta mitigasi kerentanan keamanan identitas seperti token theft, CSRF, dan XSS.

## Kapan Menggunakan
- Membangun sistem autentikasi terpusat atau Identity Provider (IdP) untuk ekosistem microservices atau frontend SPA / Mobile.
- Mengintegrasikan login pihak ketiga (Google, GitHub, Apple SSO) menggunakan alur OIDC yang terstandarisasi.
- Mengamankan REST / GraphQL API dengan bearer token JWT yang diverifikasi secara stateless via public key (JWKS endpoint).
- Menerapkan arsitektur Refresh Token Rotation (RTR) untuk sesi pengguna yang aman dan persisten pada SPA / mobile apps.
- Melindungi resource server dari serangan token hijacking, token reuse, dan miskonfigurasi JWT algorithm (`alg: none` atau RS256/HS256 confusion).

## Prosedur
1. **Pemilihan Grant Type yang Tepat:**
   - Untuk Single Page Apps (React/Vue) dan Mobile: Selalu gunakan *Authorization Code Flow with PKCE* (Proof Key for Code Exchange).
   - Untuk komunikasi machine-to-machine antar server: Gunakan *Client Credentials Flow*.
   - Tinggalkan alur usang: *Implicit Flow* dan *Resource Owner Password Credentials* (ROPC).
2. **Desain Struktur & Payload JWT:**
   - Header: Gunakan algoritma asimetris modern (RS256 atau EdDSA/ES256) dengan ID kunci `kid`.
   - Payload: Sertakan klaim standar (`iss`, `sub`, `aud`, `exp`, `nbf`, `iat`) dan batasi custom claims agar ukuran header HTTP tidak membengkak.
   - Atur masa berlaku pendek untuk Access Token (misal: 10 - 15 menit).
3. **Implementasi Refresh Token Rotation (RTR):**
   - Simpan refresh token dalam database/Redis dengan relasi keluarga token (token family) dan status penggunaan (`revoked`, `consumed`).
   - Setiap kali refresh token digunakan, server mengembalikan pasangan Access Token baru DAN Refresh Token baru.
   - Jika refresh token yang sudah berstatus consumed digunakan kembali, anggap terjadi pencurian token: revokasi seketika seluruh token family milik user tersebut.
4. **Penyimpanan Token di Sisi Klien:**
   - Simpan Refresh Token di cookie `HttpOnly`, `Secure`, `SameSite=Strict/Lax` untuk mencegah pencurian via XSS script.
   - Simpan Access Token di memory aplikasi (bukan `localStorage`).
5. **Verifikasi Token pada Resource Server:**
   - Gunakan middleware untuk memverifikasi tanda tangan kriptografi, penerbit (`iss`), audiens (`aud`), dan kedaluwarsa (`exp`).
   - Implementasikan caching JWKS (JSON Web Key Set) lokal dengan periodik background refresh agar resource server tidak perlu query IdP setiap request.

## Best Practices
- **Never Use 'none' Algorithm:** Pastikan library verifikasi JWT menolak eksplisit algoritma `none` dan membatasi daftar algoritma yang diizinkan (`algorithms: ['RS256']`).
- **Asymmetric over Symmetric:** Gunakan pasangan kunci publik/privat (RS256 atau ES256) daripada shared secret tunggal (HS256) pada arsitektur multi-service agar resource server hanya membutuhkan public key untuk verifikasi.
- **Audience & Issuer Validation:** Selalu validasi klaim `aud` (apakah token memang ditujukan untuk API ini) dan `iss` (siapa pihak yang menerbitkan token).
- **Graceful Logout & Revocation:** Sediakan endpoint logout yang memasukkan JWT ke dalam denylist (Redis TTL) atau menghapus record refresh token keluarga terkait.
- **PKCE Everywhere:** Terapkan PKCE tidak hanya di mobile, tapi juga pada semua klien SPA untuk mencegah intercept code authorization.

## Referensi Tools
- **jwt.io & mkjwk.org:** Tool inspeksi token JWT dan generator pasangan kunci JWK/RSA.
- **Keycloak / Hydra (Ory):** Sistem Open Source Identity Provider & OAuth 2.0 Server siap produksi.
- **jose / jsonwebtoken:** Pustaka standar JavaScript/TypeScript untuk encoding, decoding, dan enkripsi token.
- **Postman OAuth 2.0 Helper:** Utilitas pengujian flow login dan token fetch otomatis.
- **OWASP Amass & Burp Suite:** Tool audit pengujian integritas endpoint OAuth dan celah redirect URI.
