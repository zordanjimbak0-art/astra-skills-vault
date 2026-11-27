---
name: ppic-scheduling-mrp-calculator
description: "Modul perencanaan produksi grafika (PPIC), Master Production Schedule (MPS), Material Requirement Planning (MRP), kalkulasi Economic Order Quantity (EOQ), Safety Stock & Reorder Point (ROP), penjadwalan mesin (Gantt Chart), dan Line Balancing stasiun sablon kemasan silindris untuk praktikum PPIC TCG PNJ."
---

# PPIC Scheduling & Material Requirement Planning (MRP) Calculator

Modul spesialis perencanaan dan pengendalian produksi grafika (*Production Planning and Inventory Control* - PPIC) berbasis data nyata untuk industri cetak kemasan sablon silindris (**CV. SAKA AGUNG**), dirancang sesuai silabus akademik Jurusan Teknik Grafika dan Penerbitan (TGP) Politeknik Negeri Jakarta (PNJ) dengan dosen pengampu **Sahiba Sahila, S.T., M.T.**

---

## 1. Algoritma & Formula Matematis Inti

### A. Master Production Schedule (MPS) & Kapasitas Produksi
1. **Kapasitas Efektif Mesin ($K_e$):**
   $$K_e = W_{kerja} \times OEE \times V_{desain}$$
   - $W_{kerja}$: Jam kerja efektif (7 jam/hari = 420 menit)
   - $OEE$: *Overall Equipment Effectiveness* bengkel sablon (rata-rata 82% = $0{,}82$)
   - $V_{desain}$: Kecepatan stroke mesin sablon silindris pneumatik (25–30 cup/menit = 1.500–1.800 cup/jam)
   - $K_e \approx 7 \times 0{,}82 \times 1.500 \approx 8.610 \text{ cup/hari/mesin}$

2. **Perhitungan Waktu Alir Batch ($T_{batch}$):**
   $$T_{batch} = T_{setup} + \left( \frac{Q_{order} \times (1 + \alpha)}{R_{cetak}} \right) + T_{curing} + T_{packing}$$
   - $T_{setup}$: Waktu ganti mould jig & screen register (10–15 menit)
   - $Q_{order}$: Oplah pesanan bersih
   - $\alpha$: Alokasi susut / afval cetak ($2\% = 0{,}02$)
   - $R_{cetak}$: Run rate cetak aktual (25 cup/menit)
   - $T_{curing}$: Waktu stabilisasi panas heat gun Chin Fung ($Q \times 0{,}003$ menit)
   - $T_{packing}$: Waktu hitung & seal polybag 50 pcs ($Q / 50 \times 0{,}25$ menit)

---

### B. Material Requirement Planning (MRP) & Bill of Materials (BOM)
Untuk produk cetak sablon cup silindris (Single-color logo keliling):

```
Level 0: Cup Sablon Jadi (Finished Goods - FG)
├── Level 1: Cup Polos Bersih (Bahan Baku Utama - RAW) [Ratio: 1.02 pcs per FG]
├── Level 1: Tinta Toyo Polymate-G Campur (WIP) [Ratio: 0.08 - 0.12 gram per FG]
│    ├── Level 2: Tinta Pasta Murni Toyo Polymate-G [85% berat]
│    └── Level 2: Pelarut Pengencer Thinner M4 [15% berat]
├── Level 1: Screen T120 Bermotif (Tooling/Fixture) [Ratio: 1 screen per varian/order]
│    ├── Level 2: Rangka Aluminium 25x35 cm & Kasa T120
│    └── Level 2: Emulsi Ulano 133 + Sensitizer (20 gram)
└── Level 1: Kemasan Sekunder & Tersier (Packaging)
     ├── Level 2: Kantong Plastik Polybag Higienis (Ratio: 0.02 pack / FG; 1 per 50 cup)
     ├── Level 2: Dus Master Karton Gelombang (Ratio: 0.001 box / FG; 1 per 1.000 cup)
     └── Level 2: Lakban Coklat 2 Inch (Ratio: 0.0005 roll / FG)
```

Perhitungan Kebutuhan Bersih (*Net Requirement*):
$$N_t = \max(0, G_t - (I_{t-1} + SR_t - SS))$$
- $G_t$: Kebutuhan kotor (*Gross requirement*)
- $I_{t-1}$: Persediaan di tangan akhir periode sebelumnya (*On-hand inventory*)
- $SR_t$: Penerimaan terjadwal (*Scheduled receipts*)
- $SS$: Stok pengaman (*Safety Stock*)

---

### C. Manajemen Persediaan: EOQ, Safety Stock, & ROP
1. **Economic Order Quantity (EOQ) untuk Cup Polos:**
   $$EOQ = \sqrt{\frac{2 \times D \times S}{H}}$$
   - $D$: Permintaan tahunan (misal: 840.000 cup/tahun)
   - $S$: Biaya pemesanan per order (biaya ekspedisi/ongkir pickup pabrik = Rp 150.000)
   - $H$: Biaya simpan per cup per tahun (biaya sewa gudang + risiko debu/penyok = Rp 25/cup/tahun)
   - $EOQ = \sqrt{\frac{2 \times 840.000 \times 150.000}{25}} \approx 100.399 \text{ cup} \approx 100 \text{ dus master}$

2. **Safety Stock ($SS$):**
   $$SS = Z \times \sigma_L \times \sqrt{L}$$
   - $Z$: Skor servis level ($95\% \rightarrow Z = 1{,}65$)
   - $\sigma_L$: Deviasi standar permintaan harian ($\approx 1.500$ cup)
   - $L$: Lead time pengiriman dari pabrik Tangerang/Bekasi (2 hari)
   - $SS = 1{,}65 \times 1.500 \times \sqrt{2} \approx 3.500 \text{ cup}$ (atau 7 dus)

3. **Reorder Point (ROP):**
   $$ROP = (d \times L) + SS$$
   - $d$: Rata-rata konsumsi harian ($\approx 3.000$ cup/hari)
   - $L$: Lead time (2 hari)
   - $ROP = (3.000 \times 2) + 3.500 = 9.500 \text{ cup}$ (Saat stok di gudang tersisa 19 dus, admin PPIC wajib menerbitkan PO baru).

---

### D. Line Balancing & Waktu Siklus (Cycle Time)
Mengukur efisiensi lintasan 5 stasiun kerja CV Saka Agung:
1. Afdruk Screen (T120): $t_1 = 15$ mnt / job
2. Setup Mesin & Mould Jig: $t_2 = 10$ mnt / job
3. Cetak Sablon Silindris: $t_3 = 2{,}4$ detik / pcs ($25$ pcs/menit)
4. Pengeringan Curing Heat Gun: $t_4 = 1{,}8$ detik / pcs
5. Sortir QC & Packing: $t_5 = 2{,}0$ detik / pcs

- **Bottleneck Identifier:** Stasiun Cetak Sablon ($2{,}4$ detik/pcs) merupakan *process constraint*.
- **Line Efficiency ($E$):**
  $$E = \frac{\sum t_i}{n \times C_{max}} \times 100\%$$
