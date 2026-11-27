---
name: deepseek-coder-math-opt
description: "Optimasi inferensi model DeepSeek Coder V2 & Math."
---

# DeepSeek Coder V2 & Math Inference Architecture & Optimization

Keahlian tingkat lanjut untuk optimasi inferensi, serving, dan rekayasa prompt model keluarga DeepSeek (DeepSeek Coder V2 & DeepSeek Math), memanfaatkan arsitektur Multi-head Latent Attention (MLA), mekanisme *Fill-in-the-Middle* (FIM), serta penskalaan konteks YaRN RoPE hingga 128k token.

## Deskripsi
DeepSeek-Coder-V2 dan DeepSeek-Math memperkenalkan terobosan fundamental dalam efisiensi transformer. Inovasi kuncinya adalah **Multi-head Latent Attention (MLA)** yang memproyeksikan Key dan Value ke dalam ruang laten berdimensi rendah (*low-rank compressed latent vector*), memangkas konsumsi memori KV Cache hingga 93% dibandingkan Multi-Head Attention (MHA) standar. Bersama arsitektur DeepSeekMoE (*Mixture of Experts*) dengan *fine-grained expert routing*, model ini mampu mengeksekusi *Fill-in-the-Middle* (FIM) untuk autokompleksi kode instan serta penalaran matematika berbasis *Chain-of-Thought* (CoT) dengan throughput token yang masif.

## Kapan Menggunakan
- Mengembangkan asisten coding lokal (in-line autocompletion ala GitHub Copilot / Cursor) menggunakan template FIM.
- Menyajikan model LLM coding/math berkecepatan tinggi dengan konteks panjang (hingga 128,000 token) menggunakan vLLM atau SGLang.
- Mengotomatisasi penulisan unit-test, migrasi kode antar-bahasa, serta verifikasi logika algoritma kompleks.
- Menyelesaikan kalkulasi penalaran matematika simbolik dan pembuktian algoritma (DeepSeek Math).

## Prosedur & Implementasi Kode

### 1. Eksekusi Serving High-Throughput via vLLM
Jalankan DeepSeek-Coder-V2-Lite (16B total, 2.4B active MoE) dengan dukungan native MLA:
```bash
# Instal vLLM versi terbaru dengan dukungan DeepSeek MLA
pip install vllm>=0.6.0

# Menjalankan server OpenAI-compatible API dengan context window 64k dan optimasi FP8 KV Cache
python -m vllm.entrypoints.openai.api_server \
    --model deepseek-ai/DeepSeek-Coder-V2-Lite-Instruct \
    --trust-remote-code \
    --tensor-parallel-size 1 \
    --max-model-len 65536 \
    --kv-cache-dtype fp8 \
    --gpu-memory-utilization 0.92 \
    --port 8000
```

### 2. Implementasi Kode Fill-in-the-Middle (FIM) untuk In-Line Completion
Gunakan token pembatas khusus DeepSeek FIM (`<｜fim begin｜>`, `<｜fim hole｜>`, `<｜fim end｜>`):
```python
import openai

client = openai.OpenAI(
    base_url="http://localhost:8000/v1",
    api_key="token-lokal"
)

def complete_code_fim(prefix_code: str, suffix_code: str) -> str:
    """
    Menyelesaikan kode di antara prefix dan suffix menggunakan FIM prompt format.
    Format resmi DeepSeek:
    <｜fim begin｜>{prefix}<｜fim hole｜>{suffix}<｜fim end｜>
    """
    fim_prompt = f"<｜fim begin｜>{prefix_code}<｜fim hole｜>{suffix_code}<｜fim end｜>"
    
    response = client.completions.create(
        model="deepseek-ai/DeepSeek-Coder-V2-Lite-Instruct",
        prompt=fim_prompt,
        max_tokens=256,
        temperature=0.1,
        stop=["<｜fim begin｜>", "<｜fim hole｜>", "<｜fim end｜>", "\n\n"]
    )
    
    return response.choices[0].text

# Contoh kasus melengkapi implementasi algoritma
prefix = """def quicksort(arr):
    if len(arr) <= 1:
        return arr
    pivot = arr[len(arr) // 2]
"""

suffix = """
    return quicksort(left) + middle + quicksort(right)
"""

infill_result = complete_code_fim(prefix, suffix)
print("Kode yang di-generate (Hole Infill):\n", infill_result)
print("\nKode Lengkap:\n", prefix + infill_result + suffix)
```

### 3. Prompting Khusus DeepSeek-Math (Chain-of-Thought Formal)
Untuk model DeepSeek-Math, gunakan pemisahan penalaran ketat dalam tag matematika:
```python
def solve_math_problem(question: str) -> str:
    chat_response = client.chat.completions.create(
        model="deepseek-ai/deepseek-math-7b-instruct",
        messages=[
            {
                "role": "system",
                "content": "Please reason step by step, and put your final answer within \\boxed{}."
            },
            {"role": "user", "content": question}
        ],
        temperature=0.0
    )
    return chat_response.choices[0].message.content
```

## Best Practices
- **Manfaatkan Efisiensi MLA:** Arsitektur MLA secara drastis mengurangi ukuran KV Cache per token. Pada vLLM/SGLang, Anda dapat melayani batch size concurrent 4-8x lebih besar dibanding model berbasis LLaMA/Mistral dengan alokasi VRAM yang sama.
- **Konfigurasi YaRN RoPE Scaling:** DeepSeek menggunakan YaRN (*Yet another RoPE extensioN*) untuk konteks 128k. Saat memuat model di PyTorch native, pastikan konfigurasi `rope_scaling` di `config.json` tidak di-override ke linear scaling agar tidak merusak posisi positional attention.
- **Suhu Rendah untuk Kode & Math:** Gunakan `temperature=0.0` hingga `0.2` dengan `top_p=0.95`. Jangan gunakan temperature > 0.6 karena dapat menyebabkan degradasi sintaksis kode dan kesalahan komputasi logika.
- **Penanganan Stop Tokens:** Selalu tentukan stop tokens pembatas FIM `<｜fim end｜>` dan End-of-Sequence `<｜end of sentence｜>` agar model tidak melakukan halusinasi kode di luar batas kursor editor.

## Referensi Tools/Repo GitHub
- Repository: [deepseek-ai/DeepSeek-Coder-V2](https://github.com/deepseek-ai/DeepSeek-Coder-V2) - Open-source code LLM with MLA
- Repository: [deepseek-ai/DeepSeek-Math](https://github.com/deepseek-ai/DeepSeek-Math) - Pushing the limits of mathematical reasoning
- Repository: [sgl-project/sglang](https://github.com/sgl-project/sglang) - High-throughput inference engine for structured LLM execution
