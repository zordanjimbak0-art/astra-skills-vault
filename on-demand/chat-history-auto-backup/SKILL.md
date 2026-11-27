---
name: chat-history-auto-backup
description: "Pencadangan otomatis bulanan riwayat chat Antigravity ke format arsip ZIP."
---

# 💾 Chat History Auto-Backup & Monthly Archiver

Sistem otomasi pencadangan riwayat percakapan Antigravity / Astra AI milik **Komandan DAFFA**. Modul ini memastikan seluruh sesi, transkrip JSONL, artefak, dan media tersimpan aman, terkompresi, dan terjadwal otomatis setiap 1 bulan sekali ke drive penyimpanan persisten.

---

## 1. Lokasi & Arsitektur Direktori
- **Sumber Data Chat:**
  - `C:\Users\USER\.gemini\antigravity\brain` (Sesi aktif & artefak)
  - `C:\Users\USER\_backup_gemini\.gemini\antigravity\brain` (Arsip sesi terdahulu)
- **Target Vault Cadangan:**
  - `D:\Game\SaveBackups\Astra_Chat_History\Archives\` (File arsip terkompresi `chat_backup_YYYY-MM-DD_HHMMSS.zip`)
  - `D:\Game\SaveBackups\Astra_Chat_History\Latest\` (Mirror uncompressed untuk inspeksi cepat)
  - `D:\Game\SaveBackups\Astra_Chat_History\BACKUP_SUMMARY.md` (Manifest log daftar sesi)

---

## 2. Otomasi Penjadwalan 1 Bulan Sekali (Windows Task Scheduler)
Pencadangan berjalan otomatis di latar belakang tanpa mengganggu aktivitas Komandan:
- **Nama Tugas:** `Astra_Monthly_Chat_Backup`
- **Frekuensi:** Tanggal 1 setiap bulan, pukul 02:00 pagi.
- **Fail-Safe Catch-Up:** Opsi `StartWhenAvailable` aktif—bila PC dalam keadaan mati saat jadwal tiba, proses backup akan langsung dieksekusi begitu PC dinyalakan.

### Perintah Pendaftaran Jadwal:
```powershell
powershell -ExecutionPolicy Bypass -File "D:\Game\DAFFA_PROJECTS\setup_monthly_chat_backup_task.ps1"
```

---

## 3. Eksekusi Manual (On-Demand)
Jika Komandan ingin melakukan pencadangan segera kapan saja:
1. **Via Skrip Python:**
   ```bash
   python "D:\Game\DAFFA_PROJECTS\backup_chat_history.py"
   ```
2. **Via Batch Launcher:**
   Cukup klik dua kali file:
   `D:\Game\DAFFA_PROJECTS\RUN_BACKUP_CHAT_NOW.bat`

---

## 4. Mekanisme Pemulihan (Restorasi)
Untuk memulihkan kembali sesi percakapan ke workspace Antigravity:
```python
import shutil, os

SRC = r"D:\Game\SaveBackups\Astra_Chat_History\Latest"
DST = r"C:\Users\USER\.gemini\antigravity\brain"

for session in os.listdir(SRC):
    src_dir = os.path.join(SRC, session)
    dst_dir = os.path.join(DST, session)
    if os.path.isdir(src_dir) and not os.path.exists(dst_dir):
        shutil.copytree(src_dir, dst_dir)
print("[OK] Seluruh sesi percakapan berhasil dipulihkan.")
```
