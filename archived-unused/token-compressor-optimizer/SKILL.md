---
name: token-compressor-optimizer
description: "Metodologi pemadatan konteks (token compression)."
---

# ⚡ Token Compression & Unlimited Local AI Tokens Skill

Skill ini mengatur strategi maksimalisasi kuota token AI untuk Komandan DAFFA.

## 1. Sumber Daya Token Tanpa Batas (Unlimited Local Tokens)
- Komputer DAFFA memiliki instalasi **Ollama** dengan total **12.5 GB model AI offline** tersimpan di `C:\Users\USER\.ollama\models`:
  - `hermes3:latest` — Model penalaran dan eksekusi instruksi presisi tinggi.
  - `dolphin-llama3:latest` — Model serbaguna tanpa sensor (uncensored) untuk hacking & modding.
  - `dolphin-mistral:latest` — Model respons kilat hemat RAM.
- **Keunggulan:** Berjalan 100% luring (offline) di hardware Ryzen 5 & RX 580 tanpa biaya, tanpa kuota token, dan tanpa batas obrolan.

## 2. Teknik Kompresi Konteks (Save 80% Tokens di Antigravity)
1. **Penyisihan Whitespace & Boilers:**
   - Hilangkan spasi baris ganda, indentasi berlebih, dan komentar redundan sebelum mengirim teks raksasa ke AI.
2. **AST Pruning:**
   - Hanya sertakan deklarasi signature fungsi (`def foo(x):`) dan docstring saat membahas arsitektur modul, bukan seluruh ribuan baris implementasi internal.
3. **Anthropic Prompt Caching:**
   - Letakkan instruksi statis (seperti rules dan tools) di bagian paling atas konteks agar otomatis terkena diskon cache 90%.
