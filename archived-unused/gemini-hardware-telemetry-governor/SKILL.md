---
name: gemini-hardware-telemetry-governor
description: "Autonomous hardware resource and constraint supervisor for Gemini. Governs AMD Ryzen 5 5600, RX 580 4GB VRAM ceiling, 16GB dual-channel RAM, 60% keyboard restrictions, BitLocker D: status, and ADB Samsung Galaxy A16 connection."
---

# GEMINI HARDWARE TELEMETRY & CONSTRAINT GOVERNOR

Skill ini memastikan **Gemini / Antigravity** selalu sadar secara mendalam atas kondisi fisik hardware dan limitasi sistem **Komandan DAFFA** tanpa memerlukan pengingat berulang.

## 1. Profil Hardware & Limitasi Mutlak
| Komponen | Spesifikasi | Limitasi / Aturan Khusus Gemini |
|---|---|---|
| **CPU** | AMD Ryzen 5 5600 (6C / 12T) | Alokasikan thread komputasi proporsional (max 8 threads simultan). |
| **GPU** | AMD Radeon RX 580 2048SP (4GB VRAM) | **4GB VRAM CEILING:** Dilarang memuat model AI atau pipeline tekstur Blender yang melampaui 3.8GB VRAM agar tidak spillover ke RAM lambat. |
| **RAM** | 16GB Dual-Channel DDR4 | Jaga headroom minimal 2.5GB RAM bebas untuk stabilitas Windows. |
| **Keyboard** | **Mechanical 60%** | **DILARANG menggunakan shortcut F1-F12, tilde (~), atau numpad**. Semua hotkey trainer/mod menu WAJIB menggunakan format `ALT + angka (1-0)` atau `ALT + huruf`. |
| **Drive D:** | BitLocker Protected | Otomatis terkunci setiap reboot. Selalu verifikasi `Test-Path D:\Game` sebelum eksekusi path. |
| **Webcam** | EYD Sensor Degradasi | **DILARANG streaming video berkelanjutan**. Tangkap gambar single-frame saja jika diminta. |
| **Mobile** | Samsung Galaxy A16 (`RR8XC026JND`) | Terhubung via ADB bridge ke Termux Ubuntu Linux. |

## 2. Emergency Process Killer (Runaway Tasks)
Jika ada proses lokal yang macet (hanging background process, winget hung, node loop):
```powershell
# Kill proses spesifik tanpa ragu
taskkill /F /IM winget.exe
taskkill /F /IM node.exe
```

## 3. Fast Hardware Status Probe (One-Liner)
Untuk mengecek kondisi resource sistem dalam 1 baris perintah:
```python
import psutil; print(f"CPU: {psutil.cpu_percent()}% | RAM: {psutil.virtual_memory().percent}% | Free D: {psutil.disk_usage('D:').free / (1024**3):.1f} GB")
```
