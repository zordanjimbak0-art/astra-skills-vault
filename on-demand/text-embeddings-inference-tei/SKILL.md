---
name: text-embeddings-inference-tei
description: "Serving embedding teks ultra-cepat Hugging Face TEI dengan dynamic batching."
---

# 🚀 Text Embeddings Inference (TEI): Serving Embedding & Reranker Ultra-Cepat Hugging Face

Modul keahlian tingkat lanjut untuk mengoperasikan, mengoptimalkan, dan mengintegrasikan server inferensi **Text Embeddings Inference (TEI)** dari Hugging Face. TEI adalah toolkit berperforma tinggi berbasis bahasa pemrograman **Rust** dan framework tensor **Candle** yang dirancang secara spesifik untuk menyajikan model text embedding dan cross-encoder reranker dengan throughput ekstrem dan latensi sub-milidetik.

---

## ## Deskripsi
Metode konvensional penyajian model embedding (seperti FastAPI membungkus *SentenceTransformers* dalam Python) memiliki kelemahan struktural yang membatasi performa: overhead Global Interpreter Lock (GIL) Python, alokasi memori berlebih saat menyalin tensor ke memori CPU/GPU, serta ketiadaan penjadwalan dinamis pada level token.

**Text Embeddings Inference (TEI)** menyelesaikan bottleneck ini melalui rekayasa sistem tingkat rendah:
1. **Token-Level Dynamic Batching**: Mengelompokkan panggilan API konkuren yang tiba dalam jendela waktu mikrodetik ke dalam satu batch matriks GPU tanpa harus menunggu seluruh batch selesai.
2. **Greedy Sequence Packing**: Menghilangkan komputasi token padding yang sia-sia dengan memadatkan beberapa sequence pendek ke dalam satu baris komputasi panjang (*padded-free attention*).
3. **Optimasi FlashAttention & Custom Kernels**: Menggunakan kernel kustom CUDA/Triton untuk operasi attention dan pooling (Mean, CLS, Last-Token, Normalization) langsung pada memori VRAM GPU.
4. **Bebas Runtime Python**: Kode server, parsing HTTP/gRPC, tokenisasi, hingga eksekusi bobot model berjalan 100% di lingkungan Rust yang aman dari data race dan memory leak.
5. **Dukungan Ganda (Embedding & Reranker)**: Mampu bertindak sebagai server embedding vektor (1D dense vector) maupun cross-encoder reranking (memberikan skor relevansi pasangan query-dokumen).

---

## ## Kapan Menggunakan
- **Pipeline RAG Skala Besar (Enterprise Retrieval-Augmented Generation)**: Memerlukan ekstraksi representasi vektor dari ribuan potongan dokumen dalam hitungan detik.
- **Serving Reranker Berlatensi Kritis**: Tahap kedua reranking hasil pencarian (search reranking) yang wajib merespons di bawah 10 milidetik (p95).
- **Batch Indexing Basis Data Vektor**: Mengindeks jutaan record teks ke dalam Qdrant, Milvus, ChromaDB, atau pgvector dengan pemanfaatan penuh hardware GPU.
- **Pengganti Mandiri (Drop-in Replacement) untuk OpenAI Embeddings API**: Menyediakan endpoint `/v1/embeddings` lokal yang kompatibel dengan library OpenAI namun sepenuhnya on-premise dan berbiaya nol.

---

## ## Prosedur & Implementasi Teknis

### 1. Deployment Container Docker TEI (GPU Acceleration)
Jalankan image Docker resmi TEI dengan konfigurasi parameter batching optimal:

```bash
# 1. Serving Model Embedding Dense (Contoh: BAAI/bge-large-en-v1.5)
docker run --gpus all -p 8080:80 \
    -v $HOME/.cache/huggingface:/data \
    --pull always \
    ghcr.io/huggingface/text-embeddings-inference:1.5 \
    --model-id BAAI/bge-large-en-v1.5 \
    --max-client-batch-size 128 \
    --max-batch-tokens 16384 \
    --auto-truncate \
    --pooling mean

# 2. Serving Model Cross-Encoder Reranker (Contoh: BAAI/bge-reranker-large) pada Port 8081
docker run --gpus all -p 8081:80 \
    -v $HOME/.cache/huggingface:/data \
    --pull always \
    ghcr.io/huggingface/text-embeddings-inference:1.5 \
    --model-id BAAI/bge-reranker-large \
    --max-client-batch-size 64 \
    --max-batch-tokens 8192
```

### 2. Klien Asinkron Python Berkecepatan Tinggi (HTTPX Client)
Gunakan antarmuka REST API bawaan TEI untuk menghasilkan embedding dan reranking:

```python
import httpx
import asyncio
import numpy as np
from typing import List, Dict, Any

TEI_EMBED_URL = "http://localhost:8080"
TEI_RERANK_URL = "http://localhost:8081"

class TEIClient:
    def __init__(self, embed_base_url: str, rerank_base_url: str):
        # Menggunakan koneksi HTTP Keep-Alive dengan pool koneksi besar
        limits = httpx.Limits(max_keepalive_connections=50, max_connections=100)
        self.client = httpx.AsyncClient(limits=limits, timeout=10.0)
        self.embed_url = f"{embed_base_url}/embed"
        self.rerank_url = f"{rerank_base_url}/rerank"

    async def get_embeddings(self, texts: List[str], normalize: bool = True) -> np.ndarray:
        """Mengirim kumpulan teks untuk diekstraksi menjadi dense embeddings vektor."""
        payload = {
            "inputs": texts,
            "normalize": normalize,
            "truncate": True
        }
        response = await self.client.post(self.embed_url, json=payload)
        response.raise_for_status()
        # Output berukuran (len(texts), embedding_dim)
        embeddings = np.array(response.json(), dtype=np.float32)
        return embeddings

    async def rerank(self, query: str, texts: List[str]) -> List[Dict[str, Any]]:
        """Mengurutkan kembali dokumen berdasarkan relevansi semantik terhadap query."""
        payload = {
            "query": query,
            "texts": texts,
            "truncate": True
        }
        response = await self.client.post(self.rerank_url, json=payload)
        response.raise_for_status()
        # Response berisi list of: {"index": 0, "score": 0.985}
        results = response.json()
        # Urutkan berdasarkan skor tertinggi ke terendah
        results.sort(key=lambda x: x["score"], reverse=True)
        return results

    async def close(self):
        await self.client.aclose()

# Contoh Penggunaan End-to-End
async def main():
    tei = TEIClient(TEI_EMBED_URL, TEI_RERANK_URL)
    
    # 1. Uji ekstraksi embedding
    documents = [
        "Vulkan API menyediakan kontrol low-level langsung terhadap hardware GPU.",
        "Kompresi model LLM menggunakan format GGUF sangat efektif untuk VRAM kecil.",
        "Outlines menjamin struktur JSON bebas dari syntax error melalui regex FSM.",
        "Resep masakan tradisional rendang daging sapi kaya rempah nusantara."
    ]
    
    embeddings = await tei.get_embeddings(documents)
    print(f"[+] Berhasil membuat {embeddings.shape[0]} vektor dengan dimensi {embeddings.shape[1]}")
    
    # 2. Uji reranking dokumen terhadap query teknis
    query = "Bagaimana cara akselerasi model AI pada GPU dengan resource terbatas?"
    ranked_docs = await tei.rerank(query, documents)
    
    print(f"\n[+] Hasil Reranking untuk Query: '{query}'")
    for rank, item in enumerate(ranked_docs, start=1):
        idx = item["index"]
        score = item["score"]
        print(f"{rank}. [Skor: {score:.4f}] {documents[idx]}")
        
    await tei.close()

if __name__ == "__main__":
    asyncio.run(main())
```

### 3. Integrasi Drop-in Replacement untuk OpenAI API SDK
TEI mengekspos endpoint standar `/v1/embeddings`, sehingga kompatibel tanpa modifikasi kode aplikasi:

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:8080/v1",
    api_key="tidak-diperlukan"  # TEI lokal tidak memerlukan autentikasi
)

response = client.embeddings.create(
    model="BAAI/bge-large-en-v1.5",
    input=["Infrastruktur cloud berkinerja tinggi", "Sistem operasi real-time"]
)

vector_1 = response.data[0].embedding
print(f"Dimensi vektor dari OpenAI client: {len(vector_1)}")
```

### 4. Skrip Benchmarking Throughput & Latensi Massal
Skrip untuk mengukur QPS (Queries Per Second) dan Throughput (Vektor/Detik):

```python
import asyncio
import time
import httpx

async def benchmark_tei_throughput(endpoint: str, total_requests: int = 500, concurrency: int = 20):
    sample_text = "Pengujian akselerasi embedding teks menggunakan dynamic batching Rust HuggingFace TEI."
    semaphore = asyncio.Semaphore(concurrency)
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        async def send_req():
            async with semaphore:
                resp = await client.post(f"{endpoint}/embed", json={"inputs": [sample_text] * 16})
                return resp.status_code == 200

        t0 = time.perf_counter()
        tasks = [send_req() for _ in range(total_requests)]
        results = await asyncio.gather(*tasks)
        elapsed = time.perf_counter() - t0
        
        success = sum(results)
        total_vectors = success * 16
        print("=== HASIL BENCHMARK TEI ===")
        print(f"Waktu Total       : {elapsed:.2f} detik")
        print(f"Request Sukses    : {success}/{total_requests}")
        print(f"Throughput        : {total_vectors / elapsed:.2f} vektor/detik")
        print(f"Rata-rata Latensi : {(elapsed / total_requests) * 1000:.2f} ms/req")
```

---

## ## Best Practices
1. **Konfigurasi `--max-batch-tokens` yang Proporsional**:
   - Nilai default adalah `16384`. Pada GPU dengan VRAM 8 GB - 12 GB, jaga nilai ini antara `8192` hingga `16384`. Nilai yang terlalu tinggi dapat memicu CUDA Out-of-Memory ketika banyak request teks panjang datang bersamaan.
2. **Aktifkan `--auto-truncate`**:
   - Selalu pasang flag `--auto-truncate` pada server TEI untuk memotong input yang melebihi batas panjang konteks model (misal 512 token) secara otomatis alih-alih melempar error HTTP 400.
3. **Penggunaan Format FP16 / BF16**:
   - TEI memuat model secara default dalam presisi FP16 atau BF16. Ini memangkas separuh kebutuhan memori VRAM dan melipatgandakan throughput tanpa penurunan metrik akurasi MTEB.
4. **Koneksi Klien Persistent (HTTP Keep-Alive & Connection Pooling)**:
   - Hindari membuat objek HTTP client baru untuk setiap panggilan API. Gunakan satu shared instance client dengan connection pool yang besar (`max_connections=100+`) untuk mencegah bottleneck TCP handshake.

---

## ## Referensi Tools
- **Repositori Resmi:** [huggingface/text-embeddings-inference](https://github.com/huggingface/text-embeddings-inference)
- **Framework Tensor Rust:** [huggingface/candle](https://github.com/huggingface/candle)
- **MTEB Benchmark Leaderboard:** https://huggingface.co/spaces/mteb/leaderboard
- **Katalog Model Kompatibel:** Hugging Face Models (`pipeline_tag: feature-extraction` atau `text-ranking`)
