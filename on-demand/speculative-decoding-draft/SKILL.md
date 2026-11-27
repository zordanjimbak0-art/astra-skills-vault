---
name: speculative-decoding-draft
description: "Spekulasi decoding akselerasi inferensi LLM 2x-3x via model draft dan Medusa."
---

# 🚀 Spekulasi Decoding LLM: Akselerasi Inferensi via Draft Model & Medusa Multi-Head

Modul keahlian tingkat lanjut untuk mengimplementasikan dan mengoptimalkan teknik **Speculative Decoding** (Draft-Model & Medusa/EAGLE multi-head) guna melipatgandakan kecepatan generasi token (2x hingga 3x speedup) pada inferensi LLM tanpa mengubah atau mendegradasi distribusi probabilitas output model (lossless acceleration).

---

## ## Deskripsi
Proses autoregressive decoding standar pada Large Language Model (LLM) mengalami bottleneck mendasar pada **bandwidth memori (memory-bandwidth bound)**. Pada batch kecil (terutama batch size = 1 untuk asisten real-time atau coding), setiap langkah decoding satu token mengharuskan GPU memuat seluruh bobot miliaran parameter model dari High Bandwidth Memory (HBM/VRAM) ke register/SRAM, sementara komputasi aritmatika (FLOPS) GPU sebagian besar dalam kondisi idle (arithmetic intensity rendah).

**Speculative Decoding** menyelesaikan inefisiensi ini dengan memisahkan komputasi menjadi dua peran:
1. **Model Draft ($M_{draft}$)**: Model berukuran kecil dan gesit (misal: Llama-3.2-1B sebagai draft untuk Llama-3-70B, atau quantized variant) yang berspekulasi memprediksi rentetan $K$ token kandidat secara cepat: $(\tilde{x}_1, \tilde{x}_2, \dots, \tilde{x}_K)$.
2. **Model Target ($M_{target}$)**: Model utama berukuran besar yang mengevaluasi seluruh $K$ token kandidat tersebut secara simultan dalam **satu forward pass paralel**, mengubah proses memory-bound menjadi compute-bound yang efisien.
3. **Rejection / Speculative Sampling**: Mekanisme sampling probabilistik yang menerima token kandidat jika probabilitas target mencukupi ($r \le \min\left(1, \frac{p(x)}{q(x)}\right)$). Jika ditolak pada posisi $i$, token diganti dengan sampel dari distribusi residu $(p - q)_+$, dan sisa token kandidat dibatalkan. Teorema membuktikan bahwa output akhir **100% identik secara matematis** dengan inferensi langsung model target.
4. **Pendekatan Medusa & EAGLE**: Mengeliminasi kebutuhan model draft eksternal dengan melatih beberapa linear head tambahan di atas layer terakhir model target atau mengalirkan top-layer activations ke tree-attention verifier.

---

## ## Kapan Menggunakan
- **Aplikasi Real-Time Berlatensi Kritis**: Voice agent interaktif, autocomplete editor kode IDE, dan desktop assistant di mana time-per-output-token (TPOT) harus ditekan hingga < 15ms per token.
- **Single-Stream / Low-Batch Serving**: Workstation lokal atau server edge yang melayani 1 hingga 4 user secara simultan di mana utilisasi Tensor Core GPU belum jenuh.
- **Ketersediaan Pasangan Model Ber-Tokenizer Identik**: Tersedianya varian model satu famili (seperti Qwen2.5-72B dengan Qwen2.5-0.5B, atau Llama-3.1-70B dengan Llama-3.1-8B).
- **GPU Berkemampuan Komputasi Tinggi**: GPU arsitektur modern (seperti NVIDIA RTX 4090 / Ada Lovelace, A100/H100, atau AMD RX 7900 XTX) yang memiliki compute throughput masif dibanding bandwidth transfer memori.

---

## ## Prosedur & Implementasi Teknis

### 1. Algoritma Dasar Speculative Sampling (PyTorch Native Implementation)
Berikut adalah implementasi referensi algoritma speculative sampling murni berbasis PyTorch yang membuktikan sifat lossless dari rejection sampling:

```python
import torch
import torch.nn.functional as F
from typing import Tuple, List

@torch.no_grad()
def speculative_sampling_step(
    target_model,
    draft_model,
    input_ids: torch.Tensor,
    gamma: int = 4,
    temperature: float = 1.0
) -> torch.Tensor:
    """
    Eksekusi 1 langkah speculative decoding:
    - Menghasilkan gamma kandidat token dari draft model
    - Verifikasi paralel dengan 1 forward pass target model
    - Rejection sampling matematis lossless
    """
    device = input_ids.device
    seq_len = input_ids.shape[1]
    
    # 1. Draft model menghasilkan gamma token kandidat secara autoregressive
    draft_input = input_ids.clone()
    draft_tokens = []
    draft_probs_list = []
    
    for _ in range(gamma):
        draft_out = draft_model(draft_input)
        next_token_logits = draft_out.logits[:, -1, :] / max(temperature, 1e-5)
        draft_probs = F.softmax(next_token_logits, dim=-1)
        next_token = torch.multinomial(draft_probs, num_samples=1)
        
        draft_tokens.append(next_token)
        draft_probs_list.append(draft_probs)
        draft_input = torch.cat([draft_input, next_token], dim=-1)
        
    candidate_tokens = torch.cat(draft_tokens, dim=-1) # Shape: (1, gamma)
    all_draft_probs = torch.stack(draft_probs_list, dim=1) # Shape: (1, gamma, vocab)
    
    # 2. Target model mengevaluasi seluruh sequence [input + candidate] dalam 1 forward pass
    target_input = torch.cat([input_ids, candidate_tokens], dim=-1)
    target_out = target_model(target_input)
    target_logits = target_out.logits[:, seq_len - 1 : -1, :] / max(temperature, 1e-5)
    all_target_probs = F.softmax(target_logits, dim=-1) # Shape: (1, gamma, vocab)
    
    # Target logits untuk recovery token jika seluruh gamma diterima
    final_target_prob = F.softmax(target_out.logits[:, -1, :] / max(temperature, 1e-5), dim=-1)
    
    # 3. Verifikasi kandidat secara sekuensial melalui Rejection Sampling
    accepted_tokens = []
    for i in range(gamma):
        token_id = candidate_tokens[0, i].item()
        p = all_target_probs[0, i, token_id].item()
        q = all_draft_probs[0, i, token_id].item()
        
        # Sampling bilangan acak seragam r ~ Uniform(0, 1)
        r = torch.rand(1).item()
        if r < min(1.0, p / max(q, 1e-9)):
            # Token diterima
            accepted_tokens.append(token_id)
        else:
            # Token ditolak! Resample dari distribusi residual max(0, p - q)
            res_prob = torch.clamp(all_target_probs[0, i, :] - all_draft_probs[0, i, :], min=0.0)
            res_sum = res_prob.sum()
            if res_sum > 0:
                res_prob = res_prob / res_sum
                recovery_token = torch.multinomial(res_prob, num_samples=1).item()
            else:
                recovery_token = torch.multinomial(all_target_probs[0, i, :], num_samples=1).item()
            accepted_tokens.append(recovery_token)
            break
            
    # Jika seluruh gamma diterima, sampel token bonus dari output target terakhir
    if len(accepted_tokens) == gamma:
        bonus_token = torch.multinomial(final_target_prob, num_samples=1).item()
        accepted_tokens.append(bonus_token)
        
    return torch.tensor([accepted_tokens], dtype=torch.long, device=device)
```

### 2. Konfigurasi Serving Speculative Decoding pada Engine vLLM
vLLM menyediakan dukungan bawaan untuk speculative decoding dengan multi-head dan model draft eksternal:

```bash
# Menjalankan server vLLM dengan Llama-3-70B sebagai Target dan Llama-3.2-1B sebagai Draft
python -m vllm.entrypoints.openai.api_server \
    --model meta-llama/Meta-Llama-3-70B-Instruct \
    --speculative-model meta-llama/Llama-3.2-1B-Instruct \
    --num-speculative-tokens 5 \
    --tensor-parallel-size 2 \
    --gpu-memory-utilization 0.90 \
    --port 8000
```

Konfigurasi via Python AsyncLLMEngine untuk integrasi embedded:

```python
from vllm import AsyncLLMEngine, AsyncEngineArgs, SamplingParams
import asyncio

# Setup konfigurasi engine spekulatif
engine_args = AsyncEngineArgs(
    model="meta-llama/Meta-Llama-3-8B-Instruct",
    speculative_model="meta-llama/Llama-3.2-1B-Instruct",
    num_speculative_tokens=4,
    speculative_draft_tensor_parallel_size=1,
    gpu_memory_utilization=0.88,
    max_model_len=4096,
    enforce_eager=False # Aktifkan CUDA Graphs untuk decoding cepat
)

async def test_speculative_generation():
    engine = AsyncLLMEngine.from_engine_args(engine_args)
    sampling_params = SamplingParams(
        temperature=0.0, # Greedy search memberikan acceptance rate tertinggi
        max_tokens=256
    )
    
    prompt = "Tuliskan implementasi algoritma merge sort dalam bahasa Rust lengkap dengan test case."
    request_id = "req_spec_001"
    
    results_generator = engine.generate(prompt, sampling_params, request_id)
    final_output = None
    async for request_output in results_generator:
        final_output = request_output
        
    print("Hasil Generasi Spekulatif:\n", final_output.outputs[0].text)
    
if __name__ == "__main__":
    asyncio.run(test_speculative_generation())
```

### 3. Implementasi Benchmark: Menghitung Mean Acceptance Length (MAL) & Speedup
Gunakan skrip Python berikut untuk memvalidasi efektivitas percepatan dan mengukur metrik Mean Acceptance Length (MAL):

```python
import time
from typing import Dict

def evaluate_speculative_efficiency(
    total_tokens_generated: int,
    total_target_forward_passes: int,
    vanilla_time_sec: float,
    speculative_time_sec: float
) -> Dict[str, float]:
    """
    Menghitung metrik performa speculative decoding:
    - Mean Acceptance Length (MAL): Rata-rata token yang diterima per iterasi target model
    - Speedup Factor: Rasio penurunan latensi aktual
    """
    mal = total_tokens_generated / max(total_target_forward_passes, 1)
    speedup = vanilla_time_sec / max(speculative_time_sec, 1e-5)
    
    return {
        "Mean Acceptance Length (MAL)": round(mal, 3),
        "Vanilla Time (s)": round(vanilla_time_sec, 3),
        "Speculative Time (s)": round(speculative_time_sec, 3),
        "Effective Speedup": round(speedup, 2)
    }

# Simulasi hasil benchmark Llama-3-70B vs Llama-3.2-1B Draft (K=5)
metrics = evaluate_speculative_efficiency(
    total_tokens_generated=1024,
    total_target_forward_passes=310,  # Setiap pass menghasilkan rata-rata ~3.3 token
    vanilla_time_sec=28.4,
    speculative_time_sec=11.8
)

print("=== METRIK EVALUASI SPECULATIVE DECODING ===")
for k, v in metrics.items():
    print(f"{k:<32}: {v}")
```

---

## ## Best Practices
1. **Rasio Ukuran Model Draft yang Ideal**:
   - Model draft harus berukuran antara **5% hingga 15%** dari bobot model target (contoh: Target 70B menggunakan Draft 1B atau 3B). Jika draft model terlalu besar (> 25%), waktu forward pass draft akan memakan keunggulan spekulasinya.
2. **Kesesuaian Tokenizer Mutlak**:
   - Tokenizer model draft dan target **harus 100% identik** dalam ukuran vocabulary, token merging, dan special tokens. Ketidaksesuaian tokenizer akan menyebabkan error pemetaan probabilitas.
3. **Penyetelan Hyperparameter `K` (Speculative Length)**:
   - Nilai $K=3$ sampai $K=5$ adalah sweet spot untuk sebagian besar kasus bahasa alami dan coding.
   - Jika $K > 6$, acceptance probability pada token terakhir cenderung turun drastis, sehingga waktu verifikasi membuang-buang bandwidth tanpa menambah token yang diterima.
4. **Optimalisasi Suhu (Temperature)**:
   - Gunakan `temperature=0.0` (Greedy Search) untuk kode pemrograman dan penalaran matematika; ini memaksimalkan Acceptance Rate hingga **75% - 85%**.
   - Pada `temperature > 0.8`, acceptance rate menurun drastis karena variasi stochastic sampling.
5. **Tree-Based Speculation (Medusa / EAGLE)**:
   - Untuk performa tertinggi tanpa model draft kedua, gunakan Medusa heads yang memprediksi tree of candidates sehingga satu target pass memverifikasi beberapa cabang secara simultan.

---

## ## Referensi Tools
- **Engine Serving:** [vLLM Speculative Decoding](https://docs.vllm.ai/en/latest/models/speculative_decoding.html)
- **Arsitektur Multi-Head:** [FasterDecoding/Medusa](https://github.com/FasterDecoding/Medusa)
- **EAGLE Speculative Engine:** [SafeAILab/EAGLE](https://github.com/SafeAILab/EAGLE)
- **Hugging Face Library:** `transformers` (parameter `assisted_decoding` via `model.generate(..., assistant_model=draft_model)`)
