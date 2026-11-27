---
name: video-gameplay-recording-tuner
description: "Optimalisasi encoder OBS Studio dan AMD AMF hardware encoder 60FPS tanpa lag."
---

# 🎥 Video Recording & Streaming Tuner (AMD AMF)

Panduan konfigurasi performa tinggi untuk perekaman layar dan gameplay 1080p 60FPS pada OBS Studio menggunakan akselerasi hardware chip VCN/VCE kartu grafis AMD Radeon RX 580 tanpa membebani CPU Ryzen 5 5600.

---

## 1. Arsitektur AMD AMF Hardware Encoder
- **VCE (Video Coding Engine) / AMF**: Silikon terdedikasi di dalam chip GPU RX 580 yang bertugas mengompres frame video secara independen dari compute unit shader.
- Keuntungan: CPU load tetap di bawah 5%, game berjalan dengan FPS penuh, rekaman tidak patah-patah (*zero dropped frames*).

---

## 2. Pengaturan Emas OBS Studio untuk RX 580

| Parameter | Nilai Rekomendasi | Rationale |
|---|---|---|
| **Video Encoder** | AMD HW H.264 (AVC) | Kompatibilitas universal untuk editing & upload |
| **Rate Control** | CBR (Streaming) / CQC (Recording) | Kualitas visual konsisten tanpa lonjakan bitrate |
| **Bitrate** | 12.000 Kbps (1080p 60fps) | Detail tinggi bebas artefak piksel pada gerakan cepat |
| **Preset** | Quality | Menggunakan dua pass encoding chip AMF |
| **Profile** | High | Mengaktifkan CABAC entropy coding |
| **Audio Bitrate** | 192 Kbps (AAC) | Suara jernih standar studio |
| **Color Space** | NV12, 709, Limited | Menghindari color banding pada pemutar media |

---

## 3. Script PowerShell Quick Config Check
```powershell
# Verifikasi apakah driver AMD AMF terdaftar di sistem
Get-ItemProperty -Path "HKLM:\SOFTWARE\AMD\AMF" -ErrorAction SilentlyContinue
```

---

## 4. Best Practices
1. **Gunakan Game Capture, Bukan Display Capture**: Tangkapan Game Capture langsung membaca back-buffer DirectX/Vulkan dengan latensi paling rendah.
2. **Jalankan OBS Sebagai Administrator**: Memberikan prioritas alokasi GPU Hook di atas background apps lain.
