---
name: fmea-ishikawa-diagrammer
description: "Modul pembangkit diagram tulang ikan (Fishbone / Ishikawa 5M+1E), pohon analisis 5-Why, dan kalkulasi Risk Priority Number (RPN) Failure Mode and Effects Analysis (FMEA) untuk fase ANALYZE LP09-LP12 TCG706."
---

# FMEA & Ishikawa Diagrammer (Root Cause Analysis)

Modul spesialis analisis akar masalah kualitas industri cetak dan kemasan untuk mata kuliah **TCG706 - Praktikum Manajemen Kualitas** (Fase ANALYZE: LP09 s.d. LP12).

---

## 1. Diagram Sebab-Akibat (Fishbone / Ishikawa 5M+1E)

Pemetaan akar penyebab untuk cacat sablon silindris kemasan cup wajib mencakup 6 pilar standar manufaktur:

1. **MAN (Manusia / Tenaga Kerja)**:
   - Pengalaman operator dalam menyetel viskositas tinta polymate secara manual.
   - Kelelahan visual (eye fatigue) saat menyortir ribuan cup di meja mesin.
   - Kepatuhan terhadap SOP pencampuran pelarut M4.

2. **MACHINE (Mesin & Peralatan)**:
   - Kelonggaran baut dudukan moulding jig silindris akibat getaran motor running.
   - Ketidakstabilan stroke rakel (tekanan pneumatic/manual tidak merata).
   - Penurunan elastisitas karet rakel sablon (squeegee wear).

3. **METHOD (Metode & Prosedur)**:
   - Penyetelan ganjal moulding cup dilakukan tanpa jig ukur presisi (kira-kira).
   - Tidak adanya standarisasi rasio tetes thinner M4 per 100 gram tinta.
   - Waktu paparan heat gun yang tidak konsisten antar operator.

4. **MATERIAL (Bahan Baku & Penolong)**:
   - Fluktuasi tegangan permukaan cup plastik (surface energy bahan PP vs PET).
   - Tingkat volatilitas (kecepatan penguapan) solvent thinner M4.
   - Ketegangan kain screen sablon (mesh tension 100T–120T).

5. **MEASUREMENT (Pengukuran & Inspeksi)**:
   - Ketiadaan alat ukur viskositas presisi (Zahn Cup / Ford Cup) di meja produksi.
   - Perbedaan persepsi limit cacat miring antara QC Internal (Pak Rahmadi) dan Customer UMKM.
   - Keterbatasan pencahayaan (Lux) pada area sortir inspeksi.

6. **ENVIRONMENT (Lingkungan Kerja)**:
   - Suhu ruangan tinggi mempercepat pengeringan tinta di lubang screen (clogging).
   - Debu dan partikel udara menempel pada permukaan cup sebelum di-print.

---

## 2. Analisis 5 Why (Penelusuran Akar Masalah Mendalam)

Setiap rantai Why harus menghubungkan gejala (symptom) hingga ke akar sistemik:
Gejala Fisik -> Kondisi Operasi -> Praktek Kerja -> Ketiadaan Standar -> Kelemahan Sistemik

Contoh Kasus Clogging Sablon Cup:
1. Why 1: Mengapa teks resep pada cup putus-putus? -> Tinta mengering di pori-pori screen mesh.
2. Why 2: Mengapa tinta cepat mengering? -> Pelarut thinner M4 menguap terlalu cepat di cuaca panas.
3. Why 3: Mengapa penguapan tidak diantisipasi? -> Operator tidak menambahkan retarder atau menambah thinner secara berkala.
4. Why 4: Mengapa operator tidak menambah thinner berkala? -> Tidak ada jadwal waktu atau batas visual viskositas yang ditentukan.
5. Why 5 (Root Cause): Ketiadaan SOP kontrol viskositas berkala dan alat ukur viskositas di stasiun mesin silindris.

---

## 3. Failure Mode and Effects Analysis (FMEA)

Kalkulasi Prioritas Risiko (Risk Priority Number):
RPN = Severity * Occurrence * Detection

Skala Penilaian (1–10):
- **Severity (S)**: Tingkat keparahan dampak cacat terhadap konsumen/proses (1 = Tidak terasa, 10 = Berbahaya/Produk ditolak total).
- **Occurrence (O)**: Frekuensi kemungkinan terjadinya kegagalan (1 = Sangat jarang, 10 = Selalu terjadi).
- **Detection (D)**: Kemudahan deteksi sebelum produk sampai ke customer (1 = Pasti terdeteksi oleh QC, 10 = Sangat sulit terdeteksi).

Aturan Tindakan Korektif:
- Nilai RPN >= 100 atau nilai S >= 8 Wajib diberikan tindakan perbaikan langsung (Countermeasure Action).
