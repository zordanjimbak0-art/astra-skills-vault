---
name: gemini-speed-execution-engine
description: "Ultra-fast single-run batch execution framework for Gemini. Combines multi-step code generation, testing, PDF export, and automatic backup into unified Python scripts. Eliminates back-and-forth exploration loops and spinner hangs."
---

# GEMINI SPEED EXECUTION ENGINE (SPEED-FIRST PROTOCOL)

Skill ini adalah protokol kecepatan eksekusi mandiri untuk **Gemini / Antigravity**. Dirancang khusus agar tugas selesai dalam **1 skrip terpadu**, tanpa membuang waktu dalam loop audit yang bertele-tele.

## 1. Golden Rules of Speed (Anti-Lama)
1. **Maksimal 2-3 Perintah Riset:** Jangan jalankan 10+ command inspect kecil. Kumpulkan info yang esensial, lalu langsung buat solusinya.
2. **Batched Single-Run Script:** Satukan proses pembuatan file, inject data, konversi PDF, dan backup ke dalam **1 file Python eksekutif**.
3. **No Spinner Loops:** Hindari melempar proses singkat ke background task yang memicu spinner polling berkepanjangan.

## 2. Standar COM Automation Resmi (Zero Error)
Saat melakukan konversi dokumen Microsoft Office ke PDF di Windows:
* **PowerPoint ke PDF (`win32com.client`):**
  - WAJIB gunakan `app.Visible = True` (Setting `False` memicu error COM `0x80048240`).
  - Format ekspor PDF adalah format code `32`.
  ```python
  import win32com.client
  ppt = win32com.client.Dispatch("PowerPoint.Application")
  ppt.Visible = True
  prs = ppt.Presentations.Open(pptx_abs_path)
  prs.SaveAs(pdf_abs_path, 32)
  prs.Close()
  ppt.Quit()
  ```
* **Word ke PDF (`win32com.client`):**
  - Format ekspor PDF adalah format code `17`.
  ```python
  word = win32com.client.Dispatch("Word.Application")
  word.Visible = False
  doc = word.Documents.Open(docx_abs_path)
  doc.SaveAs(pdf_abs_path, FileFormat=17)
  doc.Close()
  word.Quit()
  ```

## 3. Direct XML Editing (Fastest Strategy)
Untuk pengeditan cepat metadata dokumen `.pptx` atau `.docx` tanpa rendering penuh:
- Buka file sebagai `zipfile`.
- Ambil `ppt/slides/slide1.xml` atau `word/document.xml`.
- Lakukan string replacement langsung.
- Tulis kembali ke zipfile sementara dan timpa file asli.
- Kecepatan: < 0.2 detik (10x lebih cepat dari memuat seluruh engine python-docx/pptx).

## 4. Ground-Truth Verification
Sebelum menyatakan pekerjaan selesai kepada Komandan:
- Wajib gunakan `os.path.isfile(...)` atau `Test-Path`.
- Konfirmasi ukuran byte file > 0 (bukan file kosong).
