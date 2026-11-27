---
name: ai-report-paper-generator
description: "Pembuatan dokumen laporan magang, karya ilmiah, dan Word docx otomatis berstruktur rapi."
---

# 📄 AI Report & Academic Paper Generator

Sistem penulisan dokumen profesional otomatis (Laporan Magang, Proposal, Karya Ilmiah, Dokumentasi Proyek) berstandar industri dengan format Word (.docx) dan PDF yang rapi, sitasi akademis, dan tabel data presisi.

---

## 1. Fitur Utama
- **Struktur Standar Nasional**: Cover formal, Lembar Pengesahan, Kata Pengantar, Daftar Isi, BAB I Pendahuluan s/d BAB V Penutup, dan Daftar Pustaka.
- **Otomasi Python `python-docx`**: Mengatur margin (Top 4cm, Left 4cm, Bottom 3cm, Right 3cm), font Times New Roman / Arial 12pt, spasi 1.5, dan indentasi paragraf 1cm.
- **Tabel & Diagram Terintegrasi**: Pembuatan tabel metrik perbandingan dan penyisipan gambar otomatis dengan caption nomor tabel/gambar berurutan.
- **Pembersihan Metadata**: Menghilangkan jejak generator pihak ketiga untuk menjaga privasi dokumen.

---

## 2. Template Generator Word Cepat

```python
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

doc = docx.Document()

# 1. Atur Margin Standar Skripsi / Magang (4-4-3-3 cm)
sections = doc.sections
for section in sections:
    section.top_margin = Inches(1.57)     # 4 cm
    section.left_margin = Inches(1.57)    # 4 cm
    section.bottom_margin = Inches(1.18)  # 3 cm
    section.right_margin = Inches(1.18)   # 3 cm

# 2. Heading Style
def add_custom_heading(text, level=1):
    h = doc.add_heading(text, level=level)
    h.paragraph_format.space_before = Pt(12)
    h.paragraph_format.space_after = Pt(6)
    for run in h.runs:
        run.font.name = 'Times New Roman'
        run.font.color.rgb = RGBColor(0, 0, 0)
        run.bold = True
    return h

# 3. Paragraf Standar 1.5 Spasi
def add_body_p(text):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.first_line_indent = Inches(0.4) # Indent 1cm
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)
    return p
```

---

## 3. Best Practices
1. **Selalu Gunakan Heading Asli**: Gunakan Word Heading 1, 2, 3 agar fitur Navigation Pane dan Daftar Isi Otomatis di Microsoft Word berfungsi sempurna.
2. **Simpan Cadangan**: Simpan file hasil generasi di folder `D:\Game` dan buat salinan bersih di `Desktop\1. Office & Dokumen\`.
