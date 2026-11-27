---
name: color-management-prepress-icc
description: "Modul teknologi manajemen warna grafika, kalibrasi profil ICC, kalkulasi perbedaan warna Delta E (CIEDE2000), densitometri Status E/T, kalkulasi dot gain (Murray-Davies), trapping pra-cetak, dan sudut raster CMYK untuk mata kuliah Pengantar Teknologi Warna dan Pre-press TRCDG PNJ."
---

# Color Management, Pre-press, & ICC Profiling

Modul spesialis teknologi reproduksi warna dan rekayasa pra-cetak (*Pre-press*) untuk Program Studi D4 Teknologi Rekayasa Cetak dan Desain Grafis 3D (TRCDG) Jurusan Teknik Grafika dan Penerbitan Politeknik Negeri Jakarta.

---

## 1. Rumus & Perhitungan Matematis Kendali Warna

### A. Perbedaan Warna $\Delta E$ (CIELAB & CIEDE2000)
1. **Formula Klasik CIE $L^*a^*b^*$ ($\Delta E^*_{ab}$):**
   $$\Delta E^*_{ab} = \sqrt{(\Delta L^*)^2 + (\Delta a^*)^2 + (\Delta b^*)^2}$$
   - Toleransi Industri Grafika: $\Delta E \le 2{,}0$ (Lolos QC / Tidak terlihat mata awam), $\Delta E > 3{,}5$ (Reject konsumen).
2. **Formula CIEDE2000 ($\Delta E_{00}$ - ISO 12647-2):**
   $$\Delta E_{00} = \sqrt{\left(\frac{\Delta L'}{k_L S_L}\right)^2 + \left(\frac{\Delta C'}{k_C S_C}\right)^2 + \left(\frac{\Delta H'}{k_H S_H}\right)^2 + R_T \left(\frac{\Delta C'}{k_C S_C}\right)\left(\frac{\Delta H'}{k_H S_H}\right)}$$
   - Mengoreksi persepsi visual manusia pada area biru jenuh (*rotation term* $R_T$) dan netralitas abu-abu.

---

### B. Densitometri Optis & Pertambahan Nilai Nada (Dot Gain / TVI)
1. **Densitas Optis Pantulan ($D$):**
   $$D = \log_{10} \left(\frac{1}{R}\right) = \log_{10} \left(\frac{I_0}{I}\right)$$
   - Standar Densitas Solid ISO 12647-2 Kertas Coated:
     - Cyan ($C$): $1{,}40 - 1{,}50$
     - Magenta ($M$): $1{,}45 - 1{,}55$
     - Yellow ($Y$): $1{,}05 - 1{,}15$
     - Black ($K$): $1{,}70 - 1{,}85$

2. **Formula Dot Area Murray-Davies (TVI):**
   $$\% \text{Dot Area} = \frac{1 - 10^{-(D_t - D_0)}}{1 - 10^{-(D_s - D_0)}} \times 100\%$$
   - $D_t$: Densitas nada tengah (misal patch 50%)
   - $D_s$: Densitas blok padat (*solid*)
   - $D_0$: Densitas kertas putih (*paper substrate*)
   - **TVI Target pada 50%:** $14\% \pm 3\%$ (Nilai terukur aktual $\approx 64\%$).

3. **Koreksi Yule-Nielsen (Efek Penetrasi Cahaya / Optical Dot Gain):**
   $$\% \text{Dot Area}_{YN} = \frac{1 - 10^{-(D_t - D_0)/n}}{1 - 10^{-(D_s - D_0)/n}} \times 100\%$$
   - Faktor $n \approx 1{,}5 - 2{,}0$ untuk kertas coated/uncoated.

---

### C. Sudut Raster Layar (Screen Angles) & Moire Prevention
Untuk mencegah cacat pola interferensi (*Moiré pattern*) pada cetak 4 warna CMYK:
- **Black ($K$):** $45^\circ$ (Sudut paling dominan / paling tidak mencolok bagi mata)
- **Magenta ($M$):** $75^\circ$ (Selisih $30^\circ$ dari Black)
- **Cyan ($C$):** $15^\circ$ (Selisih $30^\circ$ dari Black)
- **Yellow ($Y$):** $0^\circ$ atau $90^\circ$ (Warna paling terang, ditempatkan pada sudut paling sensitif)

---

### D. Parameter Trapping Pra-Cetak (Choke & Spread)
1. **Spread (Pelebaran Objek Terang):**
   - Ketika objek berwarna terang berada di atas latar belakang gelap $\rightarrow$ Garis luar objek terang dilebarkan $0{,}10 - 0{,}15 \text{ mm}$ ($0{,}28 - 0{,}42 \text{ pt}$).
2. **Choke (Pengecilan Lubang Gelap):**
   - Ketika latar belakang terang melubangi objek gelap $\rightarrow$ Lubang dikecilkan agar register mekanis tidak bocor putih.
