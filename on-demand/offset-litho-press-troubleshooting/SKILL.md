---
name: offset-litho-press-troubleshooting
description: "Modul teknologi dan pemecahan masalah cetak offset litografi (Heidelberg Speedmaster SM 74 / GTO 52), kendali kesetimbangan tinta-air (ink-water balance), parameter air pembasah (fountain solution pH & konduktivitas), dan kalkulasi plano kertas untuk Praktikum Cetak Offset TRCDG PNJ."
---

# Offset Lithographic Press Operations & Defect Troubleshooting

Modul spesialis operasional mesin cetak offset lembaran (*Sheet-fed Offset Lithography*) untuk mata kuliah **Praktikum Cetak Offset** Program Studi D4 Teknologi Rekayasa Cetak dan Desain Grafis 3D (TRCDG) Politeknik Negeri Jakarta.

---

## 1. Parameter Kimiawi Air Pembasah (*Fountain Solution*)

Kesetimbangan Tinta-Air (*Ink-Water Balance*) adalah kunci mutu cetak offset:
1. **Derajat Keasaman (pH):**
   - Rentang Standar Ideal: **$4{,}8 - 5{,}5$**
   - Jika $\text{pH} < 4{,}5$ (Terlalu Asam):
     - Pelat aus lebih cepat (lapisan anodized terkorosi).
     - Pengeringan tinta terhambat (*drying retarder* pada garam kobalt pengering).
     - Menimbulkan pengapuran (*chalking*).
   - Jika $\text{pH} > 5{,}8$ (Terlalu Basa):
     - Tinta mengalami emulsifikasi berlebih (*over-emulsification*).
     - Timbul kabut kotor di area non-gambar (*scumming / tinting*).

2. **Daya Hantar Listrik (Konduktivitas):**
   - Rentang Standar: **$800 - 1.500 \ \mu\text{S/cm}$** di atas nilai dasar air baku.
   - Indikator penggantian larutan air pembasah: Ganti total jika konduktivitas melebihi **$2.500 \ \mu\text{S/cm}$** akibat kontaminasi kalsium/kertas.

3. **Kadar Alkohol / Isopropyl Alcohol (IPA):**
   - Konsentrasi: **$8\% - 12\%$** (atau pengganti bebas alkohol *fount additive* $3\% - 5\%$).
   - Fungsi: Menurunkan tegangan permukaan air dari $72 \text{ dyne/cm}$ menjadi $\approx 35 - 40 \text{ dyne/cm}$ agar lapisan air menyebar tipis dan merata di silinder pelat.

---

## 2. Matriks Pemecahan Cacat Cetak Offset (*Troubleshooting Matrix*)

| Jenis Cacat Cetak | Gejala Visual | Penyebab Akar (*Root Cause*) | Tindakan Korektif Operator |
|---|---|---|---|
| **Scumming** | Tinta menempel pada area non-gambar (dasar kertas kotor merata). | Volume air pembasah kurang; pH terlalu tinggi ($>5{,}8$); pelat kurang desensitisasi gum. | Naikkan bukaan rol air; cek pH & tambahkan konsentrat fount; cuci pelat dengan plate cleaner & gum. |
| **Tinting** | Noda warna tipis seragam seperti kabut pada seluruh permukaan cetak. | Tinta teremulsi parah ke dalam air pembasah (tegangan antarmuka rusak). | Kuras bak air pembasah; kurangi suplai air; ganti tinta yang kompatibel dengan fount. |
| **Hickey** | Titik putih berbentuk cincin dengan bintik hitam/warna di tengahnya. | Serpihan debu kertas kering atau kerak tinta kering menempel pada blanket/pelat. | Bersihkan permukaan blanket dan pelat; pasang penyapu rol (*hickey picker*); bersihkan bak tinta. |
| **Ghosting** | Bayangan samar motif cetakan sebelumnya muncul di area blok warna padat. | Rol penegang (*form roller*) tidak mampu meratakan suplai tinta pada area konsumsi tinggi. | Sesuaikan osilasi rol pembagi (*vibrator roller*); pasang unit rol pembantu *ghosting eliminator*. |
| **Set-off** | Tinta basah dari halaman bawah menjiplak ke punggung lembaran atas di delivery. | Tinta lambat kering; lapisan tinta terlalu tebal; tekanan tumpukan kertas terlalu berat. | Tingkatkan semprotan bedak anti set-off (*anti-set-off powder*); turunkan volume delivery tumpukan. |
| **Picking / Linting** | Serat kertas terangkat dan menempel di blanket, menghasilkan bintik putih. | Tack (daya lekat) tinta terlalu tinggi untuk kekuatan permukaan kertas (*surface strength* rendah). | Tambahkan senyawa penurun tack (*anti-tack paste* $1\% - 2\%$); bersihkan blanket berkala. |

---

## 3. Kalkulasi Plano Kertas & Inschiet (Kebutuhan Lembaran)

1. **Efisiensi Potong Kertas Plano:**
   $$\text{Out} = \max\left( \left\lfloor\frac{P_{plano}}{P_{cetak}}\right\rfloor \times \left\lfloor\frac{L_{plano}}{L_{cetak}}\right\rfloor, \ \left\lfloor\frac{P_{plano}}{L_{cetak}}\right\rfloor \times \left\lfloor\frac{L_{plano}}{P_{cetak}}\right\rfloor \right)$$

2. **Perhitungan Total Kebutuhan Plano Termasuk Inschiet:**
   $$N_{plano} = \left\lceil \frac{Q_{oplah} \times (1 + \% \text{inschiet})}{\text{Out}} \right\rceil$$
   - Standar Inschiet Offset Lembaran:
     - Cetak 1 Warna: $2\% - 3\%$
     - Cetak 4 Warna (CMYK): $5\% - 7\%$ (termasuk make-ready pasang pelat & stel warna 150–200 lembar per pass).
