---
name: code-performance-memory-optimizer
description: "Modul rekayasa optimasi performa kode, efisiensi memori RAM & VRAM, profiling CPU (cProfile, line_profiler), eliminasi memory leaks (tracemalloc), caching cerdas (LRU/memoization), konkurensi asinkron (asyncio/multiprocessing), serta optimasi kompleksitas algoritma Big-O."
---

# Code Performance & Memory Optimizer Mastery

Modul spesialis rekayasa performa komputasi dan manajemen memori tingkat lanjut untuk menghasilkan kode yang **ekstrem cepat, hemat konsumsi RAM/VRAM, bebas kebocoran memori (*zero memory leak*), dan teroptimasi untuk arsitektur hardware modern (AMD Ryzen 5 5600 & Radeon RX 580)**.

---

## 1. Kaidah Emas Optimasi (*The Golden Rules*)

1. **Measure First, Never Guess (Profiling Mutlak):**
   - Dilarang melakukan optimasi dini tanpa bukti empiris data *profiler*. 90% waktu eksekusi biasanya dihabiskan oleh 10% baris kode (*Pareto Principle*).
2. **Algoritma Mengalahkan Sintaks:**
   - Memperbaiki kompleksitas algoritma dari $O(n^2)$ ke $O(n \log n)$ atau $O(n)$ memberikan akselerasi ribuan kali lipat dibanding sekadar *micro-optimizations*.
3. **Pahami Batasan Hardware Komandan:**
   - RAM 16GB, VRAM 4GB RX 580, CPU 6 Cores / 12 Threads Ryzen 5 5600. Hindari pemuatan dataset raksasa ke memori sekaligus; gunakan *chunking* atau *generators*.

---

## 2. Profiling Toolchain (Deteksi Bottleneck)

### A. Profiling Waktu Eksekusi CPU (`cProfile`)
```python
import cProfile
import pstats

def profile_target(func, *args, **kwargs):
    profiler = cProfile.Profile()
    profiler.enable()
    result = func(*args, **kwargs)
    profiler.disable()
    stats = pstats.Stats(profiler).sort_stats("cumulative")
    stats.print_stats(20)  # Tampilkan 20 fungsi paling boros waktu
    return result
```

### B. Profiling Alokasi Memori (`tracemalloc`)
```python
import tracemalloc

def check_memory_usage(func, *args, **kwargs):
    tracemalloc.start()
    result = func(*args, **kwargs)
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"RAM Saat Ini: {current / (1024**2):.2f} MB | Puncak RAM (Peak): {peak / (1024**2):.2f} MB")
    return result
```

---

## 3. Strategi Efisiensi Memori (Zero Memory Waste)

### A. Generator vs List Comprehension (Streaming vs Eager)
❌ **Boros RAM (Memuat 10 Juta Elemen ke RAM):**
```python
# Menghabiskan > 800 MB RAM
total = sum([x * x for x in range(10_000_000)])
```

✅ **Hemat RAM (Generator Expression - Konsumsi RAM < 1 KB):**
```python
# Evaluasi lazy streaming on-demand
total = sum(x * x for x in range(10_000_000))
```

### B. Optimasi Struktur Objek via `__slots__`
Untuk kelas yang diinstansiasi ribuan kali, hilangkan `__dict__` overhead:
```python
class MachineTelemetry:
    __slots__ = ("voltage", "current", "temperature", "rpm")
    def __init__(self, voltage: float, current: float, temperature: float, rpm: int):
        self.voltage = voltage
        self.current = current
        self.temperature = temperature
        self.rpm = rpm
```
*Menghemat memori RAM hingga 60-70% per instance.*

---

## 4. Caching Cerdas & Memoization

Hindari kalkulasi ulang untuk fungsi deterministik berbiaya tinggi:
```python
from functools import lru_cache

@lru_cache(maxsize=1024)
def calculate_stress_coefficient(tolerance_mm: float, load_factor: float) -> float:
    # Perhitungan matematis kompleks
    return (tolerance_mm ** 1.5) * (load_factor / 2.718)
```

---

## 5. Konkurensi & Paralelisasi Tepat Sasaran

| Tipe Beban Kerja (*Workload*) | Pendekatan Terbaik | Modul Python | Alasan Teknis |
|---|---|---|---|
| **I/O Bound (Download web, API, Baca Disk)** | Asynchronous Concurrency / ThreadPool | `asyncio`, `aiohttp`, `concurrent.futures.ThreadPoolExecutor` | Melepas GIL saat menunggu I/O, ringan, zero task-switching overhead. |
| **CPU Bound (Komputasi Matematika, Image Processing, Transformasi Data)** | Multi-Processing | `multiprocessing`, `ProcessPoolExecutor` | Memanfaatkan penuh 6 Cores / 12 Threads Ryzen 5 5600 tanpa terhambat GIL. |
| **Operasi Tabular / Matriks** | Vectorized SIMD | `numpy`, `polars` | Menggunakan instruksi CPU AVX2/SIMD setara kecepatan C murni. |
