---
name: long-form-docx-writer
description: "Skill untuk menghasilkan dokumen Word (.docx) laporan magang panjang, lengkap, dan akademis menggunakan python-docx. Mencakup arsitektur konten DNA Storytelling PNJ TCG706, pola pembuatan tabel presisi, paragraf justified, kop 3-kolom, dan eksport PDF via session bypass trick. Skill ini memastikan Claude menghasilkan konten PANJANG dan LENGKAP (tidak diringkas) untuk setiap LP yang diminta Komandan DAFFA."
---

# Long-Form DOCX Writer — TCG706 Laporan Magang PNJ

## Prinsip Utama: JANGAN RINGKAS

Setiap LP harus mengandung **DNA Storytelling** lengkap:
1. **CERITA** — Narasi pembuka kontekstual dari kondisi lapangan nyata
2. **MASALAH** — Identifikasi dengan data dan evidence, bukan asumsi
3. **KONSEP** — Teori/metodologi yang dipakai (DMAIC, SPC, FMEA, dll)
4. **EVIDENCE** — Data tabel, check sheet, kutipan lapangan
5. **ANALISIS** — Perhitungan statistika, komparasi, interpretasi
6. **KEPUTUSAN** — Kesimpulan berbasis data
7. **OUTPUT** — Quality Gate, checklist, deliverable
8. **JEMBATAN** — Koneksi eksplisit ke LP berikutnya

## Arsitektur Script python-docx yang Aman (Zero Hang)

### Template Helper Functions yang Terbukti Aman

```python
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ── SAFE XML — tidak menyebabkan Word COM hang ──────────────────
# AMAN: w:pBdr (border paragraf) — box/left border 
# AMAN: w:shd pada tcPr (cell shading)
# AMAN: w:tcBorders dengan w:val='nil' (hapus border tabel)
# AMAN: w:trPr dengan w:cantSplit (row tidak dipecah antar halaman)

# BERBAHAYA — JANGAN PAKAI:
# w:tcMar (cell margin via XML) → menyebabkan Word hang saat SaveAs PDF
# Gantikan dengan: paragraph space_before/space_after di dalam cell

def shd_cell(cell, fill_hex):
    """Cell background warna — AMAN"""
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill_hex)
    tcPr.append(shd)

def remove_borders(cell):
    """Hapus border sel tabel — AMAN"""
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement('w:tcBorders')
    for side in ('top','bottom','left','right','insideH','insideV'):
        b = OxmlElement(f'w:{side}')
        b.set(qn('w:val'), 'nil')
        tcBorders.append(b)
    tcPr.append(tcBorders)

def add_hr(doc, color='1B5E20', sz='6'):
    """Garis horizontal dekoratif — AMAN"""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(3)
    pPr = p._element.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    b = OxmlElement('w:bottom')
    b.set(qn('w:val'), 'single')
    b.set(qn('w:sz'), sz)
    b.set(qn('w:space'), '1')
    b.set(qn('w:color'), color)
    pBdr.append(b)
    pPr.append(pBdr)

def qnote(doc, text):
    """Kotak catatan kualitas hijau — AMAN (pBdr tanpa shd paragraf)"""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after  = Pt(5)
    p.paragraph_format.left_indent  = Cm(0.5)
    p.paragraph_format.right_indent = Cm(0.5)
    pPr = p._element.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    for side in ('top','bottom','left','right'):
        b = OxmlElement(f'w:{side}')
        b.set(qn('w:val'), 'single')
        b.set(qn('w:sz'), '4')
        b.set(qn('w:space'), '4')
        b.set(qn('w:color'), '4CAF50')
        pBdr.append(b)
    pPr.append(pBdr)
    r1 = p.add_run('Catatan Kualitas: ')
    r1.font.bold = True
    r1.font.size = Pt(11)
    r1.font.color.rgb = RGBColor(0x1B, 0x5E, 0x20)
    r2 = p.add_run(text)
    r2.font.size = Pt(11)
    r2.font.italic = True
    return p
```

## Standar Konten Per LP — Minimum Word Count

| LP | Tema | Target Paragraf | Target Tabel |
|----|------|----------------|-------------|
| LP01 | Kick-Off & Problem Definition | ≥ 15 paragraf body | ≥ 3 tabel |
| LP02 | Process Observation & SIPOC | ≥ 12 paragraf body | ≥ 2 tabel SIPOC+Deviasi |
| LP03 | Data Collection & Baseline | ≥ 10 paragraf body | ≥ 3 tabel (checklist+pareto) |
| LP04 | Quality Review 1 | ≥ 10 paragraf body | ≥ 3 tabel review |
| LP05 | VOC & CTQ | ≥ 12 paragraf body | ≥ 3 tabel |
| LP06-08 | Gap Analysis, SPC, Pareto | ≥ 10 paragraf body | ≥ 3 tabel |
| LP09-12 | Root Cause (5 Why, FMEA) | ≥ 12 paragraf body | ≥ 4 tabel |
| LP13-15 | Improve / Implementasi | ≥ 12 paragraf body | ≥ 3 tabel |
| LP16 | Control & Kesimpulan | ≥ 10 paragraf body | ≥ 3 tabel |

## Rules Anti-Ringkas

1. **JANGAN** tulis "... [dilanjutkan]" atau placeholder apapun
2. **WAJIB** menulis narasi body yang nyata, bukan stub/skeleton
3. **WAJIB** cantumkan angka riil: 8.71%, 7500 pcs, UCL 12.50%, dll
4. **WAJIB** nulis tabel data lengkap (15 baris checklist = 15 baris tabel)
5. Setiap `dna_tag()` harus diikuti minimal 3 paragraf body atau 1 tabel + narasi
6. Jembatan ke LP berikutnya harus 1 paragraf penuh (bukan 1 kalimat)

## PDF Export — Wajib Gunakan Session Bypass

Lihat skill `pdf-export-win-session` untuk pola yang benar.
Singkatnya: `subprocess.Popen(['cmd', '/c', 'start', '', 'python', worker_script])`
Lalu poll flag file sebagai sinyal selesai.
