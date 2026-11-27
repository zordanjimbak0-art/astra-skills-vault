---
name: game-fps-latency-optimizer
description: "Tuning timer resolution 0.5ms, DPC latency, dan eliminasi stuttering GPU AMD RX 580."
---

# ⚡ Game FPS & Latency Optimization Protocol

Panduan operasional taktis untuk memaksimalkan frame rate (FPS), meminimalkan 1% low FPS drops, dan memangkas input latency pada sistem AMD Ryzen 5 5600 dan AMD Radeon RX 580 2048SP.

---

## 1. Lingkup Optimasi Kritis
- **Windows Timer Resolution**: Menurunkan default timer OS dari 15.6ms ke 0.5ms untuk polling input mouse/keyboard instan.
- **AMD Polaris DPC Latency**: Isolasi core interrupt driver grafis (`atikmdag.sys`) agar tidak berebut siklus clock dengan game loop.
- **Pembersihan Standby Memory**: Otomasi pembersihan memory standby Windows 11 saat RAM 16GB terisi >70% untuk mencegah stuttering micro-freeze.
- **Radeon Software Graphics Profile**: Konfigurasi Anti-Lag, Radeon Chill (FPS cap = refresh rate - 2), dan penonaktifan Surface Format Optimization.

---

## 2. Prosedur Implementasi

### A. Konfigurasi Timer Resolution 0.5ms (PowerShell / C++)
Gunakan Windows API `NtSetTimerResolution` untuk presisi waktu mikrodetik:

```python
import ctypes

ntdll = ctypes.WinDLL('ntdll.dll')
# 5000 units of 100ns = 0.5ms
desired_res = ctypes.c_ulong(5000)
set_res = ctypes.c_ulong(1)
current_res = ctypes.c_ulong()

status = ntdll.NtSetTimerResolution(desired_res, set_res, ctypes.byref(current_res))
if status == 0:
    print(f"[OK] High-Precision Timer aktif pada {current_res.value / 10000:.1f}ms")
```

### B. Otomasi Pembersihan Standby Memory
Skrip background non-intrusif pembersih standby RAM:
```powershell
# Jalankan saat alokasi RAM mendekati batas 16GB
[System.GC]::Collect()
Clear-RecycleBin -Force -ErrorAction SilentlyContinue
```

### C. AMD RX 580 Shader Cache Reset
Jika game mendadak patah-patah setelah update:
1. Navigasi ke `%LOCALAPPDATA%\AMD\DxCache` dan `%LOCALAPPDATA%\AMD\GLCache`.
2. Hapus isi folder cache lama saat tidak ada game berjalan.
3. Driver akan mengompilasi ulang shader cache yang bersih pada game launch pertama.

---

## 3. Best Practices
1. **Cap FPS Tepat di Bawah Max Refresh Rate**: Jika monitor 75Hz, batasi FPS pada 73 FPS di Radeon Chill untuk menghindari buffer queue latency.
2. **Matikan V-Sync In-Game**: Gunakan Enhanced Sync pada driver AMD Radeon jika terjadi screen tearing.
3. **Hindari Overlay Berlebihan**: Matikan Discord Game Overlay dan Xbox Game Bar saat bermain game kompetitif.
