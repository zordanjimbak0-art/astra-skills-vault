---
name: disk-forensics-autopsy
description: "Forensik disk menggunakan Autopsy/Sleuth Kit, recovery file terhapus."
---

# Forensik Disk Digital dengan Autopsy & The Sleuth Kit

Modul keahlian digital forensics ini memandu agen AI ASTRA dan Komandan DAFFA dalam mengeksekusi investigasi forensik media penyimpanan non-volatil (HDD, SSD, USB flash drive, SD Card, disk image virtual) menggunakan platform **Autopsy** dan fondasi pustaka **The Sleuth Kit (TSK)**.

## Deskripsi
Forensik disk berfokus pada ekstraksi, rekonstruksi, dan pembuktian integritas data digital dari media penyimpanan. Autopsy menyediakan antarmuka grafis yang kuat di atas The Sleuth Kit untuk membaca struktur file system (NTFS, FAT32, exFAT, EXT2/3/4, HFS+), memulihkan file yang sengaja dihapus (*file carving*), menganalisis linimasa aktivitas sistem (*timeline analysis*), serta memfilter file umum melalui basis data hash (NSRL RDS).

## Kapan Menggunakan
- **Investigasi Kebocoran Data (Data Exfiltration):** Mengidentifikasi file rahasia yang disalin atau ditransfer ke perangkat penyimpanan portabel.
- **Pemulihan Berkas Terhapus (Evidence Recovery):** Menyelamatkan dokumen bukti yang telah dihapus atau diformat oleh pelaku insiden.
- **Analisis Linimasa Aktivitas Pengguna (Timeline Analysis):** Merekonstruksi kronologi kejadian sebelum, saat, dan sesudah insiden keamanan terjadi.
- **Audit Artefak Sistem Operasi:** Mengekstrak jejak eksekusi program Windows (Prefetch, LNK files, Shellbags, UserAssist, Jump Lists).

## Prosedur

### 1. Persiapan Kasus & Validasi Integritas Data
- **Penerimaan Barang Bukti (Chain of Custody):** Catat nomor seri fisik drive, jenis antarmuka, dan kapasitas penyimpanan.
- **Koneksi Aman:** Wajib gunakan perangkat keras *Hardware Write-Blocker* saat menghubungkan drive asli ke mesin forensik guna menjamin tidak ada byte data yang termodifikasi.
- **Verifikasi Checksum:** Buat dan verifikasi hash MD5 dan SHA-256 dari image forensik (format raw `.dd`/`.img` atau Expert Witness Format `.E01`).

### 2. Inisialisasi Kasus & Konfigurasi Ingest Modules di Autopsy
- Buat kasus baru di Autopsy (`New Case` -> masukkan nama kasus, nama pemeriksa, dan direktori kerja).
- Tambahkan Data Source: Pilih tipe data source (Disk Image or VM File).
- Tentukan modul ingest yang akan dijalankan:
  - **File Extension Mismatch Detector:** Mengidentifikasi file yang sengaja diubah ekstensinya untuk mengelabui pemeriksaan (misal file executable yang diganti menjadi `.jpg`).
  - **Embedded File Extractor:** Membuka arsip zip/rar/tar dan dokumen Office untuk memeriksa isi di dalamnya.
  - **Recent Activity:** Mengekstrak riwayat browser web, download history, search history, bookmark, dan cookies.
  - **Hash Lookup:** Menggunakan database hash NIST NSRL untuk menandai file sistem legal (*known good*) dan database hash malware kustom (*known bad*).
  - **PhotoRec Carver:** Memulihkan file unallocated berdasarkan signature magic bytes (file carving).

### 3. Pemulihan Berkas Terhapus (File Carving & MFT Analysis)
- Buka node `Deleted Files` pada pohon navigasi data source untuk melihat berkas yang ditandai terhapus namun entri metadata MFT (Master File Table)-nya masih utuh.
- Untuk area cluster yang metadatanya telah ditimpa, periksa hasil modul *PhotoRec Carver* pada direktori `CarvedFiles`.
- Evaluasi integritas file hasil carving dengan memeriksa kelengkapan struktur header dan footer file.

### 4. Analisis Artefak Eksekusi & Interaksi Pengguna (Windows OS)
- **Windows Prefetch (`\Windows\Prefetch`):** Bukti konkret bahwa suatu aplikasi pernah dijalankan, mencakup nama executable, waktu eksekusi terakhir, dan jumlah total peluncuran.
- **Shortcuts (LNK Files) & Jump Lists:** Melacak dokumen atau file yang pernah diakses pengguna dari penyimpanan lokal atau drive eksternal.
- **Shellbags (`UsrClass.dat`):** Memetakan struktur folder dan direktori yang pernah dibuka pengguna di Windows Explorer, termasuk folder jaringan atau flashdisk yang kini telah dicabut.
- **Recycle Bin (`$Recycle.Bin`):** Membaca file `$I` (metadata waktu penghapusan dan path asli) dan `$R` (isi file sebenarnya).

### 5. Rekonstruksi Linimasa (Timeline Analysis)
- Buka fitur **Timeline** di Autopsy.
- Filter berdasarkan rentang waktu kejadian insiden.
- Periksa stempel waktu MACB (Modified, Accessed, Created, Born/MFT changed).
- Deteksi anomali *timestomping* (manipulasi sengaja atribut waktu berkas oleh peretas).

### 6. Dokumentasi & Pembuatan Laporan Resmi
- Tandai temuan penting dengan fitur **Tagging / Bookmarking**.
- Generate Report dalam format HTML atau PDF yang memuat daftar artefak bukti, hash SHA-256 berkas temuan, stempel waktu UTC, dan ringkasan kesimpulan pemeriksa forensik.

## Best Practices
- Selalu gunakan stempel waktu Universal Time Coordinated (UTC) dalam seluruh pencatatan timeline guna menghindari kekeliruan zona waktu lokal.
- Jangan mengaktifkan modul ingest yang tidak relevan (seperti keyword search berbasis kamus besar) pada tahap awal jika membutuhkan triase cepat pada image berkapasitas terabyte.
- Bandingkan temuan disk dengan artefak log peristiwa (Windows Event Logs) untuk mendapatkan korelasi bukti yang kuat dan sah di mata hukum.
- Simpan file image asli pada media penyimpanan terpisah yang berstatus *Read-Only*.

## Referensi Tools
- **Platform GUI:** Autopsy Digital Forensics Platform (Versi 4.x).
- **Koleksi CLI:** The Sleuth Kit (TSK: `fls`, `icat`, `mmls`, `fsstat`, `blkls`, `istat`).
- **Disk Imaging Tools:** FTK Imager, `dd`, `dc3dd`, Guymager.
- **Carving Engines:** PhotoRec, Scalpel, Foremost.
- **Hash Databases:** NIST National Software Reference Library (NSRL).
