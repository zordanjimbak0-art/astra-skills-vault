---
name: tpm-oee-machine-maintenance
description: "Modul rekayasa perawatan mesin grafika, Total Productive Maintenance (TPM 8 Pilar), Autonomous Maintenance (Jishu Hozen), kalkulasi Overall Equipment Effectiveness (OEE), MTBF, MTTR, dan jadwal preventif pelumasan untuk Praktikum Perawatan Mesin TRCDG PNJ."
---

# Total Productive Maintenance (TPM) & OEE Analytics

Modul spesialis rekayasa keandalan (*Reliability Engineering*) dan perawatan mesin industri percetakan/kemasan untuk mata kuliah **Praktikum Perawatan Mesin** Program Studi D4 Teknologi Rekayasa Cetak dan Desain Grafis 3D (TRCDG) Politeknik Negeri Jakarta.

---

## 1. Rumus Matematis Overall Equipment Effectiveness (OEE)

OEE mengukur efektivitas pemanfaatan mesin cetak terhadap potensi maksimalnya:

$$\text{OEE} = A \times P \times Q$$

Di mana:
1. **Ketersediaan Mesin (*Availability* - $A$):**
   $$A = \frac{\text{Operating Time}}{\text{Planned Production Time}} = \frac{\text{Loading Time} - \text{Downtime}}{\text{Loading Time}} \times 100\%$$
   - *Downtime*: Kerusakan mesin (*breakdown*), waktu set-up ganti pekerjaan (*make-ready*), dan waktu ganti pelat/screen.

2. **Efisiensi Kinerja (*Performance Rate* - $P$):**
   $$P = \frac{\text{Total Output} \times \text{Ideal Cycle Time}}{\text{Operating Time}} = \frac{\text{Total Lembar/Cup}}{\text{Operating Time} \times \text{Kecepatan Desain}} \times 100\%$$
   - Mengukur kerugian akibat mesin berjalan di bawah kecepatan nominal (*reduced speed*) atau berhenti sesaat (*minor stops* $< 5$ menit).

3. **Tingkat Kualitas Hasil (*Quality Rate* - $Q$):**
   $$Q = \frac{\text{Good Output}}{\text{Total Output}} = \frac{\text{Total Output} - \text{Total Cacat / Afval}}{\text{Total Output}} \times 100\%$$

*Benchmark Standar Dunia (World Class OEE):*
- $A \ge 90{,}0\%$
- $P \ge 95{,}0\%$
- $Q \ge 99{,}0\%$
- **Target OEE World Class $\ge 85{,}0\%$** (Rata-rata industri grafika nasional $\approx 65\% - 75\%$).

---

## 2. Metrik Keandalan: MTBF dan MTTR

1. **Mean Time Between Failures (MTBF):**
   $$\text{MTBF} = \frac{\text{Total Operating Time (Jam)}}{\text{Jumlah Kerusakan (Breakdowns)}}$$
   - Mengukur keandalan (*reliability*) mesin. Semakin tinggi MTBF, semakin stabil mesin beroperasi tanpa gangguan.

2. **Mean Time To Repair (MTTR):**
   $$\text{MTTR} = \frac{\text{Total Waktu Perbaikan (Jam)}}{\text{Jumlah Kerusakan (Breakdowns)}}$$
   - Mengukur kemampuan perbaikan (*maintainability*) tim mekanik. Target: $\text{MTTR} \le 1{,}5 \text{ jam}$.

---

## 3. Tujuh Langkah Autonomous Maintenance (Jishu Hozen)

Pilar TPM yang memberdayakan operator cetak merawat mesin secara mandiri:
1. **Langkah 1: Pembersihan Awal (*Initial Cleaning*):** Menyingkirkan debu kertas, sisa kerak tinta, pelumas bocor; menemukan titik cacat tersembunyi (*F-Tags*).
2. **Langkah 2: Penanganan Sumber Pengotoran (*Countermeasures at Source*):** Memasang penutup atau pelindung agar serbuk bedak anti set-off tidak masuk ke gear transmisi.
3. **Langkah 3: Standar Pembersihan & Pelumasan (*Cleaning & Lubrication Standards*):** Membuat checklist harian inspeksi pelumasan (durasi maksimal 10 menit/hari).
4. **Langkah 4: Inspeksi Umum (*General Inspection*):** Pelatihan mekanik dasar untuk operator (tegangan sabuk v-belt, tekanan angin pneumatik 6 bar, kelurusan rol).
5. **Langkah 5: Inspeksi Mandiri (*Autonomous Inspection*):** Operator melakukan penyetelan mandiri rakel, gripper, dan feeder.
6. **Langkah 6: Standardisasi & Visual Management (*Workplace Organization*):** Pemasangan batas visual warna hijau-kuning-merah pada manometer angin dan level oli.
7. **Langkah 7: Penerapan Penuh (*All-out Autonomous Maintenance*):** Budaya Kaizen perbaikan terus-menerus tanpa bergantung teknisi luar.
