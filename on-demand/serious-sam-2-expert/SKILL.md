---
name: serious-sam-2-expert
description: "Pengetahuan mendalam tentang struktur folder, engine, dan modding untuk game Serious Sam 2. Gunakan skill ini setiap kali USER meminta untuk menganalisis, memodifikasi, atau membedah Serious Sam 2."
---

# Serious Sam 2 (Serious Engine 2) - Expert Knowledge Base

Skill ini memberikanmu wawasan penuh tentang cara kerja struktur file Serious Sam 2, sehingga kamu bisa langsung menjawab pertanyaan atau melakukan modifikasi dengan akurat.

## 1. Arsitektur Engine & File
Game ini berjalan menggunakan **Serious Engine 2**. Berbeda dari engine seri sebelumnya (TFE/TSE), SS2 menggunakan sistem script yang lebih modern.
- **`.gro` Files**: Semua model 3D, tekstur, suara, dan data game dibungkus dalam file arsip `.gro` (Game Resource Object).
- **Folder `Bin`**: Tempat semua eksekutor utama berada. Berisi `Sam2.exe` (game) dan `SeriousEditor2.exe` (alat modding resmi).
- **Scripting Lua**: Engine ini menggunakan bahasa pemrograman **Lua** (`ScriptLua.dll`). Segala jenis logika game tingkat lanjut diprogram dengan Lua, bukan script custom bawaan seperti di game lawas.

## 2. Lokasi Konfigurasi Penting
Jika kamu diminta mengubah setting atau membuat cheat / keybinds (mirip seperti yang kita lakukan di `.ctl` game TFE), semuanya kini berpusat di:
- **`Content\SeriousSam2\Config\user.cfg`**: File utama penyimpan pengaturan pemain (grafik, kontrol).
- **`Content\SeriousSam2\Config\SafeMode.cfg`**: Pengaturan darurat.

## 3. Tool Analisis PowerShell
Kamu memiliki folder `PowerShell_Analysis` yang telah dibuat khusus untuk proyek ini:
1. `VirusScanner.ps1` - Untuk mengecek malware dan hash file executable.
2. `GameToolbox_Skills.ps1` - Utility untuk backup save, clear cache, dan reset setting.

## Pedoman Modding (Guidelines)
- **Modifikasi Tombol**: Jangan mencari file `.ctl` lagi. SS2 menyimpan binding di `user.cfg` atau melalui file script Lua yang bisa di-inject via editor.
- **Bantuan Engine**: Selalu rujuk ke folder `Help` -> `SeriousEngineTools.chm` jika ingin tahu lebih dalam mengenai command line arguments atau variabel console di Serious Engine 2.
- Jika USER meminta cheat atau membedah file game, mulailah dengan memeriksa isi `Content\SeriousSam2\Config\`.
