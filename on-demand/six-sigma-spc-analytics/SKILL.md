---
name: six-sigma-spc-analytics
description: "Modul kalkulasi statistika kendali mutu industri grafika (SPC), analisis Pareto 80/20, peta kendali atribut p-chart/np-chart, kapabilitas proses Cp/Cpk, DPMO, dan plotting grafik resolusi tinggi untuk LP05-LP08 TCG706."
---

# Six Sigma Statistical Process Control (SPC) Analytics

Modul spesialis kendali mutu statistika industri percetakan dan pengemasan untuk mata kuliah **TCG706 - Praktikum Manajemen Kualitas** (Fase MEASURE: LP05 s.d. LP08).

---

## 1. Rumus Matematis Standar (Zero-Hallucination)

### A. Analisis Pareto (80/20 Rule)
1. Urutkan jenis cacat berdasarkan frekuensi (f_i) secara descending:
   f_1 >= f_2 >= ... >= f_k
2. Hitung persentase kontribusi per jenis cacat:
   P_i = (f_i / sum(f)) * 100%
3. Hitung persentase kumulatif:
   C_i = sum_{j=1}^i P_j
4. Identifikasi Vital Few (C_i <= 80%) vs Trivial Many (C_i > 80%).

---

### B. Peta Kendali Atribut (p-Chart & np-Chart)
Digunakan untuk data diskrit/atribut cacat sablon cup pada oplah bervariasi (p-chart) atau oplah konstan (np-chart).

1. **Rata-rata Proporsi Cacat (p_bar)**:
   p_bar = sum(d_i) / sum(n_i)
   (di mana d_i = jumlah cacat job ke-i, n_i = total oplah job ke-i, m = jumlah job)

2. **Batas Kendali p-Chart (Tiap Job i)**:
   UCL_i = p_bar + 3 * sqrt(p_bar * (1 - p_bar) / n_i)
   CL = p_bar
   LCL_i = max(0, p_bar - 3 * sqrt(p_bar * (1 - p_bar) / n_i))

3. **Kondisi Khusus Subkelompok Konstan (np-Chart)**:
   CL = n * p_bar
   UCL = n * p_bar + 3 * sqrt(n * p_bar * (1 - p_bar))
   LCL = max(0, n * p_bar - 3 * sqrt(n * p_bar * (1 - p_bar)))

---

### C. Indeks Kapabilitas Proses (Cp dan Cpk)
Mengukur kemampuan mesin dan proses sablon silindris terhadap spesifikasi batas toleransi:
- USL = Upper Specification Limit (Batas Toleransi Maksimal, misal 2,00% = 0,020)
- LSL = Lower Specification Limit (Batas Toleransi Minimal, 0,00%)

1. **Potensi Kapabilitas (Cp)**:
   Cp = (USL - LSL) / (6 * sigma)

2. **Kapabilitas Aktual (Cpk)**:
   Cpk = min((USL - mu) / (3 * sigma), (mu - LSL) / (3 * sigma))

Evaluasi Standar:
- Cpk < 1.00: Proses tidak kapabel (menghasilkan banyak reject di luar toleransi).
- 1.00 <= Cpk < 1.33: Proses cukup/marjinal, membutuhkan pengawasan ketat.
- Cpk >= 1.33: Proses kapabel dan stabil memenuhi spesifikasi konsumen.

---

### D. Defect Per Million Opportunities (DPMO) & Sigma Level
DPMO = (D / (U * O)) * 10^6
- D = Total cacat ditemukan
- U = Total unit diperiksa
- O = Jumlah peluang cacat per unit (untuk sablon cup = 5: miring, doubling, bleeding, clogging, pudar)

Sigma Level = NormSInv(1 - DPMO / 10^6) + 1.5

---

## 2. Standar Visualisasi Grafik Python (Matplotlib)
Setiap grafik yang digenerate untuk laporan PNJ wajib memenuhi aturan tipografi:
1. **Font**: Times New Roman (ukuran 10–12 pt).
2. **DPI**: Minimal 300 DPI untuk kualitas cetak tajam.
3. **Format**: PNG dengan latar belakang putih solid (`facecolor='white'`).
4. **Color Palette**: Biru formal `#1F4E79`, Merah kendali `#C00000`, Abu-abu netral `#7F7F7F`.
