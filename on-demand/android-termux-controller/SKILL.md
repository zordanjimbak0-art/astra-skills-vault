---
name: android-termux-controller
description: "Eksekusi terminal jarak jauh, kontrol Termux & Proot Ubuntu Linux."
---

# 📱 Android ADB Bridge & Termux Controller Skill

Skill ini membekali agen dengan kemampuan penuh untuk mengelola, mengoptimalkan, dan mengontrol smartphone Samsung Galaxy A16 milik Komandan DAFFA melalui jalur Android Debug Bridge (ADB).

## 1. Identitas Perangkat HP
- **Model:** Samsung Galaxy A16 (SM-A165F/DS)
- **Serial Number ADB:** `RR8XC026JND`
- **Sistem Operasi:** Android 16 / One UI 8.5
- **Sub-sistem Linux:** Termux dengan Proot Distro Ubuntu (akses `root@localhost:~#`)
- **Folder ADB PC:** `D:\Game\Tools\platform-tools\adb.exe`

## 2. Prosedur Kontrol Jarak Jauh
1. **Pemeriksaan Koneksi:**
   - Jalankan `adb devices` untuk memverifikasi status `device` (bukan unauthorized/offline).
2. **Eksekusi Perintah di Termux:**
   - Karena Termux pada release build Android tidak dapat diakses langsung via `run-as`, gunakan automasi antarmuka:
     `adb shell am start -n com.termux/.app.TermuxActivity`
     `adb shell input text "<perintah_dengan_spasi_diganti_%s>"`
     `adb shell input keyevent 66` (Enter)
3. **Pembersihan Sampah & Cache HP:**
   - Selalu bersihkan folder sampah seperti `/sdcard/.SHAREit/` dan `/sdcard/tempPic/` langsung menggunakan perintah ADB `rm -rf`.
4. **Transfer Media Massal:**
   - Gunakan `adb pull` untuk mentransfer folder media (`DCIM`, `Movies`, `Pictures`) ke Drive D PC tanpa hambatan konfirmasi MTP Windows.
