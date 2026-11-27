---
name: system-tuner-optimizer
description: "Optimasi performa tingkat lanjut untuk Windows 11."
---

# ⚡ Advanced Windows & AMD Hardware Tuning Skill

Skill ini memberikan panduan teknis mendalam untuk mempertahankan komputer Komandan DAFFA pada performa puncak tanpa lag (*zero latency*).

## 1. Profil Hardware Komandan DAFFA
- **CPU:** AMD Ryzen 5 5600 (6 Cores / 12 Threads)
- **GPU:** AMD Radeon RX 580 2048SP (4GB VRAM)
- **RAM:** 16GB Dual-Channel
- **Display:** 1080p, Keyboard 60%

## 2. AMD Hardware-Specific Tweaks
1. **TDR Delay (Timeout Detection & Recovery):**
   - GPU AMD RX 580 sering mengalami driver timeout sesaat pada beban tinggi jika TDR bernilai default (2 detik).
   - Selalu pertahankan nilai registry `TdrDelay = 10` (detik) di `HKLM:\SYSTEM\CurrentControlSet\Control\GraphicsDrivers`.
2. **MPO (Multi-Plane Overlay) Disable:**
   - MPO pada Windows 11 sering menyebabkan stuttering dan black screen pada kartu grafis seri Polaris/RX 500.
   - Nonaktifkan dengan `OverlayTestMode = 5` di `HKLM:\SOFTWARE\Microsoft\Windows\Dwm`.

## 3. Windows Service & Background Debloating
- Matikan service yang tidak esensial untuk gaming: `WSearch` (indexing), `lfsvc` (geolocation desktop), `MapsBroker`, dan `dmwappushservice`.
- Nonaktifkan tugas telemetri terjadwal Microsoft & Office yang memakan siklus CPU di background.
- Pantau penggunaan ruang Drive C dan jaga minimal 15 GB ruang kosong untuk virtual memory pagefile.
