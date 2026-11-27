---
name: msword-academic-automator
description: "Otomasi laporan Microsoft Word (.docx) margin PNJ 4-4-3-3, tabel netral, COM PDF, zero blank page."
---

# 📝 Microsoft Word Academic Automator & Layout Auditor

Sistem arsitektur dokumen Word (.docx) resmi yang dirancang untuk menghasilkan laporan magang, karya ilmiah, tugas akhir/skripsi, dan laporan praktikum dengan presisi tipografi 100%, bebas halaman kosong liar (*zero blank pages*), serta sinkronisasi penomoran otomatis.

---

## 1. Spesifikasi Format Akademis Resmi (PNJ Standard)
1. **Ukuran Kertas**: A4 (,0 \text{ cm} \times 29,7 \text{ cm}$).
2. **Margin Halaman**:
   - Atas (Top): 4 cm (,57$ inch)
   - Kiri (Left): 4 cm (,57$ inch)
   - Bawah (Bottom): 3 cm (,18$ inch)
   - Kanan (Right): 3 cm (,18$ inch)
3. **Tipografi & Spasi**:
   - Huruf Utama: Times New Roman 12 pt.
   - Spasi Antar-baris: 1.5 Lines (kecuali tabel, kutipan panjang, dan daftar isi: 1.0 Line).
   - Indentasi Awal Paragraf: First Line Indent ,0$ cm s/d ,27$ cm.
   - Perataan Teks: Justify (Rata Kiri-Kanan).
4. **Heading & Penomoran Bab**:
   - Heading 1 (BAB): Huruf Kapital, Tebal, Rata Tengah, Font 14 pt (atau 12 pt bold sesuai pedoman).
   - Heading 2 (Subbab): 1.1, 1.2, Rata Kiri, Tebal, Font 12 pt.
   - Heading 3 (Sub-subbab): 1.1.1, 1.1.2, Rata Kiri, Tebal, Font 12 pt.

---

## 2. Pencegahan Halaman Kosong (Zero-Blank-Page Protocol)
Masalah umum generator Word adalah halaman kosong liar (*excess blank pages*) akibat percampuran dd_page_break() dan properti paragraf keep_with_next atau spasi berlebih pada sel tabel.
Protokol wajib:
1. Jangan menyisipkan dd_page_break() ganda atau sebelum heading yang sudah memiliki sifat page_break_before.
2. Seluruh baris tabel wajib menerapkan cantSplit dan 	blHeader pada baris pertama.
3. Setelah dokumen digenerasi, jalankan script audit inspect_word_pages.py menggunakan **Microsoft Word COM API (win32com.client)** untuk menghitung jumlah halaman riil di mesin rendering Word dan memastikan tidak ada halaman berbobot < 10 kata.

---

## 3. Otomasi COM Background untuk Word
Contoh script audit halaman via Win32 COM:
`python
import win32com.client as win32

def audit_word_document(docx_path):
    word = win32.gencache.EnsureDispatch('Word.Application')
    word.Visible = False
    doc = word.Documents.Open(docx_path)
    total_pages = doc.ComputeStatistics(win32.constants.wdStatisticPages)
    words = doc.ComputeStatistics(win32.constants.wdStatisticWords)
    print(f'Dokumen: {docx_path} -> Total Halaman: {total_pages}, Kata: {words}')
    doc.Close(False)
    word.Quit()
`
