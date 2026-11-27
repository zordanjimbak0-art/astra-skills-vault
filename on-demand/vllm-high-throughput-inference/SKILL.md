---
name: vllm-high-throughput-inference
description: "Engine inferensi LLM throughput ekstrem dengan PagedAttention."
---

# ⚡ vLLM High-Throughput Inference Engine & Serving Optimization

Modul keahlian tingkat lanjut untuk mengoperasikan, mengoptimalkan, dan mengintegrasikan engine inferensi LLM ultra-cepat **vLLM**. Modul ini berfokus pada teknik penyajian (serving) model AI open-source (seperti Llama 3, DeepSeek, Qwen 2.5, Mistral) dengan throughput maksimal, pemanfaatan algoritma **PagedAttention** untuk memangkas fragmentasi memori GPU, penjadwalan iteratif (continuous batching), chunked prefill, prefix caching, dan orkestrasi multi-GPU via Tensor Parallelism.

---

## ## Deskripsi
vLLM dikembangkan oleh UC Berkeley untuk menyelesaikan bottleneck utama dalam inferensi LLM: alokasi memori Key-Value (KV) Cache yang tidak efisien pada GPU. Dalam inferensi standar, KV Cache dialokasikan secara kontigu dan statis berdasarkan panjang konteks maksimum, menyebabkan hingga 60%-80% VRAM GPU terbuang sia-sia (internal and external memory fragmentation).

Fitur arsitektural utama:
1. **PagedAttention**: Mengadopsi prinsip memori virtual dan paging sistem operasi ke dalam KV Cache GPU. Memori dibagi menjadi blok-blok halaman fisik non-kontigu, memungkinkan utilisasi VRAM mendekati 96%.
2. **Continuous Batching (Iteration-level Scheduling)**: Menghilangkan keharusan menunggu seluruh sequence dalam satu batch selesai. Permintaan baru dapat segera disuntikkan ke dalam iterasi komputasi berikutnya saat sequence lain sedang menghasilkan token.
3. **Chunked Prefill & Prefix Caching**: Memecah pemrosesan prompt panjang menjadi potongan-potongan terkelola (chunked) untuk mencegah spike latensi token berikutnya, serta menyimpan representasi KV cache dari prompt sistem berulang (`--enable-prefix-caching`).
4. **Tensor Parallelism & Distributed Serving**: Membagi bobot model secara horizontal lintas beberapa GPU (menggunakan PyTorch Distributed & Megatron-LM style TP) untuk menjalankan model berukuran besar (70B+) dengan latensi ultra-rendah.
5. **OpenAI-Compatible REST API**: Server bawaan yang sepenuhnya kompatibel dengan antarmuka endpoint `/v1/chat/completions` dan `/v1/completions`.

---

## ## Kapan Menggunakan
- **Infrastruktur API Mandiri (Self-Hosted Model Gateway)**: Menggantikan ketergantungan pada API cloud pihak ketiga dengan menjalankan model open-source berkecepatan tinggi di workstation atau server privat.
- **Serving Multi-User dengan Throughput Tinggi**: Aplikasi enterprise, chatbot layanan pelanggan, atau agen otonom yang melayani ratusan panggilan API paralel per detik.
- **Batch Processing Berukuran Masif**: Menghasilkan inferensi pada jutaan baris data teks secara offline dengan efisiensi waktu komputasi optimal.
- **Serving Model Ukuran Besar (70B-405B)**: Mengoperasikan model raksasa pada cluster multi-GPU dengan partisi Tensor Parallelism.

---

## ## Prosedur & Implementasi Kode

### 1. Inferensi Batch Offline Berkinerja Tinggi (Python SDK)
Jalankan komputasi inferensi langsung menggunakan arsitektur engine vLLM lokal:

```python
from vllm import LLM, SamplingParams

# 1. Konfigurasi parameter sampling
sampling_params = SamplingParams(
    temperature=0.7,
    top_p=0.9,
    max_tokens=512,
    presence_penalty=0.1,
    frequency_penalty=0.1
)

# 2. Inisialisasi model LLM dengan alokasi VRAM teroptimasi
# Model Llama-3 8B Instruct dengan Tensor Parallelism pada 1 GPU
llm = LLM(
    model="meta-llama/Meta-Llama-3-8B-Instruct",
    tensor_parallel_size=1,            # Sesuaikan dengan jumlah GPU tersedia
    gpu_memory_utilization=0.90,        # Alokasikan 90% VRAM untuk model & KV Cache
    max_model_len=8192,                # Batas konteks token
    enforce_eager=False,               # Gunakan CUDA Graphs untuk latensi decoding terendah
    enable_prefix_caching=True         # Caching prompt sistem berulang
)

# 3. Kumpulan prompt untuk evaluasi massal
prompts = [
    "Jelaskan prinsip kerja PagedAttention dalam arsitektur vLLM secara singkat.",
    "Bagaimana continuous batching mengurangi waktu idle pada inferensi GPU?",
    "Tuliskan fungsi Python untuk menghitung cosine similarity antara dua vektor."
]

# 4. Eksekusi inferensi batch secara simultan
outputs = llm.generate(prompts, sampling_params)

for output in outputs:
    prompt = output.prompt
    generated_text = output.outputs[0].text
    print(f"Prompt: {prompt}\nOutput:\n{generated_text.strip()}\n" + "="*50)
```

### 2. Deployment Server OpenAI-Compatible (Production CLI & Client Integration)
Jalankan server produksi berkapasitas tinggi di latar belakang:

```bash
# Menjalankan server vLLM dengan multi-GPU (2 GPU) dan kuantisasi AWQ jika VRAM terbatas
python -m vllm.entrypoints.openai.api_server \
    --model casperhansen/llama-3-70b-instruct-awq \
    --quantization awq \
    --tensor-parallel-size 2 \
    --gpu-memory-utilization 0.92 \
    --max-model-len 8192 \
    --enable-chunked-prefill \
    --enable-prefix-caching \
    --port 8000 \
    --host 0.0.0.0
```

Integrasi klien Python menggunakan SDK standar OpenAI:

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:8000/v1",
    api_key="token-vllm-local"  # Dummy key untuk endpoint lokal
)

completion = client.chat.completions.create(
    model="casperhansen/llama-3-70b-instruct-awq",
    messages=[
        {"role": "system", "content": "Kamu adalah asisten teknis AI berkinerja tinggi."},
        {"role": "user", "content": "Analisis dampak speculative decoding terhadap latensi token pertama."}
    ],
    temperature=0.2
)

print(completion.choices[0].message.content)
```

---

## ## Best Practices
1. **Penyetelan `gpu_memory_utilization`**: Nilai default adalah 0.90. Jika sering mengalami CUDA Out-of-Memory (OOM) akibat lonjakan sequence mendadak, turunkan ke 0.85. Jangan pernah menyetelnya ke 1.00 karena sistem memerlukan sisa buffer CUDA runtime.
2. **Aktifkan `--enable-prefix-caching`**: Sangat krusial untuk arsitektur multi-agen dan aplikasi RAG di mana instruksi sistem atau dokumen referensi berukuran ribuan token dikirim berulang kali.
3. **Kuantisasi Cerdas (AWQ / FP8)**: Untuk model di atas 30B pada hardware consumer atau single workstation, gunakan format bobot AWQ (4-bit) atau FP8 (pada arsitektur GPU Ada Lovelace / Hopper) untuk melipatgandakan throughput tanpa degradasi kualitas output.
4. **CUDA Graphs vs Eager Mode**: Pertahankan `enforce_eager=False` (default) untuk memanfaatkan kompilasi CUDA Graph yang mempercepat fase token decoding hingga 2x lipat.
5. **Observabilitas Metrik Prometheus**: vLLM mengekspos endpoint `/metrics`. Pantau metrik `vllm:num_requests_waiting` dan `vllm:gpu_cache_usage_factor` untuk mendeteksi kapan sistem membutuhkan penambahan GPU worker.

---

## ## Referensi Tools/Repo GitHub
- **Repositori Utama:** [vllm-project/vllm](https://github.com/vllm-project/vllm)
- **Komponen Inti:** FlashAttention-2, FlashInfer, Triton GPU Kernels
- **Dokumentasi Resmi:** https://docs.vllm.ai/
- **Pustaka Python:** `pip install vllm`
