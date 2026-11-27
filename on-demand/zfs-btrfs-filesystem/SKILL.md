---
name: zfs-btrfs-filesystem
description: "Administrasi filesystem modern ZFS/Btrfs, snapshot otomatis."
---

# ZFS & Btrfs Next-Gen Filesystems

Skill ini menyajikan panduan teknis mendalam dalam perancangan, pemeliharaan, dan mitigasi risiko pada sistem berkas generasi lanjut (Copy-on-Write / CoW) OpenZFS dan Btrfs. Membahas arsitektur pool storage, proteksi terhadap *silent data corruption* (bit rot), snapshot inkremental, serta efisiensi kompresi data on-the-fly.

## Deskripsi
OpenZFS dan Btrfs menggabungkan filesystem tradisional dengan Logical Volume Manager (LVM) dan software RAID menjadi satu kesatuan arsitektur kohesif. Berkat paradigma Copy-on-Write, modifikasi data tidak pernah menimpa blok asli sebelum blok baru berhasil diverifikasi checksum-nya. Fitur-fitur enterprise seperti RAID-Z (parity-based mirroring), dataset quota, snapshot instan tanpa jeda, kompresi transparan (Zstandard/LZ4), dan replikasi jarak jauh (`send`/`recv`) menjadikannya standar baku untuk infrastruktur penyimpanan mission-critical.

## Kapan Menggunakan
- Membangun storage server enterprise, NAS, atau node virtualisasi Proxmox VE.
- Melindungi data arsip, repositori kode, dan database dari korupsi data laten (*silent bit rot*).
- Mengotomasi backup berkala dengan overhead bandwidth minimal melalui snapshot inkremental.
- Menghemat ruang penyimpanan SSD/NVMe dengan kompresi transparan tanpa penalti latensi CPU.
- Menguji upgrade sistem OS atau modifikasi database besar dengan opsi rollback instan dalam 1 detik.

## Prosedur

### 1. Desain dan Pembuatan Pool OpenZFS (RAID-Z2)
```bash
# Membuat pool penyimpanan dengan 4 disk menggunakan RAID-Z2 (toleransi kegagalan 2 disk)
zpool create -f -o ashift=12 tank raidz2 /dev/sdb /dev/sdc /dev/sdd /dev/sde

# Memeriksa status kesehatan pool dan integritas vdev
zpool status tank

# Menjalankan verifikasi integritas data latar belakang (scrubbing)
zpool scrub tank
```

### 2. Konfigurasi Dataset, Kompresi, dan Kuota ZFS
```bash
# Membuat dataset baru untuk database
zfs create tank/postgres_data

# Mengaktifkan kompresi modern Zstandard dengan rasio seimbang
zfs set compression=zstd tank/postgres_data

# Mengatur recordsize sesuai ukuran page database (misal: 16k untuk PostgreSQL)
zfs set recordsize=16k tank/postgres_data

# Menetapkan kuota kapasitas
zfs set quota=500G tank/postgres_data
```

### 3. Manajemen Snapshot dan Replikasi Inkremental ZFS
```bash
# Membuat snapshot point-in-time instan
zfs snapshot tank/postgres_data@snapshot_2026_09_13

# Rollback instan jika terjadi kesalahan manusia atau infeksi ransomware
zfs rollback -r tank/postgres_data@snapshot_2026_09_13

# Replikasi inkremental ke remote backup server via SSH
zfs send -i @snapshot_yesterday tank/postgres_data@snapshot_today | ssh user@backup-srv zfs recv backup_pool/postgres_data
```

### 4. Administrasi Btrfs: Subvolume & Kompresi
```bash
# Format partisi dengan Btrfs
mkfs.btrfs -L DataPool -d raid1 -m raid1 /dev/sdb /dev/sdc

# Mount filesystem dengan kompresi Zstandard level 3
mount -o compress=zstd:3,noatime,space_cache=v2 /dev/sdb /mnt/datapool

# Membuat subvolume independen
btrfs subvolume create /mnt/datapool/@home
btrfs subvolume create /mnt/datapool/@snapshots

# Membuat snapshot read-only subvolume
btrfs subvolume snapshot -r /mnt/datapool/@home /mnt/datapool/@snapshots/home_snap_01

# Menjalankan scrubbing integritas Btrfs
btrfs scrub start /mnt/datapool
btrfs scrub status /mnt/datapool
```

## Best Practices
1. **Gunakan HBA Non-RAID (IT Mode):** Jangan pernah menaruh ZFS atau Btrfs di atas Hardware RAID Controller; filesystem CoW harus memiliki akses langsung ke drive disk agar algoritma self-healing berfungsi.
2. **Atur `ashift=12` untuk ZFS:** Selalu atur `ashift=12` (4096-byte sector) saat membuat zpool untuk mencocokkan Advanced Format HDD dan NVMe SSD modern.
3. **Hindari Deduplikasi ZFS Tanpa RAM Masif:** Deduplikasi on-disk ZFS membutuhkan tabel DDT di RAM sebesar ~5 GB per 1 TB data. Gunakan kompresi `zstd` yang jauh lebih aman dan hemat resource.
4. **Jadwalkan Rutin Data Scrubbing:** Lakukan `zpool scrub` atau `btrfs scrub` setiap minggu atau bulan untuk mendeteksi dan memperbaiki bit rot sedini mungkin.
5. **Sisakan Ruang Kosong Minimal 15-20%:** Performa algoritma Copy-on-Write mengalami penurunan tajam (fragmentasi tinggi) jika ruang kosong pool berada di bawah 15-20%.

## Referensi Tools
- **ZFS Core:** `zpool`, `zfs`, `zdb` (ZFS debugger)
- **Btrfs Core:** `btrfs`, `mkfs.btrfs`, `btrfs-image`
- **Otomasi Snapshot:** `sanoid` / `syncoid` (ZFS policy automation), `snapper`, `btrbk` (Btrfs backup tool)
- **Hardware Monitoring:** `smartctl` (SMART drive attributes).
