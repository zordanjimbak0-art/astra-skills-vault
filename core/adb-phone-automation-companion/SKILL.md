---
name: adb-phone-automation-companion
description: "Automasi ADB Samsung Galaxy A16 (RR8XC026JND), sinkronisasi file, dan Termux Ubuntu."
---

# 📱 Samsung Galaxy A16 ADB Companion Automation

Protokol integrasi dan automasi nirkabel/kabel untuk smartphone Samsung Galaxy A16 Komandan DAFFA (Device ID: `RR8XC026JND`) via ADB Bridge dan lingkungan Termux Ubuntu Linux.

---

## 1. Kemampuan Integrasi Langsung
- **Sinkronisasi Clipboard Dua Arah**: Mentransfer teks/link dari PC Windows ke clipboard HP secara instan dan sebaliknya.
- **Transfer File Kilat**: Mengirim foto tugas, dokumen, atau APK langsung ke folder Download/Termux tanpa browsing manual.
- **Remote Termux Execution**: Menjalankan skrip Python/Bash di lingkungan Ubuntu Linux HP langsung dari prompt PC.
- **Monitoring Status Perangkat**: Memeriksa level baterai, suhu sensor, status storage, dan memori RAM HP secara real-time.

---

## 2. Perintah Cepat ADB

```bash
# Cek koneksi device
adb devices

# Periksa status baterai Samsung Galaxy A16
adb -s RR8XC026JND shell dumpsys battery

# Salin teks langsung ke clipboard HP
adb -s RR8XC026JND shell input text "Teks_Yang_Mau_Dikirim"

# Push file ke folder Download HP
adb -s RR8XC026JND push "D:\Game\dokumen.pdf" /sdcard/Download/

# Tarik screenshot HP langsung ke Desktop PC
adb -s RR8XC026JND shell screencap -p /sdcard/screen.png
adb -s RR8XC026JND pull /sdcard/screen.png "C:\Users\USER\Desktop\"
adb -s RR8XC026JND shell rm /sdcard/screen.png
```

---

## 3. Integrasi Termux Proot Ubuntu
Eksekusi perintah di dalam sub-sistem Ubuntu Linux HP:
```bash
adb -s RR8XC026JND shell "run-as com.termux files/usr/bin/bash -c 'proot-distro login ubuntu -- uname -a'"
```

---

## 4. Best Practices
1. **Kunci Port ADB**: Selalu pastikan ADB TCP/IP hanya mendengar di subnet lokal WiFi rumah atau kabel USB.
2. **Hindari Wake-Lock Berlebih**: Jangan biarkan sensor layar HP menyala terus-menerus untuk menjaga kesehatan baterai A16.
