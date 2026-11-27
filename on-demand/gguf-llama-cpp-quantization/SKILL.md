---
name: gguf-llama-cpp-quantization
description: "Kuantisasi model LLM GGUF, llama.cpp kompilasi Vulkan AMD, dan benchmark perplexity."
---

# ⚡ Kuantisasi LLM GGUF, Kompilasi llama.cpp Vulkan & Evaluasi Perplexity

Modul keahlian tingkat lanjut untuk mengonversi bobot model LLM dari Hugging Face (Safetensors/PyTorch) ke format biner **GGUF**, melakukan kuantisasi modern berbasis **k-quants** dan **imatrix (importance matrix)**, mengompilasi engine inferensi **llama.cpp** dengan akselerasi GPU Vulkan (dioptimalkan untuk GPU AMD Radeon maupun hardware hybrid CPU/GPU), serta mengukur degradasi akurasi menggunakan metrik **Perplexity (PPL)**.

---

## ## Deskripsi
Format **GGUF** (GPT-Generated Unified Format) adalah format biner universal penerus GGML yang dirancang oleh komunitas llama.cpp. Format ini mengemas metadata komprehensif (arsitektur model, nama tensor, hyperparameter tokenisasi, alignment) ke dalam satu file berkas terpadu yang memfasilitasi memory-mapped I/O (`mmap`), sehingga model dapat dimuat ke RAM/VRAM secara instan tanpa parsing mahal.

Metode kuantisasi modern di llama.cpp terbagi dalam:
1. **Legacy Quantization (Q4_0, Q4_1, Q8_0)**: Menguantisasi bobot dalam blok tetap 32 floating point ke rentang integer 4-bit atau 8-bit dengan scale factor skalar.
2. **K-Quants (Q4_K_M, Q5_K_M, Q6_K)**: Menerapkan presisi hierarkis (super-block). Layer-layer kritis (attention weight $W_q, W_k, W_v, W_o$ dan feed-forward gate/up projection) dialokasikan bit lebih tinggi, sementara layer non-kritis dikompresi lebih agresif.
3. **I-Matrix (Importance Matrix)**: Menggunakan korpus teks kalibrasi untuk menghitung sensitivitas setiap bobot terhadap gradien aktivasi aktivasi. Bobot yang memicu fluktuasi aktivasi terbesar dipertahankan presisinya, memungkinkan format kuantisasi ekstrem (seperti IQ3_XXS, IQ4_XS) mempertahankan akurasi mendekati FP16.
4. **Backend Vulkan**: Menyediakan antarmuka komputasi lintas vendor (termasuk AMD Radeon RX 580/590, seri RX 6000/7000, Intel Arc, dan NVIDIA) tanpa memerlukan ekosistem eksklusif CUDA atau ROCm pada lingkungan Windows.

---

## ## Kapan Menggunakan
- **Deployment Inferensi di Mesin VRAM Terbatas**: Menjalankan model open-source 8B, 14B, hingga 70B pada PC atau workstation berpenggerak VRAM 8 GB - 16 GB dengan latensi optimal.
- **Konversi Model Kustom / Fine-Tuning**: Mengubah checkpoint LoRA/merge safetensors hasil training ke GGUF untuk konsumsi aplikasi lokal, desktop agents, atau server edge.
- **Evaluasi Degradasi Model**: Menguji batas toleransi kompresi bobot sebelum rilis produksi dengan membandingkan perplexity antar tingkatan kuantisasi.
- **Offloading Dinamis CPU/VRAM**: Mengisi penuh sisa kapasitas VRAM GPU dengan layer awal dan menaruh sisa layer di RAM CPU secara mulus.

---

## ## Prosedur & Implementasi Teknis

### 1. Kompilasi llama.cpp dengan Backend Vulkan di Windows
Gunakan CMake dan compiler MSVC (Visual Studio Build Tools) atau Clang:

```powershell
# 1. Clone repositori resmi llama.cpp
git clone https://github.com/ggerganov/llama.cpp.git
cd llama.cpp

# 2. Buat direktori build dan konfigurasi CMake dengan backend Vulkan diaktifkan
cmake -B build -DGGML_VULKAN=ON -DCMAKE_BUILD_TYPE=Release

# 3. Kompilasi seluruh executable (llama-cli, llama-quantize, llama-perplexity, llama-server)
cmake --build build --config Release -j 8

# Verifikasi binary di build/bin/Release/llama-cli.exe
.\build\bin\Release\llama-cli.exe --help
```

### 2. Konversi Model Hugging Face Safetensors ke GGUF FP16
Siapkan environment Python untuk menjalankan skrip konversi resmi:

```powershell
# Install dependensi konversi
python -m pip install -r requirements.txt

# Eksekusi konversi dari folder safetensors ke file FP16 GGUF
python convert_hf_to_gguf.py `
    "C:\AI_Models\Meta-Llama-3-8B-Instruct" `
    --outfile "C:\AI_Models\llama-3-8b-f16.gguf" `
    --outtype f16
```

### 3. Ekstraksi Importance Matrix (imatrix) untuk Presisi Maksimal
Gunakan dataset teks kalibrasi representatif (misal: cuplikan wikitext atau instruksi multi-domain):

```powershell
# Jalankan komputasi imatrix pada GPU Vulkan (-ngl 99 memuat seluruh layer ke VRAM)
.\build\bin\Release\llama-imatrix.exe `
    -m "C:\AI_Models\llama-3-8b-f16.gguf" `
    -f "calibration_datav1.txt" `
    -o "C:\AI_Models\llama-3-8b.imatrix" `
    -c 2048 `
    -ngl 99 `
    -t 8
```

### 4. Kuantisasi Model Menggunakan K-Quants & I-Matrix
Eksekusi kuantisasi bobot model menjadi format `Q4_K_M` (keseimbangan optimal ukuran dan akurasi) atau `IQ4_XS`:

```powershell
# Kuantisasi standar Q4_K_M dengan imatrix
.\build\bin\Release\llama-quantize.exe `
    --imatrix "C:\AI_Models\llama-3-8b.imatrix" `
    "C:\AI_Models\llama-3-8b-f16.gguf" `
    "C:\AI_Models\llama-3-8b-Q4_K_M.gguf" `
    Q4_K_M

# Kuantisasi alternatif tingkat kompresi lebih tinggi IQ3_M
.\build\bin\Release\llama-quantize.exe `
    --imatrix "C:\AI_Models\llama-3-8b.imatrix" `
    "C:\AI_Models\llama-3-8b-f16.gguf" `
    "C:\AI_Models\llama-3-8b-IQ3_M.gguf" `
    IQ3_M
```

### 5. Pengukuran Akurasi Perplexity (PPL Benchmark)
Evaluasi kualitas inferensi matematis pada dataset uji standar `wikitext-2-raw-v1.test.txt`:

```powershell
# Hitung nilai perplexity pada panjang konteks 2048 token
.\build\bin\Release\llama-perplexity.exe `
    -m "C:\AI_Models\llama-3-8b-Q4_K_M.gguf" `
    -f "wikitext-2-raw-v1.test.txt" `
    -c 2048 `
    -ngl 99 `
    -t 8
```
*Catatan:* Semakin kecil nilai perplexity, semakin baik model mempertahankan distribusi probabilitas token aslinya. Nilai kenaikan PPL < 0.2 dibanding FP16 menandakan kuantisasi sangat sukses.

### 6. Script Otomasi Python: Benchmarking Throughput & Perplexity Suite
Berikut adalah script otomasi Python untuk memproses batch kuantisasi, memvalidasi inferensi GPU Vulkan, dan mengekstrak tabel metrik:

```python
import subprocess
import os
import re
import time
from typing import Dict, List, Any

LLAMA_BIN_DIR = r"C:\AI_Tools\llama.cpp\build\bin\Release"
MODEL_F16_PATH = r"C:\AI_Models\llama-3-8b-f16.gguf"
IMATRIX_PATH = r"C:\AI_Models\llama-3-8b.imatrix"
WIKITEXT_TEST = r"C:\AI_Models\wikitext-2-raw-v1.test.txt"
OUTPUT_DIR = r"C:\AI_Models\quantized_variants"

QUANTS_TO_TEST = ["Q8_0", "Q5_K_M", "Q4_K_M", "IQ4_XS"]

os.makedirs(OUTPUT_DIR, exist_ok=True)

def run_cmd(cmd_list: List[str]) -> str:
    print(f"[*] Menjalankan: {' '.join(cmd_list)}")
    result = subprocess.run(cmd_list, capture_output=True, text=True, check=True)
    return result.stdout + result.stderr

def quantize_model(quant_type: str) -> str:
    target_path = os.path.join(OUTPUT_DIR, f"llama-3-8b-{quant_type}.gguf")
    if os.path.exists(target_path):
        print(f"[!] Target {target_path} sudah ada. Melewati...")
        return target_path
    
    cmd = [
        os.path.join(LLAMA_BIN_DIR, "llama-quantize.exe"),
        "--imatrix", IMATRIX_PATH,
        MODEL_F16_PATH,
        target_path,
        quant_type
    ]
    run_cmd(cmd)
    return target_path

def evaluate_ppl(model_path: str) -> float:
    cmd = [
        os.path.join(LLAMA_BIN_DIR, "llama-perplexity.exe"),
        "-m", model_path,
        "-f", WIKITEXT_TEST,
        "-c", "1024",
        "-ngl", "99",
        "-t", "8"
    ]
    output = run_cmd(cmd)
    # Parsing output PPL: Final estimate: PPL = 6.4521 +/- 0.0312
    match = re.search(r"Final estimate:\s+PPL\s*=\s*([0-9\.]+)", output)
    if match:
        return float(match.group(1))
    return -1.0

def benchmark_speed(model_path: str) -> float:
    prompt = "Jelaskan prinsip dasar komputasi kuantum dalam tiga paragraf ringkas."
    cmd = [
        os.path.join(LLAMA_BIN_DIR, "llama-cli.exe"),
        "-m", model_path,
        "-p", prompt,
        "-n", "256",
        "-ngl", "99",
        "-t", "8"
    ]
    t0 = time.perf_counter()
    output = run_cmd(cmd)
    elapsed = time.perf_counter() - t0
    
    # Ekstrak evaluasi kecepatan: llama_print_timings: eval time = 5214.22 ms / 256 runs ( 20.37 ms per token, 49.09 tokens per second)
    match = re.search(r"eval time\s*=.*?([0-9\.]+)\s+tokens per second", output)
    if match:
        return float(match.group(1))
    return 0.0

def main():
    print("=== Memulai Suite Kuantisasi & Evaluasi LLM GGUF ===")
    results = []
    
    for q in QUANTS_TO_TEST:
        q_path = quantize_model(q)
        file_size_gb = os.path.getsize(q_path) / (1024 ** 3)
        ppl = evaluate_ppl(q_path)
        tps = benchmark_speed(q_path)
        
        results.append({
            "quant": q,
            "size_gb": round(file_size_gb, 2),
            "perplexity": ppl,
            "tokens_per_sec": tps
        })
        print(f"[+] Selesai {q}: Size={file_size_gb:.2f}GB | PPL={ppl} | Speed={tps} tps")
        
    print("\n" + "="*50)
    print("TABEL RINGKASAN HASIL EVALUASI")
    print("="*50)
    print(f"{'Quant Type':<12} | {'Size (GB)':<10} | {'Perplexity':<12} | {'Eval Speed (t/s)':<16}")
    print("-" * 55)
    for r in results:
        print(f"{r['quant']:<12} | {r['size_gb']:<10} | {r['perplexity']:<12} | {r['tokens_per_sec']:<16}")

if __name__ == "__main__":
    main()
```

---

## ## Best Practices
1. **Pemilihan Format Kuantisasi**:
   - `Q4_K_M` adalah standar emas untuk kompresi model 7B-14B (hanya ~0.1-0.2 poin kenaikan perplexity dari FP16).
   - `Q5_K_M` disarankan bila model digunakan untuk penalaran logika/matematika intensif atau coding.
   - Gunakan `IQ4_XS` atau `IQ3_M` jika VRAM GPU sangat ketat (misal 8 GB VRAM untuk model 8B/9B).
2. **Penyetelan Parameter `-ngl` (Number of GPU Layers)**:
   - Hitung layer maksimum yang muat ke VRAM menggunakan rumus: $(Total Layer \times \text{Size per Layer}) + \text{KV Cache} \le VRAM$.
   - Jika VRAM melebihi batas, Windows akan melakukan memory swap ke paging system yang mengakibatkan anjloknya performa hingga 10x lipat. Sisakan minimal 500 MB VRAM untuk display buffer.
3. **Penggunaan Flash Attention (`-fa`)**:
   - Selalu sertakan flag `-fa` pada `llama-cli` dan `llama-server`. Mengurangi alokasi memori KV-cache secara kuadratik dan mempercepat pemrosesan prompt panjang (8k-32k token).
4. **Prompt Caching (`--prompt-cache`)**:
   - Untuk agen AI yang menerima system prompt statis panjang yang sama berulang-ulang, simpan KV cache ke disk via `--prompt-cache prompt.bin` untuk decoding instan token sistem.

---

## ## Referensi Tools
- **Repositori Resmi:** [ggerganov/llama.cpp](https://github.com/ggerganov/llama.cpp)
- **Vulkan LunarG SDK:** https://vulkan.lunarg.com/
- **Dataset Kalibrasi & Benchmark:** Hugging Face `wikitext-2-raw-v1`
- **Pustaka Python Terkait:** `huggingface_hub`, `torch`, `safetensors`, `transformers`
