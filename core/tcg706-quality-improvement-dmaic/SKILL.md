---
name: tcg706-quality-improvement-dmaic
description: "Prosedur 16 Lembar Praktikum (LP01-LP16) Manajemen Kualitas TCG706, DMAIC, Pareto, FMEA, A3."
---

# 🏆 TCG706 Quality Improvement DMAIC Master System

Panduan eksekusi terlengkap dan berstandar industri untuk mata kuliah **TCG706 - Praktikum Manajemen Kualitas** (Jurusan Teknik Grafika dan Penerbitan, Program Studi D4 Teknologi Rekayasa Cetak dan Desain Grafis 3 Dimensi, Politeknik Negeri Jakarta) di bawah kurikulum Ibu Marpuah (Bu Marpuat).

---

## 1. Filosofi & DNA Laporan Storytelling
Setiap Lembar Praktikum (LP) wajib disusun bukan sebagai laporan teoritis kering, melainkan **Quality Journey** berbasis masalah nyata di lantai produksi percetakan/kemasan dengan urutan DNA:
\text{CERITA} \rightarrow \text{MASALAH} \rightarrow \text{PERTANYAAN} \rightarrow \text{KONSEP} \rightarrow \text{EVIDENCE} \rightarrow \text{ANALISIS} \rightarrow \text{KEPUTUSAN} \rightarrow \text{OUTPUT} \rightarrow \text{JEMBATAN}

### Prinsip Mutlak:
1. **Mulai dari Masalah, Bukan dari Solusi**: Jangan pernah melompat ke kesimpulan solusi sebelum tahap Analyze selesai.
2. **Observation $\neq$ Root Cause**: Bedakan apa yang dilihat di lantai produksi (*symptom/phenomenon*), apa yang dikatakan operator (*testimony*), dan apa yang dibuktikan dengan data (*ground-truth evidence*).
3. **Data-Driven (Berpikir dengan Data)**: Setiap klaim waste, cacat, atau durasi make-ready harus didukung angka terukur ($, persen, menit, standard deviation).

---

## 2. Roadmap 16 Pertemuan (LP01 – LP16)
Roadmap praktikum terbagi dalam 4 fase DMAIC + 2 Milestone Evaluasi:

### FASE I: DEFINE — Memahami Masalah
- **LP01: Identifikasi Masalah & Kick-Off**  
  *Output*: Problem statement awal, screening kandidat masalah (*relevance, evidence, access, impact, feasibility*), alasan masalah penting.
- **LP02: Perumusan Masalah & Observasi Kualitas**  
  *Output*: Batasan masalah, tujuan project, charter v0.1, observasi langsung lantai kerja.
- **LP03: Pemetaan Proses (Process Mapping)**  
  *Output*: Diagram SIPOC (*Supplier, Input, Process, Output, Customer*), diagram alir alur kerja cetak.
- **LP04: Pengukuran Awal (Baseline)**  
  *Output*: Data historis awal, grafik kontrol awal, penetapan metric target.

### FASE II: MEASURE — Mengukur Masalah
- **LP05: Pengumpulan Data Kualitas**  
  *Output*: Check sheet, logbook observasi, data run chart lapangan ( \ge 30$ sampel).
- **LP06: Analisis Deskriptif & Pareto Analysis**  
  *Output*: Histogram sebaran data, Diagram Pareto (/20$ rule) mengidentifikasi 2 masalah terbesar penyumbang \%-80\%$ waste.
- **LP07: Voice of Customer (VOC) & Critical to Quality (CTQ)**  
  *Output*: Matriks translasi kebutuhan konsumen/standar industri menjadi parameter teknis terukur.
- **LP08: Kapabilitas Proses (, C_{pk}$)**  
  *Output*: Perhitungan indeks $ dan {pk}$ awal untuk melihat kemampuan mesin dan proses terhadap batas spesifikasi (USL, LSL).
- ⭐ **UTS PROJECT DEFENSE (Evaluasi LP01 – LP08)**: Presentasi kematangan masalah, baseline, dan kapabilitas proses.

### FASE III: ANALYZE — Mencari Akar Masalah
- **LP09: Diagram Sebab-Akibat (Fishbone / Ishikawa 5M+1E)**  
  *Output*: Pemetaan faktor Man, Machine, Method, Material, Measurement, Environment untuk masalah prioritas.
- **LP10: Analisis Lanjutan & Korelasi**  
  *Output*: Scatter diagram, korelasi variabel proses terhadap tingkat cacat, uji hipotesis.
- **LP11: Root Cause Analysis (5 Why Analysis)**  
  *Output*: Penelusuran 5 tingkat *Mengapa* hingga menemukan akar penyebab sistemik/prosedural.
- **LP12: Failure Mode and Effects Analysis (FMEA)**  
  *Output*: Tabel FMEA dengan skor *Severity* (S), *Occurrence* (O), *Detection* (D), dan kalkulasi *Risk Priority Number* (RPN = S $\times$ O $\times$ D).

### FASE IV: IMPROVE & CONTROL — Merancang & Menjaga Perbaikan
- **LP13: Perancangan Perbaikan (Countermeasure Design)**  
  *Output*: Matriks rencana tindakan perbaikan berdasar akar masalah FMEA.
- **LP14: Implementasi Perbaikan (Trial & Execution)**  
  *Output*: Eksekusi tindakan korektif di mesin (penyusunan checklist, standard visual, kalibrasi).
- **LP15: Verifikasi Hasil (Before vs After Verification)**  
  *Output*: Grafik perbandingan persentase waste sebelum vs sesudah perbaikan, pembuktian gap reduction.
- **LP16: Control Plan & Standardisasi**  
  *Output*: Update SOP resmi, visual control di mesin, rencana audit berkala, dan penutupan project.
- 🎓 **UAS FINAL REPORT & DEFENSE**: Pengumpulan Laporan Lengkap (LP01-LP16) + Presentasi Poster **A3 Report Quality Improvement**.

---

## 3. Acuan Standar A3 Report Proyek Offset (Heidelberg SM 74)
Berdasarkan dokumen acuan resmi:
- **Judul**: Pengurangan Waste Make-Ready pada Proses Cetak Offset Packaging
- **Mesin**: Heidelberg Speedmaster SM 74 (6 Warna)
- **Kondisi Baseline**: Total waste make-ready rata-rata ,72\%$.
- **Target**: Turun menjadi $\le 4,50\%$ dalam 3 bulan.
- **Dua Masalah Dominan Pareto (66% total waste)**:
  1. Setting warna lama (\%$)
  2. Registrasi tidak stabil (\%$)
- **Solusi Utama (Countermeasure)**:
  - Standard color starting parameter per jenis kertas.
  - Visual reference sample di setiap mesin cetak.
  - Checklist make-ready & SOP mounting plate yang terstandar.
  - Perawatan grippers, feed board, dan inking rollers.
- **Hasil Riil**: Waste make-ready turun dari ,72\%$ menjadi ,28\%$ (Penurunan sebesar ,2\%$ / Hemat $\approx$ Rp 28 juta/bulan).
