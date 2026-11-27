---
name: graphic-cost-estimator-hpp
description: "Modul estimasi biaya produksi grafika, penentuan Harga Pokok Produksi (HPP/COGS) cetak kemasan sablon cup silindris, kalkulasi konsumsi tinta per cm2, biaya afval susut 2%, tarif mesin dan tenaga kerja, penetapan harga jual katalog, dan analisis Break-Even Point (BEP)."
---

# Graphic Cost Estimator & Harga Pokok Produksi (HPP) Grafika

Modul spesialis kalkulasi biaya industri percetakan dan pengemasan untuk menghitung **Harga Pokok Produksi (HPP / Cost of Goods Sold)** secara akurat, ilmiah, dan *zero-hallucination* pada lini sablon cup silindris di **CV. SAKA AGUNG**.

---

## 1. Komponen Biaya Produksi (Standar Akuntansi Biaya Manufaktur)

$$HPP_{Total} = BBB + BTKL + BOP$$

Di mana:
1. **BBB (Biaya Bahan Baku Langsung):**
   - Cup Polos ($C_{cup}$): Sesuai jenis dan gramatur (PP Oval 14 oz, 16 oz, PP Datar, PP Injeksi, PET).
   - Tinta Sablon Murni Toyo Polymate-G ($C_{ink}$): Dihitung berdasarkan luas area cetak logo ($cm^2$), ketebalan deposit tinta screen T120 ($\approx 12 \ \mu m$), dan berat jenis tinta ($\approx 1{,}05 \ g/cm^3$).
   - Pelarut Thinner M4 ($C_{thinner}$): 15% dari konsumsi tinta.
   - Faktor Afval / Susut Produksi ($\alpha = 2\% = 0{,}02$):
     $$BBB = \left[ C_{cup} + (Luas \times \text{Konsumsi} \times \text{Harga}_{tinta}) + C_{thinner} \right] \times (1 + \alpha)$$

2. **BTKL (Biaya Tenaga Kerja Langsung):**
   - Upah Operator Mesin Sablon & Asisten QC per jam ($U_{jam} \approx \text{Rp } 25.000 / \text{jam}$).
   - Output rata-rata per jam: $1.500 \text{ cup/jam}$.
   - Biaya Tenaga Kerja per cup ($BTKL_{pcs}$):
     $$BTKL_{pcs} = \frac{U_{jam}}{\text{Kapasitas per Jam}} = \frac{25.000}{1.500} \approx \text{Rp } 16{,}67 / \text{cup}$$

3. **BOP (Biaya Overhead Pabrik):**
   - **BOP Variabel:**
     - Listrik Mesin Sablon Silindris (Motor pneumatik 350 W) + Heat Gun Chin Fung (1.600 W) = Total 1,95 kW.
     - Biaya KWh industri R2 (Rp 1.444,70 / kWh):
       $$Tarif_{listrik}/jam = 1{,}95 \times 1.444{,}70 = \text{Rp } 2.817 / \text{jam} \rightarrow \frac{2.817}{1.500} \approx \text{Rp } 1{,}88 / \text{cup}$$
     - Kemasan Polybag (isi 50): Rp 250 / pack $\rightarrow$ Rp 5,00 / cup.
     - Dus Master Karton (isi 1.000): Rp 8.500 / dus $\rightarrow$ Rp 8,50 / cup.
     - Lakban & Label Barcode: Rp 1,50 / cup.
   - **BOP Tetap (Depresiasi & Fasilitas):**
     - Amortisasi Pembuatan Screen Afdruk T120 (Aluminium + Ulano 133 = Rp 45.000 per screen). Dibebankan rata per minimum order (1.000 cup) = Rp 45,00 / cup (atau diserap jika repeat order).
     - Depresiasi Mesin Sablon Semi-Otomatis (Harga Rp 18.000.000, masa pakai 5 tahun, 100.000 cup/bulan): Rp 3,00 / cup.
     - Sewa Bangunan Bengkel & Utilitas Air: Rp 4,50 / cup.

---

## 2. Matriks Estimasi HPP per Varian Produk (CV. Saka Agung)

| Parameter Biaya | PP Oval 14 oz (7g) | PP Oval 16 oz (8g) | PP Injeksi 12 oz (11g) | PP Datar 12 oz (5.5g) | PET 10 oz (12g) |
|---|:---:|:---:|:---:|:---:|:---:|
| **Harga Cup Polos (Dus)** | Rp 360 | Rp 410 | Rp 590 | Rp 305 | Rp 680 |
| **Tinta Polymate + M4 (1 warna)** | Rp 18 | Rp 22 | Rp 18 | Rp 16 | Rp 24 (PET Ink) |
| **Allowance Afval Susut (2%)** | Rp 7,56 | Rp 8,64 | Rp 12,16 | Rp 6,42 | Rp 14,08 |
| **BTKL (Operator & QC)** | Rp 16,67 | Rp 16,67 | Rp 16,67 | Rp 16,67 | Rp 16,67 |
| **BOP Listrik & Pengeringan** | Rp 1,88 | Rp 1,88 | Rp 1,88 | Rp 1,88 | Rp 1,88 |
| **BOP Packing (Dus & Polybag)** | Rp 15,00 | Rp 15,00 | Rp 15,00 | Rp 15,00 | Rp 15,00 |
| **BOP Screen & Depresiasi** | Rp 7,50 | Rp 7,50 | Rp 7,50 | Rp 7,50 | Rp 7,50 |
| **TOTAL HPP (COGS / Cup)** | **Rp 426,61** | **Rp 481,69** | **Rp 661,21** | **Rp 368,47** | **Rp 759,13** |
| **Harga Jual Katalog Saka Agung** | **Rp 580** | **Rp 650** | **Rp 880** | **Rp 510** | **Rp 1.050** |
| **Gross Margin (Rp / Cup)** | **Rp 153,39** | **Rp 168,31** | **Rp 218,79** | **Rp 141,53** | **Rp 290,87** |
| **Gross Margin (%)** | **26,45%** | **25,89%** | **24,86%** | **27,75%** | **27,70%** |

---

## 3. Analisis Break-Even Point (BEP) Bengkel Sablon

Biaya Tetap Bulanan Total ($FC$):
- Gaji Kepala Bengkel & Staff: Rp 6.000.000
- Sewa Tempat Workshop Tapos: Rp 2.500.000
- Depresiasi 2 Unit Mesin & Screen: Rp 800.000
- Internet & Administrasi: Rp 500.000
- **Total Fixed Cost ($FC$): Rp 9.800.000 / bulan**

Rata-rata Margin Kontribusi per Cup ($P - VC$): $\approx \text{Rp } 170 / \text{cup}$.

$$BEP_{Unit} = \frac{FC}{P - VC} = \frac{9.800.000}{170} \approx 57.647 \text{ cup / bulan}$$

$$BEP_{Rupiah} = BEP_{Unit} \times \bar{P} = 57.647 \times \text{Rp } 650 \approx \text{Rp } 37.470.550 / \text{bulan}$$

*Kesimpulan Taktis:* CV. Saka Agung mencapai titik impas operasional pada volume cetak $\approx 58.000 \text{ cup/bulan}$ (ekuivalen $\approx 58$ dus master), yang biasanya terpenuhi dalam 7–8 hari kerja produksi.
