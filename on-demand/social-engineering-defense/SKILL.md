---
name: social-engineering-defense
description: "Analisis dan pertahanan terhadap serangan social engineering."
---

# Pertahanan Social Engineering & Security Awareness

Modul keahlian khusus ini dirancang untuk agen AI ASTRA dan Komandan DAFFA dalam menganalisis, memitigasi, serta membangun pertahanan holistik terhadap ancaman rekayasa sosial (*Social Engineering*), termasuk phishing, spear-phishing, pretexting, vishing, baiting, dan Business Email Compromise (BEC).

## Deskripsi
Rekayasa sosial mengeksploitasi kerentanan psikologis manusia (urgensi, otoritas, ketakutan, rasa ingin tahu) untuk memanipulasi korban agar membocorkan kredensial, mentransfer aset, atau menjalankan muatan berbahaya. Skill ini mencakup triase teknis email berbahaya, analisis header dan reputasi domain, konfigurasi filter email defensif, perancangan simulasi phishing internal, serta protokol verifikasi operasional out-of-band.

## Kapan Menggunakan
- **Triase Laporan Phishing:** Menganalisis email mencurigakan yang dilaporkan pengguna organisasi (User-Reported Phishing Triage).
- **Program Pelatihan Kesadaran Karyawan:** Merancang materi dan simulasi serangan phishing berkala berbasis metrik terukur.
- **Mitigasi Insiden Impersonation & BEC:** Menangani skenario serangan peniruan identitas eksekutif atau vendor rekanan bisnis.
- **Audit Konfigurasi Keamanan Email:** Mengonfigurasi dan memvalidasi protokol autentikasi SPF, DKIM, dan DMARC.

## Prosedur

### 1. Triase Teknis & Analisis Artefak Email Phishing
- **Ekstraksi Header Lengkap:** Periksa header mentah (Internet Headers) email yang dilaporkan:
  - Validasi status `Authentication-Results`, `Received-SPF`, dan `dkim=pass/fail`.
  - Telusuri rantai hop IP pengirim pada baris header `Received: from`.
  - Bandingkan kesesuaian antara alamat `Envelope-From` (Return-Path), `Header-From`, dan `Reply-To`.
- **Analisis Typosquatting / Lookalike Domain:** Periksa kemungkinan domain homograf (Unicode IDN attack) atau penggantian karakter tipuan (misal: `paypa1.com`, `m1crosoft.com`).
- **Pemeriksaan Tautan & Lampiran:**
  - Lakukan unshorten URL mencurigakan tanpa mengkliknya langsung.
  - Periksa reputasi domain pada threat intelligence feed.
  - Deteksi jenis lampiran berisiko tinggi (arsip ISO, VHD, HTML attachment ber-obfuskasi JavaScript, file Office dengan macro VBA).

### 2. Konfigurasi Protokol Proteksi Email Organisasi
- **Sender Policy Framework (SPF):** Daftarkan seluruh IP pengirim legal dalam record TXT DNS dengan mekanisme hardfail (`v=spf1 ip4:x.x.x.x include:_spf.google.com -all`).
- **DomainKeys Identified Mail (DKIM):** Terapkan tanda tangan kriptografis RSA 2048-bit pada setiap email keluar untuk menjamin integritas isi pesan.
- **Domain-based Message Authentication (DMARC):**
  - Terapkan kebijakan penegakan bertahap: mulai dari `p=none` (monitoring), naik ke `p=quarantine`, hingga `p=reject`.
  - Konfigurasi aggregate report (`rua`) dan forensic report (`ruf`) untuk memantau pengiriman email liar atas nama domain organisasi.

### 3. Perancangan Program Simulasi Phishing
- **Pemilihan Skenario Realistis:** Rancang skenario berbasis tren terkini (notifikasi HRD, update kata sandi darurat, faktur tagihan tertunda, pembaharuan kuota cloud).
- **Segmentasi Target Pengguna:** Sesuaikan kompleksitas pengujian berdasarkan peran pengguna (misal: tim keuangan ditargetkan dengan skenario perubahan rekening vendor).
- **Pengukuran Metrik Keberhasilan:** Ukur persentase klik (click rate), persentase input kredensial (compromise rate), dan yang paling krusial: tingkat pelaporan insiden oleh staf (report rate).

### 4. Protokol Verifikasi Pretexting & Vishing
- **Out-of-Band Verification:** Wajibkan konfirmasi melalui saluran independen kedua (panggilan telepon internal terverifikasi atau pertemuan tatap muka) untuk setiap instruksi transfer keuangan atau perubahan rekening bank.
- **Prosedur Penanganan Helpdesk:** Tetapkan protokol ketat untuk permintaan reset kata sandi atau pendaftaran perangkat MFA baru melalui verifikasi identitas fisik/video call.

### 5. Tanggap Darurat Akun Terkompromi
- Jika pengguna telah menginput kredensial pada portal phishing:
  - Revoke semua active session token (Azure AD / Google Workspace).
  - Paksa reset kata sandi dan rotasi kredensial.
  - Audit log akses login (deteksi Impossible Travel atau anomali User-Agent).
  - Periksa aturan forward email otomatis (inbox forwarding rules) yang sering dibuat peretas untuk mengintai percakapan.

## Best Practices
- Terapkan budaya "No-Blame Culture": Jangan memberikan hukuman disipliner kepada karyawan yang gagal dalam simulasi, jadikan sebagai kesempatan belajar terarah.
- Implementasikan Multi-Factor Authentication (MFA) tahan phishing berbasis standar FIDO2 / Passkeys / WebAuthn, guna mengantisipasi bypass kode OTP SMS/aplikasi.
- Sediakan tombol khusus "Laporkan Phishing" satu-klik pada klien email organisasi (Outlook / Thunderbird / Webmail).
- Lakukan edukasi berkala mengenai bahaya deepfake audio/video yang dimanfaatkan dalam serangan vishing tingkat lanjut.

## Referensi Tools
- **Analisis Header Email:** MXToolbox SuperTool, Mailheader.org, PhishTool, Sublime Security.
- **Platform Simulasi:** GoPhish (Open-Source Phishing Framework), KnowBe4, PhishInsight.
- **Threat Intelligence & URL Scanner:** URLScan.io, VirusTotal, Any.Run Interactive Sandbox, Cisco Talos.
- **Email Security Gateway:** SpamAssassin, Proxmox Mail Gateway, Microsoft Defender for Office 365.
