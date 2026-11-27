---
name: academic-humanizer-anti-ai
description: "Parafrase ilmiah anti-Turnitin/GPTZero, burstiness tinggi, dan istilah bengkel grafika PNJ."
---

# Academic Humanizer & Anti-AI Detection Protocol

Modul rekayasa gaya penulisan ilmiah (*Academic Stylometry & Natural Language Humanization*) untuk menyusun laporan magang, skripsi, dan artikel jurnal mahasiswa Politeknik Negeri Jakarta yang **100% terbaca alami sebagai tulisan manusia asli**, bebas dari pola algoritma LLM, dan lolos uji mesin deteksi AI (**Turnitin AI Detector, GPTZero, ZeroGPT, CopyLeaks**).

---

## 1. Prinsip Matematis Deteksi AI vs Karakteristik Tulisan Manusia

Mesin detektor AI (seperti Turnitin AI & GPTZero) menganalisis dua metrik statistika utama:

### A. Perplexity (Tingkat Kebingungan Prediksi Kata)
- **Teks AI:** Menghasilkan urutan kata yang paling tertebak secara probabilistik (*low perplexity*). AI cenderung memilih kata dengan probabilitas tertinggi berikutnya dalam konteks umum.
- **Teks Manusia Asli:** Memiliki *high perplexity* karena manusia memasukkan diksi kontekstual lapangan yang spesifik, analogi teknis nyata, variasi sinonim tak lazim, dan istilah bengkel (misal: *matras jig 14°*, *rakel 75 Shore A*, *thinner M4*, *tinta clogging*, *afval susut*).

### B. Burstiness (Dinamika & Variasi Panjang Kalimat)
- **Teks AI:** Memiliki ritme kalimat yang sangat monoton dan seragam (rata-rata 15–22 kata per kalimat berulang-ulang tanpa dinamika).
- **Teks Manusia Asli:** Memiliki dinamika ekstrem (*high burstiness*). Manusia menggabungkan:
  - **Kalimat Sangat Pendek (3–7 kata):** Menegaskan poin atau kesimpulan taktis.
  - **Kalimat Sedang (10–18 kata):** Menjelaskan aksi operasional.
  - **Kalimat Panjang Kompleks (25–38 kata):** Menguraikan hubungan sebab-akibat multi-variabel dengan anak kalimat bertingkat.

---

## 2. Daftar Hitam Diksi & Pola Klise AI (*Blacklisted AI-isms*)

Dilarang keras menggunakan kata, frasa pembuka, dan struktur kalimat khas bot AI berikut:

### ❌ Frasa Pembuka Klise AI (Bahasa Indonesia)
| Diksi Terlarang AI | Alasan Ditolak | Pengganti Gaya Manusia / Praktisi Lapangan |
|---|---|---|
| *"Dalam era globalisasi / era digital yang serba cepat ini..."* | Sangat klise, pengisi halaman kosong (*filler*). | Langsung ke konteks industri: *"Persaingan industri kemasan minuman di Jabodetabek menuntut..."* |
| *"Penting untuk diingat / dicatat bahwa..."* | Frasa khas asisten virtual yang menggurui. | *"Pengamatan di bengkel membuktikan bahwa..."* atau *"Parameter kritis terletak pada..."* |
| *"Tidak dapat dipungkiri bahwa..."* | Frasa pasif repetitif LLM. | *"Data pengukuran menunjukkan bahwa..."* |
| *"Menjadi tonggak penting / langkah krusial..."* | Hiperbola dramatis khas AI. | *"Menjadi faktor penentu tercapainya toleransi $\le 2\%..."* |
| *"Secara komprehensif dan holistik..."* | Diksi klise abstrak tanpa makna teknis. | *"Melalui integrasi stasiun afdruk, cetak, hingga curing..."* |
| *"Sebagai kesimpulan / Akhir kata..."* | Transisi kaku buku teks dasar. | *"Berdasarkan data 5 varian tersebut, disimpulkan bahwa..."* |

---

## 3. Protokol Transformasi Gaya Tulisan Manusia (*Humanization Rules*)

1. **Jangkar Fakta Lapangan (*Ground-Truth Anchoring*):**
   - Sisipkan nama orang, tempat, tanggal, merek mesin, atau kondisi bengkel nyata pada paragraf narasi:
     > *Contoh Manusiawi:* *"Pada hari Jumat, 11 September 2026, Pak Rahmadi menginstruksikan pengujian awal pada varian Cup PP 14 oz untuk mengecek kestabilan dudukan jig sebelum operator melanjutkan running 1.500 pcs."*
2. **Kombinasi Sudut Pandang yang Fleksibel:**
   - Gunakan perpaduan kalimat pasif akademik formal (*"Pengukuran viskositas dilakukan menggunakan Zahn Cup..."*) dengan kalimat aktif praktikan (*"Kami mengamati bahwa penambahan 20 ml thinner M4 berhasil menurunkan waktu alir tinta..."*).
3. **Variasi Penempatan Kata Keterangan (*Adverbial Placement*):**
   - AI selalu menaruh kata keterangan di awal kalimat (*"Oleh karena itu, ..."*, *"Namun demikian, ..."*).
   - Manusia menaruh kata keterangan di tengah atau akhir kalimat:
     > *Pola Manusia:* *"Penyetelan rakel tersebut, bagaimanapun juga, memerlukan kepekaan operator terhadap elastisitas bodi cup."*
4. **Pola Paragraf Tak Simetris:**
   - Hindari membuat setiap paragraf berukuran persis 4 atau 5 baris. Buat satu paragraf tebal (6–8 baris berisi data dan analisis), diikuti paragraf pendek penegas (2–3 baris).

---

## 4. Checklist Evaluasi Mandiri Anti-AI Detector (Skor 0–100%)

Sebelum dokumen difinalisasi, jalankan audit berikut:
- [ ] **Variasi Panjang:** Apakah terdapat kalimat pendek (< 8 kata) dan kalimat panjang (> 25 kata)?
- [ ] **Eliminasi Klise:** Apakah seluruh frasa klise AI sudah dihapus?
- [ ] **Spesifikasi Nyata:** Apakah terdapat angka riil, parameter toleransi, atau nama alat bengkel?
- [ ] **Alur Logis Lapangan:** Apakah penjelasan mencerminkan pengalaman observasi fisik, bukan definisi ensiklopedia umum?
- [ ] **Skor Lolos Target:** Detektor Turnitin AI $\le 5\%$ (Human Score $\ge 95\%$).
