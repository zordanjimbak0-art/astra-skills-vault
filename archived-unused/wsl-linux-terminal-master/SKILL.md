---
name: wsl-linux-terminal-master
description: "Tingkat lanjut untuk mengelola subsistem Linux WSL2 (Ubuntu)."
---

# 🐧 WSL2 & Linux Terminal Master Skill

Skill ini membekali agen dengan kemampuan mengendalikan ekosistem Linux Ubuntu di dalam Windows Subsystem for Linux (WSL2) milik Komandan DAFFA.

## 1. Spesifikasi Lingkungan WSL2 DAFFA
- **Distribusi:** Ubuntu Linux 64-bit pada kernel WSL2
- **Ukuran Instalasi:** ~21 GB (Berisi Docker, Go, Python 3, toolkit hacking SecLists 5.3 GB, dan framework AI)
- **Path Akses Windows:** `\\wsl$\Ubuntu` atau `\\wsl.localhost\Ubuntu`

## 2. Praktik Eksekusi Perintah Lintas OS
1. **Menjalankan Bash dari Windows PowerShell:**
   Gunakan sintaks:
   ```powershell
   wsl -d Ubuntu -e bash -c "command_here"
   ```
2. **Path Mapping Antara Windows & Linux:**
   - Drive C Windows dapat diakses di Linux melalui `/mnt/c/`
   - Drive D Windows dapat diakses di Linux melalui `/mnt/d/`
3. **Penyimpanan Memori & vEthernet:**
   - WSL2 berbagi RAM dengan host Windows secara dinamis.
   - Jika RAM host menipis setelah tugas berat, bersihkan pagecache Linux dengan:
     `wsl -u root -e bash -c "sync; echo 3 > /proc/sys/vm/drop_caches"`

## 3. Pemanfaatan SecLists & Tool Security
- SecLists tersimpan di dalam Ubuntu. Gunakan untuk kebutuhan pattern matching, wordlist auditing, atau pencarian signature saat menganalisis protokol dan binary game.
