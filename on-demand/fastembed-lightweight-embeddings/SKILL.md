---
name: fastembed-lightweight-embeddings
description: "Pembangkitan embedding vektor ringan berbasis ONNX FastEmbed Qdrant."
---

# FastEmbed Lightweight ONNX Vector Embeddings

Keahlian tingkat tinggi untuk menghasilkan representasi vektor dense & sparse berkecepatan tinggi menggunakan pustaka FastEmbed (Qdrant), berjalan di atas ONNX Runtime tanpa dependensi PyTorch yang berat, teroptimasi penuh untuk CPU multi-threading, container minimalis, dan arsitektur serverless.

## Deskripsi
Pustaka embedding konvensional (seperti Sentence-Transformers atau Hugging Face Transformers) mewajibkan instalasi ekosistem PyTorch lengkap yang memakan ruang disk 2 hingga 5 GB serta overhead memori inisialisasi yang besar. FastEmbed (dikembangkan oleh Qdrant) memecahkan masalah ini dengan mengonversi model embedding terpopuler (BGE, MiniLM, E5, Nomic, SPLADE, CLIP) ke format ONNX (*Open Neural Network Exchange*). FastEmbed berukuran sangat ramping (< 150 MB), melakukan inferensi melalui runtime C++ ONNX yang teroptimasi SIMD/AVX di CPU, serta mengembalikan hasil secara asinkron/generator streaming.

## Kapan Menggunakan
- Lingkungan container Docker ringan, microservices, atau serverless functions (AWS Lambda, Cloudflare Containers) dengan batasan ukuran *cold-start* image.
- Pembuatan embedding pada server atau laptop tanpa kartu grafis khusus (100% CPU inference berkecepatan tinggi).
- Menghindari konflik versi CUDA, driver GPU, dan dependency hell pustaka Torch di lingkungan produksi.
- Membutuhkan representasi vektor gabungan (*Hybrid Embeddings*: Dense Vectors + Sparse Lexical SPLADE / BM25) dalam satu antarmuka terpadu.

## Prosedur & Implementasi Kode

### 1. Instalasi FastEmbed
Instalasi instan tanpa memerlukan PyTorch atau CUDA Toolkit:
```bash
pip install fastembed
# Atau jika memiliki GPU NVIDIA dan ingin akselerasi ONNX CUDA:
# pip install fastembed-gpu
```

### 2. Implementasi Dense Text Embedding dengan Streaming Generator
```python
from fastembed import TextEmbedding
from typing import List
import time

# Inisialisasi model (otomatis mengunduh model ONNX terkuantisasi INT8/FP32)
# Model pilihan: 'BAAI/bge-small-en-v1.5', 'sentence-transformers/all-MiniLM-L6-v2', 'nomic-ai/nomic-embed-text-v1.5'
embedding_model = TextEmbedding(
    model_name="BAAI/bge-small-en-v1.5",
    threads=4 # Alokasi thread CPU sesuai jumlah core fisik
)

dokumen_teks = [
    "Sistem ASTRA mengoptimalkan latensi komputasi agen AI.",
    "FastEmbed menggunakan ONNX Runtime untuk komputasi vektor CPU ultra-cepat.",
    "Vector search Qdrant mendukung pencarian gabungan dense dan sparse SPLADE.",
    "Arsitektur serverless memerlukan container image berukuran kecil."
]

start_time = time.time()

# embed() mengembalikan generator Python untuk efisiensi memori (lazy-evaluation)
embeddings_generator = embedding_model.embed(dokumen_teks, batch_size=32)

# Konversi ke list numpy array
embeddings_list = list(embeddings_generator)

duration = time.time() - start_time
print(f"Selesai membuat {len(embeddings_list)} embeddings dalam {duration:.4f} detik.")
print(f"Dimensi Vektor: {len(embeddings_list[0])}")
```

### 3. Implementasi Sparse Embedding (SPLADE) untuk Hybrid Search
Sparse embedding menghasilkan kamus token dengan bobot relevansi (*non-zero term weights*), sangat ampuh untuk kata kunci spesifik:
```python
from fastembed import SparseTextEmbedding

sparse_model = SparseTextEmbedding(model_name="prithivida/Splade_PP_en_v1")

query = "Bagaimana arsitektur ONNX Runtime?"
sparse_results = list(sparse_model.embed([query]))

# Output berisi indeks token kamus dan nilai bobotnya
print("Indeks Token:", sparse_results[0].indices[:5])
print("Bobot Relevansi:", sparse_results[0].values[:5])
```

### 4. Integrasi Langsung ke Database Vektor Qdrant
```python
from qdrant_client import QdrantClient

client = QdrantClient(":memory:") # Database in-memory untuk testing cepat
collection_name = "fastembed_knowledge"

client.add(
    collection_name=collection_name,
    documents=dokumen_teks,
    metadata=[{"source": "local"} for _ in dokumen_teks]
    # Qdrant client secara native menggunakan FastEmbed jika model embedding diaktifkan
)

# Query pencarian
search_results = client.query(
    collection_name=collection_name,
    query_text="Optimasi kecepatan komputasi CPU"
)

for res in search_results:
    print(f"Skor: {res.score:.4f} | Teks: {res.document}")
```

## Best Practices
- **Pemanfaatan Generator Streaming:** Selalu perlakukan output `model.embed(texts)` sebagai iterator streaming saat memproses ratusan ribu baris teks. Hindari memanggil `list()` langsung pada seluruh dataset untuk mencegah *RAM out-of-memory*.
- **Konfigurasi Thread CPU:** Atur parameter `threads` pada inisialisasi model agar sesuai dengan jumlah core fisik CPU mesin host (bukan virtual hyper-threading) guna mencegah *thread contention*.
- **Manajemen Model Cache:** FastEmbed menyimpan model di folder cache default `~/.cache/fastembed/`. Di lingkungan CI/CD atau Docker build, tentukan `cache_dir` khusus dan mount volume agar tidak mengunduh ulang model saat kontainer direstart.
- **Pilihan Model Quantized:** Untuk efisiensi CPU maksimal, pilih varian model ONNX yang telah dikuantisasi ke INT8 untuk memangkas penggunaan RAM sebesar 50% dan meningkatkan throughput generasi hingga 2x lipat.

## Referensi Tools/Repo GitHub
- Repository: [qdrant/fastembed](https://github.com/qdrant/fastembed) - Fast, accurate, lightweight Python library to generate text embeddings
- Runtime: [microsoft/onnxruntime](https://github.com/microsoft/onnxruntime) - Cross-platform, high performance ML inferencing and training accelerator
- Database: [qdrant/qdrant](https://github.com/qdrant/qdrant) - Open-source vector search engine with native FastEmbed support
