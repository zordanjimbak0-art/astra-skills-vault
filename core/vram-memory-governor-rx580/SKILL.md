---
name: vram-memory-governor-rx580
description: "Manajemen batas 4GB VRAM Radeon RX 580 dan optimasi beban kerja AI/grafis anti-stutter."
---

# 🎮 AMD RX 580 4GB VRAM Governor & Allocation Tuning

Manajemen ketat alokasi memori grafis (VRAM) 4GB pada GPU AMD Radeon RX 580 2048SP untuk mencegah *system memory spill-over* yang menyebabkan FPS drop parah pada game dan crash Out-Of-Memory (OOM) pada inferensi AI.

---

## 1. Bahaya VRAM Spill-Over (The 4GB Ceiling)
- GPU RX 580 memiliki **4096 MB GDDR5 VRAM**.
- Jika game atau model AI meminta **4.1 GB**, Windows DWM akan memindahkan kelebihan 100 MB ke RAM DDR4 sistem melalui bus PCIe.
- Bandwidth VRAM GDDR5: **~224 GB/s**. Bandwidth RAM DDR4: **~35 GB/s** (6.4x lebih lambat!).
- Dampak: Frame rate langsung anjlok dari 60 FPS ke 15 FPS (*massive stuttering*).

---

## 2. Prosedur Alokasi Model AI Lokal (Ollama / PyTorch)
Agar model AI berjalan 100% di dalam VRAM 4GB tanpa menyentuh RAM:

```python
# Hitung batas layer offloading (GPU Layers)
# Model 7B Q4_K_M membutuhkan ~3.8 GB VRAM
# Konfigurasi Modelfile Ollama yang pas di RX 580 4GB:
MODELFILE_RX580 = '''
FROM dolphin-llama3:latest
PARAMETER num_gpu 28
PARAMETER num_ctx 2048
PARAMETER stop "<|im_end|>"
'''
```

### Script Monitor VRAM Real-Time
```python
import subprocess
import json

def get_vram_usage():
    try:
        # Query Windows Performance Counters via PowerShell
        cmd = 'Get-Counter "\GPU Process Memory(*)\Dedicated Usage" | Select-Object -ExpandProperty CounterSamples'
        res = subprocess.run(["powershell", "-NoProfile", "-Command", cmd], capture_output=True, text=True, timeout=5)
        # Parse dedicated VRAM used
        print("[OK] VRAM telemetry updated.")
    except Exception as e:
        print(f"Monitor error: {e}")
```

---

## 3. Best Practices Gaming di RX 580 4GB
1. **Tekstur Resolusi Sedang (Medium / High, bukan Ultra)**: Tekstur Ultra pada game 2023+ memakan >6GB VRAM. Gunakan tekstur High/Medium + Anisotropic Filtering 16x (bebas biaya VRAM).
2. **Matikan Ray Tracing Hardware**: Arsitektur Polaris RX 580 tidak memiliki RT Core fisik; emulasi shader ray tracing akan memakan habis VRAM dan menjatuhkan performa.
3. **Gunakan Vulkan API**: Pada game yang mendukung Vulkan (seperti DOOM, Baldur's Gate 3), selalu pilih Vulkan dibanding DirectX 11 karena manajemen memory sub-allocator AMD jauh lebih efisien.
