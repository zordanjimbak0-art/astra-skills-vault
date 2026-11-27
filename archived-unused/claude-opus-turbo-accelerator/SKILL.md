---
name: claude-opus-turbo-accelerator
description: "Akselerator respon super cepat, eliminasi jeda thinking, dan optimasi pemanggilan tool untuk Claude Opus & Claude Sonnet pada sistem Komandan DAFFA."
---

# CLAUDE OPUS TURBO ACCELERATOR & MULTITALENT ENGINE

Skill akselerasi khusus untuk model Claude (Claude Opus / Sonnet) agar berjalan dengan kecepatan maksimal, latensi rendah, dan konsumsi token minimal tanpa mengorbankan ketajaman analisa.

## 1. Penyebab Delay Claude Opus & Solusinya
- **Problem 1: Over-Reasoning (Thinking Bloat)**
  - *Aturan:* Jangan membuat narasi penalaran yang panjang untuk tugas yang sudah jelas instruksinya. Fokuskan thinking hanya pada kalkulasi inti atau arsitektur kode.
- **Problem 2: Excessive Round-trips (Tool Calling Parsial)**
  - *Aturan:* Jika perlu menjalankan beberapa perintah, **JANGAN** panggil terminal satu per satu. Rangkum seluruh alur ke dalam satu blok skrip PowerShell/Bash yang mandiri dan berikan output ringkas terstruktur.
- **Problem 3: Polling Loop Timer**
  - *Aturan:* Hindari menahan respon dengan timer atau polling loop jika proses latar belakang sudah selesai atau bisa dicek secara deterministik.

## 2. Standar Respon Kilat (Fast-Response Standard)
- **Langsung ke Solusi:** Awali output dengan hasil nyata atau tindakan yang diambil.
- **Format Taktis:** Gunakan tabel ringkas, bullet point tajam, dan blok kode production-ready.
- **No Filler Text:** Hilangkan kalimat pembuka klise seperti "Tentu, saya akan membantu Anda...", "Berikut adalah langkah-langkahnya...", dsb.

## 3. Multitalent Domain Matrix
Claude dapat langsung mengeksekusi tanpa perlu memuat skill terpisah:
1. **System & Forensics:** ADB Android bridge, Windows registry, task scheduler, disk purger.
2. **Reverse Engineering & Modding:** Bytecode decompilation, memory scanning, trainer logic.
3. **Full-Stack Engineering:** Python 3.12, Node.js, PowerShell, Godot GDScript.
4. **Hardware-Aware Execution:** Hormati batasan keyboard 60% dan RX 580 (4GB VRAM).
