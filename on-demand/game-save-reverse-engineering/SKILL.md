---
name: game-save-reverse-engineering
description: "Reverse engineering format save file game."
---

# Game Save Reverse Engineering

## Deskripsi
Skill ini mencakup teknik analisis dan modifikasi file save game pada berbagai format (binary, JSON, SQLite, XML, Protobuf). Termasuk identifikasi struktur data, pemetaan offset nilai, dan bypass mekanisme proteksi integritas.

## Kapan Menggunakan
- Ketika perlu menganalisis format save file game yang tidak terdokumentasi
- Ketika ingin memodifikasi nilai-nilai dalam save file (uang, level, item)
- Ketika save file menggunakan enkripsi atau checksum yang perlu dipahami
- Ketika melakukan migrasi data save antar versi game

## Prosedur

### 1. Identifikasi Format File
```
- Buka file save dengan hex editor (HxD, ImHex)
- Periksa magic bytes header (4-8 byte pertama)
- Identifikasi encoding: raw binary, Base64, gzip, zlib
- Cek apakah file JSON/XML/SQLite dengan membuka sebagai teks
```

### 2. Analisis Struktur Binary
```python
import struct

with open('savefile.dat', 'rb') as f:
    # Baca header
    magic = f.read(4)
    version = struct.unpack('<I', f.read(4))[0]
    # Baca data fields
    player_hp = struct.unpack('<f', f.read(4))[0]
    player_gold = struct.unpack('<I', f.read(4))[0]
```

### 3. Teknik Diff Analysis
- Simpan game pada state A, catat nilainya
- Ubah satu variabel in-game, simpan lagi sebagai state B
- Bandingkan kedua file dengan tool diff binary
- Identifikasi offset yang berubah = lokasi variabel tersebut

### 4. Bypass Checksum
- Identifikasi lokasi checksum (biasanya di header atau footer)
- Tentukan algoritma: CRC32, MD5, SHA-1, custom XOR
- Setelah modifikasi data, hitung ulang checksum
- Tulis checksum baru ke posisi yang benar

### 5. Format Umum Save File
| Game Engine | Format | Tools |
|------------|--------|-------|
| Unity | PlayerPrefs (registry/plist), JSON, binary | dnSpy, UABE |
| Unreal Engine | .sav (custom binary) | UE4SS, hex editor |
| RPG Maker | JSON (MV/MZ), Marshal (XP/VX) | text editor, Ruby |
| GameMaker | INI, JSON, binary | text editor |
| Godot | .tres (text resource), .res (binary) | text editor |

## Best Practices
- Selalu backup file save asli sebelum modifikasi
- Gunakan version control (git) untuk tracking perubahan
- Dokumentasikan setiap offset dan tipe data yang ditemukan
- Buat script Python otomatis untuk modifikasi berulang
- Verifikasi perubahan dengan memuat save di game

## Referensi Tools
- **HxD**: Hex editor gratis untuk Windows
- **ImHex**: Hex editor modern dengan pattern language
- **010 Editor**: Hex editor komersial dengan template binary
- **Kaitai Struct**: DSL untuk mendefinisikan format binary
- **Python struct**: Modul standar untuk parsing binary data
