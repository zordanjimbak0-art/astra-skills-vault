---
name: flowchart-iso5807-standardizer
description: "Standar resmi notasi diagram alir industri grafika & rekayasa proses berbasis ISO 5807:1985 / ANSI, panduan makna bentuk geometri (terminator, proses, keputusan belah ketupat, I/O jajaran genjang, dokumen gelombang, konektor), aturan panah alir, dan pencegahan kesalahan logika diagram untuk tugas PPIC dan SOP bengkel."
---

# Industrial Flowchart Standardizer (ISO 5807 & ANSI Guidelines)

Modul spesialis perancangan diagram alir proses (*Flowchart & Process Mapping*) berstandar internasional **ISO 5807:1985** (Information processing — Documentation symbols and conventions for data, program and system flowcharts, network charts and system resources) untuk tugas mata kuliah **PPIC, Manajemen Kualitas, dan Standar Operasional Prosedur (SOP) Industri Percetakan PNJ**.

---

## 1. Anatomi & Makna Geometris Simbol Flowchart Standar (ISO 5807)

Setiap bentuk geometris dalam diagram alir memiliki fungsi semantik mutlak dan **DILARANG TERTUKAR**:

| Simbol Geometris | Nama Resmi Simbol | Makna Operasional di Industri Percetakan & Grafika | Contoh Penggunaan Nyata (CV. Saka Agung) |
|---|---|---|---|
| **Oval / Rounded Capsule** | **Terminator** | Titik inisiasi awal (*Start/Mulai*) atau titik penghentian akhir (*Stop/Selesai*) dari suatu sistem alur. | • *MULAI: Penerimaan Order Pelanggan*<br>• *SELESAI: Penyerahan Barang ke Gudang* |
| **Persegi Panjang (Rectangle)** | **Process / Activity** | Operasi pengerjaan fisik, pemrosesan mekanis bahan, kalkulasi data, penyetelan mesin, atau penanganan bahan. | • *Setup Moulding Matras Jig 14°*<br>• *Running Cetak Sablon Silindris*<br>• *Curing Heat Gun 40°C* |
| **Belah Ketupat (Diamond)** | **Decision** | Titik pengujian kondisi atau keputusan kendali mutu (*QC Inspection*). **Wajib memiliki minimal 2 jalur panah keluar bertanda (Ya/Tidak, Lolos/Reject).** | • *Bahan & Screen Sesuai SPK?*<br>• *QC First Piece Lolos Standar?*<br>• *Cacat Cetak $\le 2{,}00\%$?* |
| **Jajaran Genjang (Parallelogram)** | **Data / Input-Output (I/O)** | Penerimaan material fisik atau data dari luar sistem, serta pengeluaran produk/data ke pihak eksternal. | • *Input: Terima Cup Polos 15.000 Pcs*<br>• *Output: Serah Terima Cup ke Ekspedisi* |
| **Persegi Dasar Gelombang (Document)** | **Document** | Masukan atau luaran dalam bentuk dokumen fisik lembaran kertas, formulir, atau laporan cetak resmi. | • *Surat Perintah Kerja (SPK)*<br>• *Master Job Ticket (JT-CUP)*<br>• *Tally Sheet Pencatatan Afval* |
| **Persegi Garis Ganda Sisi (Predefined Process)** | **Subroutine / Predefined SOP** | Proses atau prosedur kerja kompleks yang telah memiliki dokumen SOP tersendiri di luar diagram utama. | • *SOP Pencucian & Pemulihan Screen T120*<br>• *SOP Pengujian Adhesi ASTM D3359* |
| **Lingkaran Kecil (Circle)** | **On-Page Connector** | Penghubung alur antar-bagian yang terpisah dalam satu halaman yang sama guna menghindari garis panah saling bertabrakan. | • Simbol lingkaran bertuliskan huruf *'A'*, *'B'*, atau *'1'*. |
| **Segi Lima Rumah Terbalik (Pentagon)** | **Off-Page Connector** | Penghubung alur proses yang berpindah ke lembar/halaman berikutnya pada dokumen teknis bertingkat. | • Menghubungkan akhir halaman 1 ke awal alur di halaman 2. |
| **Silinder (Cylinder)** | **Data Store / Database** | Penyimpanan data inventaris, pencatatan sistem ERP, atau pencatatan master stok bahan baku bengkel. | • *Database Kartu Stok Gudang Cup Polos*<br>• *Sistem Pencatatan Order Marketplace* |

---

## 2. Aturan Ketat Garis Alir (*Flowline Rules & Logic*)

1. **Arah Baku Alur:**
   - Garis panah alir utama wajib bergerak dari **Atas ke Bawah (*Top-to-Bottom*)** atau dari **Kiri ke Kanan (*Left-to-Right*)**.
2. **Kaidah Percabangan Belah Ketupat (*Decision Branching*):**
   - Jalur positif (**YA / LOLOS / PASS**) diarahkan lurus ke bawah menuju proses berikutnya.
   - Jalur negatif (**TIDAK / REVISI / REJECT**) diarahkan menyamping ke kanan atau kiri, kemudian membentuk garis loop kembali ke stasiun sebelum keputusan.
   - **Setiap panah keluar dari Belah Ketupat WAJIB diberi label teks tegas** (misal: `"YA"`, `"TIDAK (Re-setting Rakel/Tinta)"`, `"REJECT (Karantina Afval)"`).
3. **Konvergensi Alur (Pertemuan Panah):**
   - Dua anak panah yang bertemu harus menyatu pada sebuah garis alir sebelum menyentuh simbol proses berikutnya, bukan menabrak kotak proses secara acak dari berbagai sisi.
4. **Zero-Dead-End (Dilarang Panah Buntu):**
   - Setiap jalur alur proses harus bermuara pada Terminator akhir (`SELESAI`) atau melakukan *looping* perbaikan. Tidak boleh ada proses yang tergantung tanpa kelanjutan.

---

## 3. Palet Warna Fungsional Diagram Industri Grafika

Untuk memudahkan pemahaman visual bagi dosen penguji dan operator bengkel, gunakan standardisasi warna fungsional:
- 🔵 **Biru Navy (`#003366` / `#1B4965`):** Khusus untuk simbol **Terminator** (Mulai/Selesai) dan Header Dokumen.
- 🔷 **Biru Muda / Cyan Pastel (`#EBF3FA` outline `#003366`):** Khusus untuk simbol **Process Box** (Aktivitas kerja normal).
- 🟡 **Kuning Emas / Amber (`#FFF3CD` outline `#D39E00`):** Khusus untuk simbol **Decision** (Titik kritis inspeksi QC).
- 🟢 **Hijau Emerald (`#27AE60`):** Khusus untuk panah konfirmasi keberhasilan (**YA / SESUAI / LOLOS**).
- 🔴 **Merah Karmin / Salmon (`#F8D7DA` outline `#C0392B`):** Khusus untuk alur koreksi cacat (**TIDAK / REVISI / REJECT**).

---

## 4. Kesalahan Fatal yang Sering Dilakukan Mahasiswa Grafika:

| Kesalahan Umum Mahasiswa | Koreksi Ilmiah Sesuai ISO 5807 |
|---|---|
| Menggunakan kotak persegi panjang untuk Mulai dan Selesai. | **Salah.** Mulai dan Selesai wajib menggunakan bentuk kapsul/oval (*Terminator*). |
| Menempatkan pertanyaan inspeksi di dalam kotak persegi panjang. | **Salah.** Setiap evaluasi yang memiliki jawaban Ya/Tidak wajib menggunakan bentuk belah ketupat (*Decision*). |
| Belah ketupat hanya memiliki 1 panah keluar. | **Fatal.** Belah ketupat adalah gerbang logika percabangan, wajib memiliki minimal 2 jalur panah keluar bertanda jelas. |
| Panah jalur reject mengarah ke ruang kosong. | **Salah.** Panah reject harus bermuara ke kotak penanganan khusus (misal: *Karantina Afval*) atau kembali ke proses penyetelan (*Looping*). |
| Mengabaikan simbol dokumen untuk SPK fisik. | **Kurang Tepat.** Dokumen fisik bertanda tangan (seperti SPK & Job Ticket) lebih tepat menggunakan simbol *Document* (dasar bergelombang). |
