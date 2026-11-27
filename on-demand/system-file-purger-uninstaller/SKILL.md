---
name: system-file-purger-uninstaller
description: "Protokol penghapusan file permanen, shredder data, uninstaller game/aplikasi tuntas, pembersihan sisa cache/registry, dan force-delete file terkunci untuk sistem Komandan DAFFA."
---

# 🗑️ System File Purger & Game Uninstaller (Astra Protocol)

Protokol rekayasa pembersihan dan pencopotan (uninstallation) aplikasi, game, cache, dan file membandel secara tuntas hingga ke akarnya tanpa meninggalkan sisa residu di sistem Komandan DAFFA.

---

## 1. Prinsip Utama & Safety Guard (Anti-Bencana)

Sebelum melakukan penghapusan, agen WAJIB mematuhi daftar proteksi absolut berikut:

```powershell
# DAFTAR DIREKTORI TERLARANG DIHAPUS (PROTECTED DIRECTORIES)
$PROTECTED = @(
    "C:\Windows",
    "C:\Windows\System32",
    "C:\Program Files\Windows NT",
    "C:\Users\USER\Documents",      # Kecuali subfolder spesifik yang diminta
    "C:\Users\USER\Saved Games",    # Save game data
    "C:\Users\USER\Desktop\1. Office & Dokumen",
    "D:\Game\DAFFA_PROJECTS",       # Proyek inti Komandan
    "D:\Game\Modules"
)
```

Jika target berada di dalam daftar di atas, AI WAJIB menolak dan memberikan peringatan keras kepada Komandan.

---

## 2. Prosedur Penghapusan Game / Aplikasi Tuntas

### Langkah 1: Terminasi Proses Terkait (Anti-File Lock)
File yang sedang berjalan di memori tidak bisa dihapus oleh OS. Selalu matikan prosesnya terlebih dahulu:
```powershell
$targetProcesses = @("javaw", "java", "TLauncher", "Minecraft*")
foreach ($p in $targetProcesses) {
    Get-Process -Name $p -ErrorAction SilentlyContinue | Stop-Process -Force
}
```

### Langkah 2: Force-Purge Directory & File
Gunakan kombinasi PowerShell `Remove-Item -Recurse -Force` atau CMD `rd /s /q`:
```powershell
function Invoke-AstraPurge {
    param([string]$Path)
    if (Test-Path -LiteralPath $Path) {
        Write-Host "[*] Memusnahkan: $Path ..." -ForegroundColor Yellow
        # Lepaskan proteksi atribut Read-Only, Hidden, System
        attrib -r -a -s -h "$Path\*" /s /d 2>$null
        Remove-Item -LiteralPath $Path -Recurse -Force -ErrorAction SilentlyContinue
        
        # Verifikasi
        if (Test-Path -LiteralPath $Path) {
            # Fallback ke CMD jika PowerShell tertahan locking
            cmd /c "rd /s /q ""$Path""" 2>$null
        }
        
        if (-not (Test-Path -LiteralPath $Path)) {
            Write-Host "[+] BERHASIL DIHAPUS: $Path" -ForegroundColor Green
        } else {
            Write-Host "[-] GAGAL MENGHAPUS (Masih terkunci): $Path" -ForegroundColor Red
        }
    }
}
```

### Langkah 3: Sapu Residu Registry & AppData
Sebagian besar game menyimpan residu di 3 titik:
1. `%APPDATA%` (Roaming)
2. `%LOCALAPPDATA%` (Local data & Shader Cache)
3. `%TEMP%` (Installer setup cache)

---

## 3. Modul Khusus Penghapusan Game & Launcher

### A. Minecraft Java & TLauncher
```powershell
# Bersihkan direktori utama
Invoke-AstraPurge "$env:APPDATA\.minecraft"
Invoke-AstraPurge "$env:APPDATA\.tlauncher"
Invoke-AstraPurge "$env:TEMP\TL-INSTALLER.exe"
```

### B. Unity / Unreal Engine Game Leftovers
```powershell
# Hapus cache shader dan save emulator
Invoke-AstraPurge "$env:LOCALAPPDATA\Low\<DeveloperName>"
Invoke-AstraPurge "$env:LOCALAPPDATA\<GameName>\Saved\Config"
```

---

## 4. Protokol Verifikasi Zero-Hallucination
Setelah menghapus file/folder, AI WAJIB menjalankan `Test-Path` untuk memverifikasi secara matematis bahwa file benar-benar sudah bernilai `False` (musnah dari filesystem) sebelum melaporkan kepada Komandan.
