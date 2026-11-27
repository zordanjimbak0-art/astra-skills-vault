---
name: additive-manufacturing-3d-print
description: "Modul rekayasa manufaktur aditif 3D printing (FDM & SLA/Resin), parameter slicing (layer height, infill gyroid, wall thickness), toleransi dimensi kemasan, shrinkage allowance polimer, dan kalkulasi biaya prototipe 3D untuk Program Studi TRCDG 3D PNJ."
---

# Additive Manufacturing & 3D Prototyping Engineering

Modul spesialis manufaktur aditif (*3D Printing & Digital Fabrication*) untuk mata kuliah **Praktikum Manufaktur 3D** dan **Proses Produksi Produk 3D** Program Studi D4 Teknologi Rekayasa Cetak dan Desain Grafis 3D (TRCDG) Politeknik Negeri Jakarta.

---

## 1. Parameter Rekayasa Slicing (FDM & SLA Resin)

### A. Fused Deposition Modeling (FDM) - Filamen Termoplastik
1. **Ketebalan Lapisan (*Layer Height*):**
   - *Draft Speed:* $0{,}28 \text{ mm}$ (nozzle $0{,}4 \text{ mm}$)
   - *Standard Quality:* $0{,}20 \text{ mm}$ (keseimbangan waktu & kekuatan)
   - *High Resolution:* $0{,}12 \text{ mm}$ (akurasi detail kurva bodi kemasan)
   - Batas Fisik Nozzle: Maksimal $75\%$ dari diameter nozzle ($h_{max} \le 0{,}75 \times d_{nozzle}$).

2. **Pola & Kepadatan Isian (*Infill Pattern & Density*):**
   - *Prototype Visual Kemasan:* $15\% - 20\%$ Infill (Pola Grid atau Gyroid).
   - *Matras Jig Mesin Sablon Silindris (Beban Mekanis):* $40\% - 50\%$ Infill (Pola Gyroid 3D isotropik tahan tekanan pneumatik).
   - *Dinding Struktural (*Wall Line Count*):* Minimal 3–4 lapis garis perimeter ($1{,}2 - 1{,}6 \text{ mm}$) untuk ketahanan aus gesek.

3. **Temperatur & Karakteristik Termal Bahan:**
   - **PLA (Polylactic Acid):** Nozzle $195 - 210^\circ\text{C}$, Bed $50 - 60^\circ\text{C}$. Susut rendah ($0{,}2\% - 0{,}4\%$), sangat presisi untuk mockup kemasan.
   - **PETG:** Nozzle $230 - 245^\circ\text{C}$, Bed $70 - 80^\circ\text{C}$. Tahan bentur & kimia, cocok untuk jig bengkel sablon.
   - **ABS / ASA:** Nozzle $240 - 260^\circ\text{C}$, Bed $100 - 110^\circ\text{C}$ (Wajib Enclosure). Susut tinggi ($1{,}5\% - 2{,}0\%$).

---

### B. Stereolithography (SLA) & LCD Resin UV (405 nm)
1. **Waktu Eksposur (*Normal Exposure & Bottom Layers*):**
   - *Bottom Layer Count:* 4–6 lapis dengan waktu eksposur $25 - 35 \text{ detik}$ guna memastikan adhesi kuat ke build plate.
   - *Normal Layer Exposure:* $1{,}8 - 2{,}5 \text{ detik}$ per lapis ($50 \ \mu\text{m}$) pada mono-LCD.
2. **Kompensasi Sudut Orientasi Cetak (*Anti-Suction & Support*):**
   - Miringkan model $30^\circ - 45^\circ$ terhadap bidang LCD untuk meminimalkan luas penampang per lapis (*peel force reduction*).
   - Berikan lubang pelepas udara (*drain hole* $\varnothing \ge 2 \text{ mm}$) pada model berongga (*hollow*) untuk mencegah pecah tekanan vakum.

---

## 2. Kalkulasi Biaya Produksi Prototipe 3D (HPP 3D Print)

$$HPP_{3D} = B_{material} + B_{listrik} + B_{depresiasi} + B_{finishing}$$

1. **Biaya Bahan Baku ($B_{material}$):**
   $$B_{material} = \frac{\text{Berat Model (Gram)} \times (1 + \beta)}{1.000} \times \text{Harga Spool Filamen}$$
   - $\beta$: Faktor limbah support & purger ($5\% - 10\% = 0{,}05 - 0{,}10$).
   - Contoh: Model jig sablon 180 gram menggunakan PETG (Rp 180.000/kg):
     $$B_{material} = \frac{180 \times 1{,}08}{1.000} \times 180.000 = \text{Rp } 34.992$$

2. **Biaya Listrik Mesin ($B_{listrik}$):**
   - Daya rata-rata printer FDM: $150 \text{ Watt} = 0{,}15 \text{ kW}$.
   - Waktu cetak: $t$ jam. Tarif listrik: Rp 1.444,70 / kWh.
   $$B_{listrik} = 0{,}15 \times t \times 1.444{,}70$$

3. **Biaya Depresiasi & Perawatan ($B_{depresiasi}$):**
   - Harga printer Rp 5.000.000, estimasi umur pakai 3.000 jam cetak:
   $$Tarif_{depresiasi} = \frac{5.000.000}{3.000} \approx \text{Rp } 1.667 / \text{jam cetak}$$
