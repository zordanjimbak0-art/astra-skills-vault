---
name: reverse-proxy-tunneling
description: "Konfigurasi reverse tunnel."
---

# Konfigurasi Reverse Proxy & Tunneling Jaringan

Modul keahlian ini membekali agen AI ASTRA dan Komandan DAFFA dengan kapabilitas arsitektur dan operasional jaringan untuk mengekspos port atau layanan lokal (local development, self-hosted web apps, API, database) ke jaringan internet publik secara aman tanpa perlu membuka port forwarding pada router NAT atau memiliki IP publik statis.

## Deskripsi
Tunneling reverse proxy membentuk koneksi keluar (outbound tunnel) dari mesin lokal ke server relay publik terenkripsi. Koneksi ini memungkinkan pengguna atau sistem luar untuk mengakses service lokal melalui domain publik yang aman. Skill ini mencakup konfigurasi Cloudflare Tunnel (`cloudflared`), Ngrok, SSH Remote Port Forwarding, serta pengamanan jalur tunnel menggunakan kontrol akses Zero Trust.

## Kapan Menggunakan
- **Pengujian Integrasi Webhook:** Menerima payload webhook pihak ketiga (Stripe, GitHub, Midtrans, Discord bot) langsung ke server dev lokal (`localhost:3000`).
- **Akses Jarak Jauh (Remote Lab):** Mengakses dashboard manajemen server lokal, NAS, home-assistant, atau environment Ollama tanpa konfigurasi router ISP yang rumit (CGNAT).
- **Presentasi Staging Cepat:** Membagikan preview aplikasi lokal yang sedang dibangun kepada klien atau anggota tim secara instan.
- **Bastion Reverse Proxy:** Menyambungkan server internal yang terisolasi di balik firewall korporat ke gateway monitoring terpusat.

## Prosedur

### 1. Cloudflare Tunnel (cloudflared) - Solusi Produksi & Zero Trust
- **Instalasi Daemon:** Unduh dan pasang biner `cloudflared` pada OS target (Windows/Linux).
- **Autentikasi Akun Cloudflare:**
  ```bash
  cloudflared tunnel login
  ```
- **Pembuatan Tunnel:**
  ```bash
  cloudflared tunnel create daffa-tunnel
  ```
- **Penyusunan File Konfigurasi (`config.yml`):**
  ```yaml
  tunnel: <TUNNEL_UUID>
  credentials-file: C:\Users\USER\.cloudflared\<TUNNEL_UUID>.json

  ingress:
    - hostname: dev.domainanda.com
      service: http://localhost:8080
    - hostname: api.domainanda.com
      service: http://localhost:5000
    - service: http_status:404
  ```
- **Routing DNS Subdomain:**
  ```bash
  cloudflared tunnel route dns daffa-tunnel dev.domainanda.com
  ```
- **Menjalankan Service Sebagai Daemon Background:**
  ```bash
  cloudflared tunnel run daffa-tunnel
  ```

### 2. Ngrok - Solusi Cepat untuk Development & Debugging
- **Registrasi & Setup Auth Token:**
  ```bash
  ngrok config add-authtoken <TOKEN_NGROK_ANDA>
  ```
- **Membuka HTTP Tunnel ke Port Tertentu:**
  ```bash
  ngrok http 8000
  ```
- **Menggunakan Static Custom Domain (Free Tier / Pro):**
  ```bash
  ngrok http 8000 --domain=dev-server.ngrok-free.app
  ```
- **Inspeksi Traffic Real-Time:**
  Buka web UI monitoring Ngrok pada peramban: `http://127.0.0.1:4040` untuk meninjau header HTTP, request payload, dan status response secara visual.

### 3. SSH Remote Port Forwarding (Reverse SSH Tunnel)
- **Mekanisme Kerja:** Mesin lokal membuat koneksi outbound SSH ke VPS publik dengan argumen reverse flag `-R`.
- **Eksekusi Perintah Reverse Forwarding:**
  ```bash
  ssh -R 9000:localhost:3000 -N -f user@vps-publik.com -p 22
  ```
  *(Port 9000 pada VPS publik akan meneruskan semua trafik masuk ke localhost:3000 pada mesin internal)*.
- **Konfigurasi Server VPS (`/etc/ssh/sshd_config`):**
  Pastikan opsi berikut diaktifkan jika port ingin terbuka untuk umum:
  ```text
  GatewayPorts yes
  AllowTcpForwarding yes
  ```
- **Automasi Koneksi Stabil dengan Autossh:**
  Gunakan utility `autossh` untuk mendeteksi putusnya koneksi jaringan dan melakukan rekoneksi otomatis:
  ```bash
  autossh -M 0 -N -f -R 9000:localhost:3000 -o "ServerAliveInterval 30" -o "ServerAliveCountMax 3" user@vps-publik.com
  ```

## Best Practices
- **Proteksi Akses Zero Trust:** Jangan mengekspos panel administratif sensitif (misal: SSH, phpMyAdmin, Portainer) secara telanjang ke publik. Pasang Cloudflare Access / Zero Trust Policy dengan OTP email atau autentikasi OAuth Google/GitHub.
- **Prinsip Least Privilege:** Batasi binding alamat relay. Jika hanya diperlukan oleh reverse proxy internal di VPS, gunakan binding lokal `127.0.0.1:9000` di balik Nginx daripada mengekspos `0.0.0.0:9000`.
- **Manajemen Kredensial:** Simpan file sertifikat dan token autentikasi tunnel di direktori dengan izin terbatas (`chmod 600`), hindari memasukkannya ke repository Git.
- **Terapkan Rate Limiting:** Batasi frekuensi request masuk melalui WAF atau reverse proxy upstream untuk mencegah serangan DoS terhadap mesin lokal pengembang.

## Referensi Tools
- **Tunneling Daemons:** Cloudflare Tunnel (`cloudflared`), Ngrok CLI, Localtunnel, Bore, Frp (Fast Reverse Proxy).
- **SSH & Networking:** OpenSSH (`ssh -R`), Autossh, WireGuard, Tailscale, ZeroTier.
- **Reverse Proxy Upstream:** Nginx, Caddy Server, Traefik.
