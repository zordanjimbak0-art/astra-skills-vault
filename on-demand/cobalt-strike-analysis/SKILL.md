---
name: cobalt-strike-analysis
description: "Analisis artefak Cobalt Strike Beacon, dekode konfigurasi C2."
---

# Analisis Cobalt Strike Beacon & Deteksi C2

Modul keahlian investigasi ancaman tingkat lanjut (*Advanced Threat Intelligence*) ini memandu agen AI ASTRA dan Komandan DAFFA dalam membedah payload Cobalt Strike Beacon, mengekstrak dan mendekode blok konfigurasi Command & Control (C2), menganalisis Malleable C2 Profile, serta membangun signature deteksi jaringan dan memori.

## Deskripsi
Cobalt Strike adalah platform simulasi penyerang (adversary emulation) yang sangat sering disalahgunakan oleh kelompok ancaman persisten tingkat tinggi (APT) dan operator ransomware. Komponen utamanya, Beacon, beroperasi di memori komputer korban dengan kemampuan injeksi proses, manipulasi lalu lintas HTTP/HTTPS/DNS/SMB, serta komunikasi terobfuskasi. Skill ini mencakup teknik ekstraksi konfigurasi Beacon, dekripsi metadata XOR, deteksi malleable profile, dan identifikasi lalu lintas beaconing di jaringan.

## Kapan Menggunakan
- **Investigasi Insiden Intrusi Siber:** Menganalisis payload shellcode atau DLL mencurigakan yang ditemukan di memori atau disk sistem korban.
- **Ekstraksi Indikator Kompromi (IOC):** Mengambil alamat IP/domain C2 server, watermark lisensi, port listener, dan parameter jitter dari beacon.
- **Deteksi Pertahanan Jaringan (Threat Hunting):** Mengidentifikasi pola komunikasi beaconing tersembunyi yang mencoba menyamar sebagai lalu lintas web normal.
- **Atribusi Aktor Ancaman:** Memanfaatkan nomor Watermark Cobalt Strike untuk melacak kampanye serangan yang dilakukan oleh kelompok peretas yang sama.

## Prosedur

### 1. Klasifikasi Tipe Payload Beacon
- **Staged Payload:** Stager berukuran kecil (~1 KB) yang hanya bertugas mengunduh payload Beacon penuh dari server penyerang melalui koneksi HTTP GET atau named pipe.
- **Stageless Payload:** Binary atau shellcode berukuran lengkap (~250-300 KB) yang memuat seluruh fungsi Beacon dan langsung dieksekusi di memori tanpa tahap download perantara.

### 2. Ekstraksi & Dekripsi Blok Konfigurasi Beacon
Konfigurasi Cobalt Strike disimpan dalam bentuk terenkripsi XOR di dalam section `.data` biner:
- Cobalt Strike versi 3.x menggunakan kunci XOR single-byte `0x2e`.
- Cobalt Strike versi 4.x menggunakan kunci XOR single-byte `0x69`.
- Gunakan parser konfigurasi otomatis (misal `1768.py` atau `CobaltStrikeScan`):
  ```bash
  python 1768.py beacon.bin
  ```
- **Field Kunci Konfigurasi yang Harus Dianalisis:**
  - `BeaconType`: Protokol listener (0x0 = HTTP, 0x1 = Hybrid HTTP/DNS, 0x2 = SMB Named Pipe, 0x8 = HTTPS).
  - `Port`: Port komunikasi C2 (misal 80, 443, 8080).
  - `SleepTime`: Interval jeda komunikasi dalam milidetik.
  - `Jitter`: Persentase variasi acak interval komunikasi untuk menghindari deteksi berbasis timer statis.
  - `C2Server`: Daftar alamat IP atau domain C2 beserta path URI target.
  - `Watermark`: Customer ID lisensi Cobalt Strike (sangat penting untuk melacak leak lisensi atau threat actor campaign).
  - `SpawnTo`: Proses Windows default tempat Beacon akan menyuntikkan kode baru (misal `C:\Windows\SysWOW64\rundll32.exe`).

### 3. Analisis Malleable C2 Profile
Malleable C2 memungkinkan operator memodifikasi struktur paket jaringan Beacon agar mirip dengan aplikasi legal:
- **Header Camouflage:** Menyamarkan transmisi data di dalam cookie HTTP, header `User-Agent`, atau parameter query string.
- **Transformasi Data (Data Jumbling):** Menganalisis urutan encoding yang diterapkan sebelum transmisi (misal: `base64 -> netbios -> prepend "SESSION="`).
- **Penyamaran Profil Populer:** Identifikasi profil umum yang meniru Amazon AWS, jQuery CDN, Microsoft Update, atau Google Analytics.

### 4. Pendeteksian Berbasis Host & Memori (Endpoint EDR)
- **Unbacked Memory Regions:** Pindai thread proses yang mengeksekusi kode di halaman memori `PAGE_EXECUTE_READWRITE` tanpa file pendukung (unbacked by disk file image).
- **Sleep Obfuscation:** Deteksi teknik menyembunyikan memori Beacon saat mode sleep (mengenkripsi memori sendiri menggunakan `VirtualProtect` atau Ekko / Foliage sleep techniques).
- **Named Pipe Signature:** Cari pola named pipe default yang sering dipakai untuk pergerakan lateral SMB Beacon: `\\.\pipe\msagent_*` atau `\\.\pipe\status_*`.

### 5. Pendeteksian Berbasis Jaringan (Network Signatures)
- **Analisis Periodicity (Jitter Analysis):** Analisis statistik lalu lintas outbound untuk mendeteksi siklus koneksi periodik yang memiliki pola sleep + jitter.
- **TLS Certificate Anomaly:** Deteksi sertifikat SSL/TLS self-signed default Cobalt Strike (sering kali menggunakan atribut default seperti `OU=C2, CN=Major Cobalt Strike`).
- **Snort / Suricata Rule:**
  ```text
  alert tcp any any -> any $HTTP_PORTS (msg:"COBALT STRIKE - HTTP Stager URI Request"; flow:to_server,established; content:"GET"; http_method; pcre:"/^\/[a-zA-Z0-9]{4}$/U"; classtype:trojan-activity; sid:9000001; rev:1;)
  ```

## Best Practices
- Segera kirimkan domain dan alamat IP C2 yang berhasil diekstrak ke firewall, DNS resolver sinkhole, dan proxy korporat untuk pemutusan koneksi cepat (*containment*).
- Simpan artefak raw beacon dalam format terenkripsi (misal arsip zip berpassword `infected`) guna mencegah pemicu false positive pada antivirus analis.
- Korelasikan watermark ID dengan database intelijen publik (ThreatFox, AlienVault OTX, Abuse.ch) untuk memetakan kelompok aktor kejahatan yang relevan.
- Pantau proses Windows sistemik (`rundll32.exe`, `svchost.exe`, `regsvr32.exe`, `wmic.exe`) yang membuat koneksi jaringan keluar secara tidak wajar.

## Referensi Tools
- **Parser Konfigurasi:** `1768.py` (Didier Stevens), `CobaltStrikeScan`, `SentinelOne CobaltStrikeParser`.
- **Memory Inspection:** Volatility 3 (`windows.malfind`), Pe-sieve, Moneta, Process Hacker / System Informer.
- **Network Traffic Analysis:** Wireshark, Zeek Network Security Monitor, RITA (Real Intelligence Threat Analytics).
- **Signature Repositories:** Neo23x0 Signature-Base, Abuse.ch ThreatFox Cobalt Strike Tracker.
