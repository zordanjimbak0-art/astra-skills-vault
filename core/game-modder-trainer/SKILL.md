---
name: game-modder-trainer
description: "Pembuatan mod menu, trainer game, dekode save biner, dan injeksi hook kompatibel keyboard 60%."
---

# 🎮 Game Modder & Trainer Specialist Skill

Skill ini membekali agen dengan keahlian mendalam untuk memodifikasi, membuat cheat, dan menganalisis save file game offline PC milik Komandan DAFFA.

## 1. Aturan Emas Game Modding
- **Hanya Game Single-Player / Offline:** Dilarang keras membuat cheat untuk game online multiplayer dengan anti-cheat (seperti Albion Online, Valorant) demi mencegah risiko banned akun.
- **Ramah Keyboard 60%:** Jangan pernah membuat hotkey yang mengandalkan tombol F1-F12, tilde (~), atau Numpad. Selalu gunakan kombinasi `CTRL + Angka` (misalnya `CTRL+1`, `CTRL+2`) atau menu interaktif CLI.
- **Auto-Backup Selalu:** Sebelum memodifikasi save file biner atau teks, buat salinan cadangan dengan ekstensi `.bak` atau `.daffa_backup`.

## 2. Teknik Manipulasi Save File
1. **Plain-Text / Lua Table (Contoh: Kingdom Rush Series):**
   - Save file berupa kamus Lua (`slot_1.lua`).
   - Ubah parameter integer seperti `["gems"]` dan `["xp"]` dengan regex presisi.
   - JANGAN menyuntikkan objek tabel baru ke dalam antarmuka UI (seperti `bag`) jika tidak memiliki koordinat posisi (`pos`), karena akan memicu crash LÖVE2D.
2. **Binary Struct (Contoh: Plants vs Zombies GOTY):**
   - Gunakan pustaka Python `struct` dengan format little-endian (`<I` untuk 32-bit unsigned integer).
   - Selalu hitung offset heksadesimal dengan teliti (misal offset `0x28` untuk koin Dave).
3. **Apple Plist / XML (Contoh: KR Vengeance):**
   - Parse menggunakan pustaka plistlib bawaan Python untuk membaca dan menulis ulang data tanpa merusak format dictionary.

## 3. Native Rust Trainer & DLL Injection (`D:\Rust`)
- Untuk trainer eksternal berkecepatan tinggi atau internal hook (`cdylib` `.dll`), gunakan `cargo` (`x86_64-pc-windows-gnu`) dengan crate `windows-sys` (`OpenProcess`, `ReadProcessMemory`, `WriteProcessMemory`, `VirtualProtectEx`) dan AOB signature scanner native.

## 4. Integrasi DAFFA MASTER CENTER
Setiap tool cheat baru harus:
- Memiliki wrapper `.bat` di `D:\Game\DAFFA_PROJECTS\` dan di folder gamenya.
- Terdaftar di database `GAMES_DB` di dalam `D:\Game\DAFFA_SYSTEM\Daffa_Master_GUI.py`.
