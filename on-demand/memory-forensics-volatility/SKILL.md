---
name: memory-forensics-volatility
description: "Forensik memori RAM menggunakan Volatility 3, profil OS."
---

# Forensik Memori RAM Menggunakan Volatility 3

Modul keahlian tingkat lanjut ini membekali agen AI ASTRA dan Komandan DAFFA dengan metodologi forensik digital untuk menganalisis memori volatil (RAM dump) pada arsitektur Windows, Linux, dan macOS menggunakan framework **Volatility 3**.

## Deskripsi
Memori fisik (RAM) menyimpan artefak kritis yang tidak tercatat di penyimpanan permanen (disk), seperti malware tanpa file (*fileless malware*), proses tersembunyi (*unlinked/hidden processes*), koneksi jaringan aktif/tertutup, string teks kredensial, serta kunci enkripsi. Volatility 3 memanfaatkan parsing struktur kernel OS dan database simbol resmi untuk merekonstruksi status sistem pada saat memori diekstraksi tanpa memerlukan file profil statis manual seperti versi sebelumnya.

## Kapan Menggunakan
- **Investigasi Insiden Malware Lanjut:** Mengidentifikasi injeksi kode (Reflective DLL injection, Process Hollowing, Shellcode execution).
- **Deteksi Rootkit & Ancaman Siluman:** Menemukan proses yang sengaja disembunyikan dari Task Manager melalui manipulasi struktur kernel `EPROCESS`.
- **Rekonstruksi Jaringan Kompromi:** Mendeteksi koneksi jaringan aktif dan riwayat soket C2 (Command & Control) yang dibuat sebelum insiden terjadi.
- **Ekstraksi Kredensial & Registry Runtime:** Mengekstraksi hive registry Windows (SAM, SYSTEM, SOFTWARE) langsung dari memori untuk audit keamanan.

## Prosedur

### 1. Validasi Integritas & Identifikasi Kernel Image
- **Kalkulasi Hash Image:** Selalu buat checksum SHA-256 pada file image memori asli (`memory.raw` / `memory.dmp` / `.vmem`).
- **Verifikasi Versi OS & Kernel:**
  Jalankan modul `windows.info` untuk mendeteksi arsitektur (x64/x86), nomor build kernel Windows, stempel waktu sistem (Capture Time), dan alamat KPCR:
  ```bash
  python vol.py -f memory.dmp windows.info
  ```

### 2. Enumerasi Proses & Analisis Hirarki
- **Pemeriksaan Daftar Proses Standar:**
  ```bash
  python vol.py -f memory.dmp windows.pslist
  ```
- **Pendeteksian Proses Tersembunyi (Pool Scanning):**
  Modul `windows.psscan` memindai pool memori kernel untuk menemukan blok `EPROCESS` dari proses yang telah ditutup atau dilepas (*unlinked*) dari doubly linked list:
  ```bash
  python vol.py -f memory.dmp windows.psscan
  ```
- **Visualisasi Pohon Proses (Parent-Child Relationship):**
  Gunakan `windows.pstree` untuk memeriksa relasi induk-anak proses. Cari anomali eksekusi:
  - `svchost.exe` yang tidak memiliki induk `services.exe`.
  - `powershell.exe` atau `cmd.exe` yang dihasilkan oleh proses dokumen Office (`winword.exe`, `excel.exe`) atau peramban web.

### 3. Analisis Injeksi Memori & Deteksi Shellcode
- **Scanning VAD (Virtual Address Descriptor) Anomali:**
  Modul `windows.malfind` mendeteksi rentang memori proses dengan izin eksekusi (`PAGE_EXECUTE_READWRITE`) yang berisi header PE tersembunyi atau opcode instruksi yang mencurigakan:
  ```bash
  python vol.py -f memory.dmp windows.malfind
  ```
- **Ekstraksi DLL & Modul Terinjeksi:**
  Daftar seluruh modul DLL yang dimuat oleh PID tertentu:
  ```bash
  python vol.py -f memory.dmp windows.dlllist --pid <PID_TARGET>
  ```
- **Dump Binary Mencurigakan ke Disk:**
  Ekstrak payload biner dari memori untuk analisis statis lebih lanjut:
  ```bash
  python vol.py -f memory.dmp windows.dumpfiles --pid <PID_TARGET>
  ```

### 4. Analisis Artefak Jaringan (Network Forensics)
- **Rekonstruksi Soket Jaringan:**
  Modul `windows.netscan` memindai objek TCP listener, koneksi TCP aktif, dan socket UDP beserta PID dan nama proses pemiliknya:
  ```bash
  python vol.py -f memory.dmp windows.netscan
  ```
- Catat alamat IP asing (Foreign Address) dan port eksternal yang terhubung untuk dikorelasikan dengan database Threat Intelligence.

### 5. Ekstraksi Hive Registry & Persistence Keys
- **Daftar Hive Memori:**
  ```bash
  python vol.py -f memory.dmp windows.registry.hivelist
  ```
- **Inspeksi Kunci Autorun (Persistence Mechanism):**
  Periksa subkey autorun Windows untuk menemukan eksekusi otomatis malware:
  ```bash
  python vol.py -f memory.dmp windows.registry.printkey --key "Microsoft\Windows\CurrentVersion\Run"
  ```

## Best Practices
- **Bekerja Hanya pada Salinan Kerja (Working Copy):** Jangan pernah menjalankan perintah analisis pada image memori asli; selalu gunakan salinan kerja untuk menjaga validitas bukti hukum (Chain of Custody).
- **Siapkan Cache Simbol OS (Symbol Tables):** Pastikan folder `volatility3/symbols` terhubung ke internet saat pertama kali running atau siapkan file ISF (Intermediate Symbol Format) secara offline agar parsing struktur kernel presisi.
- **Korelasikan Lintas Modul:** Jangan mengambil kesimpulan hanya dari satu modul. Buktikan temuan `malfind` dengan memeriksa `handles`, `cmdline`, dan `netscan` dari PID yang bersangkutan.
- **Dokumentasikan Perintah & Output:** Simpan seluruh output teks terminal ke file log investigasi untuk lampiran laporan forensik formal.

## Referensi Tools
- **Framework Utama:** Volatility 3 (`vol.py`), Volatility 2.6 (legacy architecture).
- **Alat Akuisisi RAM:** WinPmem, LiME (Linux Memory Extractor), DumpIt, Magnet RAM Capture.
- **Analisis Shellcode & Reverse Engineering:** CyberChef, Capstone Disassembly Engine, Ghidra, IDA Pro.
- **Deteksi Artefak Khusus:** Moneta, Pe-sieve (memory artifact scanner).
