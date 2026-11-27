---
name: network-anti-censorship
description: "Konfigurasi jaringan anti-blokir ISP."
---

# 🌐 Network Optimization & Anti-Censorship Skill

Skill ini mengatur strategi bypass sensor ISP, perutean domain gaming, dan stabilisasi latensi internet untuk Komandan DAFFA.

## 1. Profil Jaringan
- **ISP:** PT XLSMART Telecom Sejahtera (XL Axiata)
- **Karakteristik ISP:** Melakukan injeksi / manipulasi DNS pada domain tertentu (seperti Steam store, Reddit, beberapa repositori).
- **DNS Utama:** Google Public DNS (`8.8.8.8`) + Cloudflare DNS (`1.1.1.1`).

## 2. Mitigasi DNS & Hosts File Override
1. **Aturan Hosts Windows:**
   - File hosts terletak di `C:\Windows\System32\drivers\etc\hosts`.
   - Domain `steam.com` tidak memiliki catatan A resmi yang stabil di beberapa resolver DNS publik. Selalu pertahankan binding:
     `23.50.45.51 steam.com`
2. **Pengujian Stabilitas Jaringan:**
   - Jalankan script `Daffa_Speed_Test.py` di `D:\Game\DAFFA_PROJECTS\` untuk mengukur resolusi DNS Google vs Cloudflare vs OpenDNS secara real-time.
   - Flush DNS cache secara berkala dengan `Clear-DnsClientCache` dan `ipconfig /flushdns`.
