---
name: open-interpreter-os-agent
description: "Agen eksekusi sistem lokal Open Interpreter."
---

# Open Interpreter Local OS Automation & Agentic Execution

Keahlian tingkat tinggi untuk mengoperasikan sistem operasi lokal (Windows, Linux, macOS), mengeksekusi kode Python/PowerShell/Bash secara otonom, memanipulasi file, serta menjalankan automasi antarmuka visual (Computer-Using Agent) menggunakan Open Interpreter.

## Deskripsi
Open Interpreter menjembatani model bahasa besar (Claude 3.5 Sonnet, GPT-4o, LLaMA-3, DeepSeek) dengan lingkungan komputasi lokal pengguna. Tidak seperti lingkungan eksekusi terbatas (*sandboxed browser code interpreter*), Open Interpreter berjalan langsung di terminal mesin lokal dengan akses penuh ke koneksi internet, pustaka Python pihak ketiga, utilitas command line (FFmpeg, Git, Curl), dan kontrol antarmuka desktop (mouse dan keyboard via Computer API). Agen ini mampu menulis kode, mengeksekusinya, membaca output error, dan melakukan *self-healing* secara iteratif hingga tugas tuntas.

## Kapan Menggunakan
- Automasi alur kerja lokal: konversi batch format file, ekstraksi data dari ratusan PDF/Excel, orkestrasi pemrosesan media FFmpeg.
- Manajemen file sistem lokal: pembersihan direktori cerdas, backup data, pencarian file duplikat berbasis hashing.
- Analisis data lokal instan tanpa mengunggah file sensitif ke cloud (menggunakan LLM lokal via Ollama / LM Studio).
- Pengendalian aplikasi desktop yang tidak memiliki API resmi melalui modul emulasi visual mouse dan keyboard.

## Prosedur & Implementasi Kode

### 1. Instalasi Open Interpreter
```bash
pip install open-interpreter
```

### 2. Implementasi Skrip Python SDK Mandiri
Eksekusi Python terstruktur dengan konfigurasi agen aman:
```python
from interpreter import interpreter
import os

# Konfigurasi Model Backend (Bisa menggunakan Claude, OpenAI, atau Ollama Lokal)
interpreter.llm.model = "claude-3-5-sonnet-20241022"
# interpreter.llm.model = "ollama/deepseek-coder-v2" # Opsi lokal 100% offline

interpreter.llm.temperature = 0.1
interpreter.llm.context_window = 128000
interpreter.llm.max_tokens = 4096

# Mode Keamanan: 
# "ask" (minta konfirmasi pengguna sebelum menjalankan kode di terminal)
# "auto" (eksekusi otonom langsung tanpa jeda konfirmasi)
interpreter.safe_mode = "ask"

# Konfigurasi Direktori Kerja & Pesan Sistem Kustom
interpreter.system_message += """
Anda adalah asisten automasi OS elit untuk Komandan DAFFA.
Gunakan perintah PowerShell atau skrip Python yang efisien dan aman untuk Windows 11.
Selalu verifikasi keberadaan file sebelum melakukan modifikasi atau penghapusan.
"""

# Contoh Menjalankan Perintah Bahasa Alami Kompleks
task_prompt = """
Periksa folder 'C:\\Users\\USER\\Documents\\Game\\logs'.
Jika ada file log yang berumur lebih dari 7 hari atau berukuran lebih dari 50MB,
kompres file tersebut menjadi file .zip terpisah dan tampilkan rekap ukuran yang berhasil dihemat.
"""

# Jalankan eksekusi chat
for chunk in interpreter.chat(task_prompt, display=True, stream=True):
    pass
```

### 3. Penggunaan Mode CLI Interaktif
Menjalankan langsung di command prompt / PowerShell:
```powershell
# Menjalankan sesi terminal interaktif dengan mode konfirmasi
interpreter

# Menjalankan dengan model lokal offline via Ollama
interpreter --local

# Mode integrasi visual OS (mengontrol mouse dan membaca layar)
interpreter --os
```

## Best Practices
- **Proteksi Safe Mode:** Jangan gunakan `interpreter.safe_mode = "off"` pada tugas yang melibatkan manipulasi disk massal (`rm`, `Remove-Item`, partisi disk, atau pembaruan registry) untuk menghindari kehilangan data yang tidak disengaja.
- **Isolasi Lingkungan Python:** Jalankan Open Interpreter di dalam virtual environment (`venv` atau `conda`) agar paket eksternal yang diinstal oleh LLM tidak merusak dependensi sistem global.
- **Handling Timeout Perintah:** Untuk perintah yang memakan waktu lama (seperti rendering video atau downloading dataset besar), tetapkan timeout eksplisit pada sesi interpreter agar tidak terjadi proses zombie.
- **Token Efficiency:** Berikan instruksi spesifik kepada interpreter untuk tidak mencetak ribuan baris output raw (seperti `df.head(5)` alih-alih `print(df)` penuh) untuk mencegah context window LLM terisi cepat.

## Referensi Tools/Repo GitHub
- Repository: [OpenInterpreter/open-interpreter](https://github.com/OpenInterpreter/open-interpreter) - A natural language interface for your computer
- Repository: [ollama/ollama](https://github.com/ollama/ollama) - Get up and running with Llama 3, Mistral, and local LLMs
- Repository: [asweigart/pyautogui](https://github.com/asweigart/pyautogui) - GUI automation library for Python
