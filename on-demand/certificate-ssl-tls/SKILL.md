---
name: certificate-ssl-tls
description: "Manajemen sertifikat SSL/TLS, Let's Encrypt automation."
---

# Manajemen Sertifikat SSL/TLS & Arsitektur PKI

Modul keahlian infrastruktur keamanan kriptografi ini membekali agen AI ASTRA dan Komandan DAFFA dengan kapabilitas pengelolaan siklus hidup sertifikat X.509 SSL/TLS, otomasi penerbitan sertifikat Let's Encrypt berbasis protokol ACME, penerapan Mutual TLS (mTLS) untuk autentikasi zero-trust antar-layanan, serta manajemen certificate pinning pada aplikasi klien.

## Deskripsi
Transport Layer Security (TLS) adalah fondasi enkripsi dan integritas data di internet modern. Skill ini mencakup pembuatan kunci privat (private key), pembuatan Certificate Signing Request (CSR) dengan Subject Alternative Name (SAN), konfigurasi automasi pembaruan certbot, implementasi autentikasi dua arah mTLS pada reverse proxy web server, strategi certificate pinning pada klien mobile/desktop, serta pengerasan konfigurasi cipher suite TLS 1.2 dan TLS 1.3.

## Kapan Menggunakan
- **Otomasi Pembaruan Sertifikat Web:** Menerbitkan dan memperbarui sertifikat SSL gratis tepercaya dari Let's Encrypt secara otomatis tanpa downtime.
- **Pengamanan Komunikasi Microservices (mTLS):** Mencegah akses liar pada API internal dengan mewajibkan server dan klien saling memverifikasi sertifikat digital.
- **Proteksi Man-in-the-Middle (MitM) via Pinning:** Melindungi aplikasi mobile Android/iOS dari intersepsi lalu lintas API oleh proxy pihak ketiga.
- **Audit Kriptografi & Penonaktifan Protokol Usang:** Mengamankan web server dari kerentanan downgrade (seperti POODLE, BEAST) dengan menonaktifkan TLS 1.0/1.1 dan cipher suite CBC/RC4.

## Prosedur

### 1. Pembuatan Private Key & Certificate Signing Request (CSR)
- **Generate Private Key ECDSA (Rekomendasi Modern) atau RSA 4096-bit:**
  ```bash
  openssl ecparam -name prime256v1 -genkey -noout -out server.key
  chmod 600 server.key
  ```
- **Membuat CSR dengan Subject Alternative Name (SAN):**
  Buat file konfigurasi OpenSSL minimal (`san.cnf`):
  ```ini
  [req]
  distinguished_name = req_distinguished_name
  req_extensions = v3_req
  prompt = no

  [req_distinguished_name]
  CN = api.domainanda.com

  [v3_req]
  subjectAltName = @alt_names

  [alt_names]
  DNS.1 = api.domainanda.com
  DNS.2 = backend.domainanda.com
  ```
  Jalankan perintah pembuatan CSR:
  ```bash
  openssl req -new -key server.key -out server.csr -config san.cnf
  ```

### 2. Otomasi Penerbitan Sertifikat Let's Encrypt (Certbot)
- **Mode Standalone HTTP-01 Challenge:**
  ```bash
  certbot certonly --standalone -d api.domainanda.com --agree-tos -m admin@domainanda.com --non-interactive
  ```
- **Mode DNS-01 Challenge (Untuk Wildcard Certificate `*.domainanda.com`):**
  ```bash
  certbot certonly --manual --preferred-challenges dns -d "*.domainanda.com" -d "domainanda.com"
  ```
- **Validasi dan Penjadwalan Auto-Renewal:**
  Uji proses pembaruan berkala tanpa mengubah sertifikat:
  ```bash
  certbot renew --dry-run
  ```
  Tambahkan cron job atau systemd timer yang berjalan dua kali sehari:
  ```cron
  0 0,12 * * * root certbot renew --quiet --post-hook "systemctl reload nginx"
  ```

### 3. Konfigurasi Mutual TLS (mTLS) pada Nginx Reverse Proxy
mTLS mewajibkan klien menyertakan sertifikat digital yang ditandatangani oleh Internal Certificate Authority (CA) terpercaya.
- **Konfigurasi Blok Nginx:**
  ```nginx
  server {
      listen 443 ssl http2;
      server_name api.internal.domainanda.com;

      ssl_certificate /etc/ssl/certs/server.crt;
      ssl_certificate_key /etc/ssl/private/server.key;

      # Konfigurasi Verifikasi Klien (mTLS)
      ssl_client_certificate /etc/ssl/certs/internal_ca.crt;
      ssl_verify_client on;
      ssl_verify_depth 2;

      location / {
          proxy_pass http://localhost:5000;
          proxy_set_header X-Client-DN $ssl_client_s_dn;
          proxy_set_header X-Client-Verify $ssl_client_verify;
      }
  }
  ```
- **Pengujian Request Klien dengan Sertifikat:**
  ```bash
  curl --cert client.crt --key client.key --cacert internal_ca.crt https://api.internal.domainanda.com/data
  ```

### 4. Implementasi Certificate Pinning (Public Key Pinning)
- **Ekstraksi Hash SPKI (Subject Public Key Information) SHA-256:**
  ```bash
  openssl x509 -in server.crt -pubkey -noout | openssl pkey -pubin -outform der | openssl dgst -sha256 -binary | openssl enc -base64
  ```
- **Penerapan pada Aplikasi Klien (Contoh Pinning Policy):**
  Klien hanya mempercayai koneksi jika hash kunci publik server cocok dengan daftar pin yang di-*hardcode* di dalam binary aplikasi.
- **Strategi Backup Pin:** Selalu sertakan minimal satu backup pin dari private key cadangan yang disimpan offline agar aplikasi tidak lumpuh jika terjadi rotasi sertifikat darurat.

### 5. Pengerasan Cipher Suite & Konfigurasi HSTS
- Aktifkan HTTP Strict Transport Security (HSTS) pada web server:
  ```nginx
  add_header Strict-Transport-Security "max-age=63072000; includeSubDomains; preload" always;
  ```
- Batasi protokol hanya ke TLS 1.2 dan TLS 1.3:
  ```nginx
  ssl_protocols TLSv1.2 TLSv1.3;
  ssl_ciphers 'ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305';
  ssl_prefer_server_ciphers off;
  ```

## Best Practices
- Lindungi private key dengan izin akses sistem operasi paling ketat (`chmod 600` / hanya akun service yang memiliki hak baca). Jangan pernah menyimpan private key dalam repository source code Git.
- Pantau Certificate Transparency (CT) logs menggunakan layanan monitoring (seperti certstream atau Cloudflare Alerts) untuk mendeteksi apabila ada pihak ketiga yang menerbitkan sertifikat unauthorized atas domain Anda.
- Sediakan waktu peringatan monitoring minimal 30 hari sebelum sertifikat kadaluwarsa melalui alert webhook Prometheus/Grafana atau script pengecekan rutin.
- Jangan gunakan sertifikat wildcard untuk server yang memiliki zona kepercayaan berbeda (misal server dev publik dan database internal rahasia).

## Referensi Tools
- **Tool Kriptografi Utama:** OpenSSL CLI, CFSSL (Cloudflare PKI toolkit), Easy-RSA.
- **Klien ACME:** Certbot (EFF), Acme.sh, Caddy Server (automatic TLS engine).
- **Pengujian & Evaluasi Keamanan:** SSL Labs Server Test (ssllabs.com), testssl.sh, OpenSSL `s_client`.
- **Monitoring:** Certstream, crt.sh (Certificate Transparency Log search).
