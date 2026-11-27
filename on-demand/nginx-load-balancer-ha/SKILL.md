---
name: nginx-load-balancer-ha
description: "Arsitektur load balancing multi-server dengan Nginx upstream."
---

# Nginx Load Balancer & High Availability (HA) Architecture

Modul keahlian khusus untuk merancang, mengonfigurasi, dan mengoperasikan sistem Load Balancing dan Reverse Proxy enterprise berbasis Nginx dengan ketersediaan tinggi (High Availability), toleransi kegagalan, dan distribusi beban cerdas.

## Deskripsi
Keahlian ini mencakup konfigurasi blok `upstream` Nginx, berbagai algoritma load balancing (Round Robin, Least Connections, IP Hash, Hash dinamis), mekanisme active & passive health checks, pemeliharaan sesi terikat (sticky sessions / session affinity), failover otomatis ke server backup, SSL/TLS termination dengan performa optimal (HTTP/2, HTTP/3 QUIC, TLS 1.3), serta integrasi High Availability pada layer load balancer menggunakan Keepalived (VRRP) untuk Floating Virtual IP (VIP).

## Kapan Menggunakan
- Mendistribusikan traffic HTTP, HTTPS, atau TCP/UDP (Stream module) ke kelompok server backend multi-node.
- Mengonfigurasi arsitektur zero-downtime deployment dengan server backup otomatis (`backup` parameter pada upstream).
- Menangani lonjakan traffic besar dengan membagi beban kerja secara adil menggunakan algoritma `least_conn`.
- Mengamankan komunikasi backend dengan SSL Offloading/Termination terpusat di Nginx load balancer.
- Membangun redundansi load balancer ganda (Master-Backup Nginx nodes) untuk menghilangkan Single Point of Failure (SPOF).

## Prosedur
1. **Penyusunan Definisi Upstream Pool:**
   - Deklarasikan server target dalam blok `upstream` di `nginx.conf`:
     ```nginx
     upstream backend_cluster {
         least_conn; # Algoritma Least Connections
         server 10.0.1.10:8080 max_fails=3 fail_timeout=15s;
         server 10.0.1.11:8080 max_fails=3 fail_timeout=15s;
         server 10.0.1.12:8080 backup; # Server cadangan jika cluster utama down
         keepalive 64; # Koneksi persisten ke backend
     }
     ```
2. **Konfigurasi Reverse Proxy & Forwarding Headers:**
   - Dalam blok `server`:
     ```nginx
     location / {
         proxy_pass http://backend_cluster;
         proxy_http_version 1.1;
         proxy_set_header Connection "";
         proxy_set_header Host $host;
         proxy_set_header X-Real-IP $remote_addr;
         proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
         proxy_set_header X-Forwarded-Proto $scheme;
         proxy_next_upstream error timeout invalid_header http_500 http_502 http_503;
     }
     ```
3. **Penerapan Sticky Session (Session Affinity):**
   - Gunakan `ip_hash;` jika aplikasi stateful memerlukan pengguna selalu diarahkan ke backend node yang sama, atau manfaatkan modul cookie tracking bila tersedia.
4. **Optimasi Buffer & Timeout:**
   - Atur `proxy_connect_timeout 5s;`, `proxy_read_timeout 60s;`, `proxy_send_timeout 60s;`.
   - Sesuaikan `proxy_buffer_size` dan `proxy_buffers` untuk mencegah caching respon backend ke disk yang lambat.
5. **Konfigurasi High Availability dengan Keepalived (VIP):**
   - Pasang daemon `keepalived` pada dua host Nginx (Node A: Master, Node B: Backup).
   - Konfigurasikan protokol VRRP dengan skrip health check otomatis yang mendeteksi proses Nginx (`killall -0 nginx`); jika Nginx Master mati, Virtual IP akan berpindah ke Node Backup dalam hitungan milidetik.

## Best Practices
- **Persistent Upstream Keepalive:** Selalu aktifkan direktif `keepalive` pada blok upstream dan kosongkan header `Connection ""` agar Nginx menggunakan kembali koneksi TCP ke backend tanpa handshake ulang yang mahal.
- **Failover Granular:** Tentukan parameter `proxy_next_upstream` secara bijak agar error transient (502, 503, timeout) otomatis di-retry ke server backend berikutnya sebelum membuang respon error ke klien.
- **Worker Process & File Descriptors:** Atur `worker_processes auto;`, `worker_rlimit_nofile 65535;`, dan `worker_connections 8192;` untuk menangani volume traffic tinggi.
- **Rate Limiting & DDoS Defense:** Pasang `limit_req_zone` dan `limit_conn_zone` di tingkat load balancer untuk membatasi laju request per IP client.
- **Testing Konfigurasi Tanpa Reload Rusak:** Selalu jalankan `nginx -t` sebelum mereload konfigurasi (`nginx -s reload`) untuk mencegah downtime akibat kesalahan sintaks.

## Referensi Tools
- **Nginx Core CLI:** Mesin web server dan reverse proxy berkinerja tinggi.
- **Keepalived:** Daemon implementasi VRRP untuk floating IP failover antar server.
- **wrk / ApacheBench (ab):** Alat stress test dan benchmarking throughput reverse proxy.
- **GoAccess / ngxtop:** Analisis log Nginx secara visual dan real-time di terminal.
- **Certbot (Let's Encrypt):** Automasi provisioning sertifikat TLS/SSL gratis dengan auto-renew.
