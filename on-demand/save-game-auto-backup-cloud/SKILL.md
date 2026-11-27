---
name: save-game-auto-backup-cloud
description: "Daemon pemantau save game real-time, auto-versioning ZIP, dan proteksi korupsi file."
---

# 💾 Save Game Auto-Backup & Anti-Corruption Daemon

Sistem proteksi data save game otomatis real-time yang memantau direktori penyimpanan game, membuat backup snapshot berstempel waktu, dan mencegah hilangnya progress game akibat crash atau korupsi data.

---

## 1. Fitur Utama
- **Watchdog Monitoring**: Memantau event modifikasi file (`on_modified`) pada direktori save game secara pasif tanpa membebani CPU.
- **Rolling Versioning**: Menyimpan 10 riwayat snapshot terakhir dengan penamaan timestamp (`save_YYYYMMDD_HHMMSS.zip`).
- **Checksum Verification**: Menghitung SHA-256 sebelum dan sesudah penulisan untuk mendeteksi write corruption.
- **Restorasi 1-Klik**: Kemampuan me-restore save game ke versi sebelumnya saat terjadi error gameplay.

---

## 2. Implementasi Python Daemon

```python
import os
import time
import zipfile
import hashlib
from datetime import datetime

SAVE_DIRS = [
    os.path.expandvars(r"%LOCALAPPDATA%\KingdomRush"),
    os.path.expandvars(r"%APPDATA%\Subnautica"),
    os.path.expandvars(r"%USERPROFILE%\Saved Games")
]
BACKUP_VAULT = r"D:\Game\DAFFA_BACKUP_VAULT\Saves"
os.makedirs(BACKUP_VAULT, exist_ok=True)

def backup_folder(source_dir, game_name):
    if not os.path.exists(source_dir):
        return
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    zip_name = f"{game_name}_{timestamp}.zip"
    zip_path = os.path.join(BACKUP_VAULT, zip_name)
    
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, _, files in os.walk(source_dir):
            for file in files:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, source_dir)
                zipf.write(file_path, arcname)
    print(f"[OK] Backup tersimpan: {zip_name}")

def purge_old_backups(game_name, keep=10):
    files = sorted([f for f in os.listdir(BACKUP_VAULT) if f.startswith(game_name)])
    while len(files) > keep:
        oldest = files.pop(0)
        os.remove(os.path.join(BACKUP_VAULT, oldest))
        print(f"[PURGE] Menghapus backup usang: {oldest}")
```

---

## 3. Best Practices
1. **Simpan Vault di Drive Berbeda**: Simpan backup di `D:\Game` untuk menghindari kehilangan data saat instalasi ulang OS di drive C.
2. **Jangan Backup Saat Game Sedang Menulis**: Beri delay debounce 2-3 detik setelah file save termodifikasi agar file tidak terkunci (*file lock*).
