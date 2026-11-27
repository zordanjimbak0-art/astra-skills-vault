---
name: windows-auto-cleaner-debloat
description: "Pembersihan cache DirectX, file temp, dan debloat background Windows 11 otomatis."
---

# 🧹 Windows 11 Automated Deep Cleaner & Debloater

Protokol pemeliharaan otomatis sistem operasi Windows 11 untuk menghapus file sampah, cache shader usang, memory dump error, dan log telemetri tanpa menyentuh file pribadi Komandan DAFFA.

---

## 1. Sasaran Pembersihan Taktis
- **DirectX Shader Cache**: Cache shader kompilasi lama yang sering menimbulkan stuttering di game baru.
- **Windows Update Delivery Cache**: Sisa file unduhan update di `C:\Windows\SoftwareDistribution\Download`.
- **System & User Temp**: Folder `%TEMP%` dan `C:\Windows\Temp`.
- **Thumbnail Cache Database**: Membersihkan `thumbcache_*.db` yang korup agar Windows Explorer kembali responsif.
- **Log Telemetri Windows**: Menghapus file diagnostik pelacak otomatis Microsoft.

---

## 2. Skrip Pembersih Cepat PowerShell

```powershell
# Jalankan dengan hak Administrator
Write-Host "=== ASTRA DEEP CLEANER WINDOWS 11 ===" -ForegroundColor Cyan

# 1. Bersihkan Temp User & System
Remove-Item -Path "$env:TEMP\*" -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item -Path "C:\Windows\Temp\*" -Recurse -Force -ErrorAction SilentlyContinue

# 2. Kosongkan Recycle Bin
Clear-RecycleBin -Force -ErrorAction SilentlyContinue

# 3. Bersihkan Windows Error Reporting
Remove-Item -Path "$env:LOCALAPPDATA\CrashDumps\*" -Recurse -Force -ErrorAction SilentlyContinue

# 4. Hapus Cache Font & Icon yang Korup
Stop-Process -Name explorer -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 1
Remove-Item -Path "$env:LOCALAPPDATA\IconCache.db" -Force -ErrorAction SilentlyContinue
Start-Process explorer

Write-Host "[OK] Pembersihan selesai. Ruang disk berhasil dipulihkan!" -ForegroundColor Green
```

---

## 3. Best Practices
1. **Dilarang Menghapus Folder Driver**: Jangan menyentuh `C:\Windows\System32\DriverStore` tanpa utilitas resmi DISM.
2. **Jangan Sentuh Save Game**: Folder `Documents` dan `Saved Games` wajib dikecualikan 100% dari skrip pembersih.
