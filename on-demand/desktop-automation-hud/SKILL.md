---
name: desktop-automation-hud
description: "Merancang dan mengotomasi antarmuka GUI Windows (Tkinter/PyQt)."
---

# 🖥️ Desktop Automation & In-Game HUD Skill

Skill ini mengatur desain antarmuka pengguna grafis (GUI) bertema cyberpunk/terminal hacker untuk ekosistem aplikasi Komandan DAFFA (seperti DAFFA MASTER CENTER v4.0 dan HUD Overlay).

## 1. Standar Estetika & Desain DAFFA
- **Palet Warna:** Latar belakang hitam pekat (`#0a0a0f` atau `#000000`), aksen hijau neon cyber (`#00ff00`, `#00ff66`), teks sekunder cyan (`#00e5ff`), dan peringatan merah menyala (`#ff0033`).
- **Font Tipografi:** Consolas, Fira Code, atau Lucida Console untuk mempertahankan kesan terminal Linux hacker.
- **Header Standar:** Setiap skrip wajib memiliki header `# by DAFFA`.

## 2. Pembuatan HUD Overlay Transparan
Untuk membuat overlay transparan yang melayang di atas game:
- Gunakan atribut Tkinter `wm_attributes("-alpha", 0.85)` dan `wm_attributes("-topmost", True)`.
- Nonaktifkan window border dengan `overrideredirect(True)`.
- Pastikan proses HUD disimpan di variabel instance (`self.hud_process`) dan dihentikan secara selektif dengan `.terminate()`, jangan membunuh seluruh `pythonw.exe` agar script lain tidak ikut mati.

## 3. Penanganan Tombol Keyboard 60%
- Komputer DAFFA menggunakan keyboard fisik format 60% (tanpa tombol Function F1-F12, tanpa numpad, dan tanpa tombol tilde).
- Semua shortcut dan listener wajib dipetakan ke kombinasi:
  - `CTRL + 1` hingga `CTRL + 9`
  - `ALT + 1` hingga `ALT + 9`
  - Tombol alfanumerik biasa di dalam CLI / dialog Tkinter.
