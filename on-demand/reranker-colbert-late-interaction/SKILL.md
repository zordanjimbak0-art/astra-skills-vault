---
name: reranker-colbert-late-interaction
description: "Sistem pencarian semantik late-interaction token-level ColBERTv2."
---

# ColBERTv2 Late-Interaction & Neural Reranker System

Keahlian tingkat lanjut untuk arsitektur *two-stage retrieval* menggunakan mekanisme *late-interaction* ColBERTv2, *cross-encoder* BGE-Reranker-v2-m3, dan algoritma *Reciprocal Rank Fusion* (RRF) guna melipatgandakan relevansi (*relevance recall & precision*) pada pipeline RAG enterprise.

## Deskripsi
Arsitektur dense embedding konvensional memadatkan seluruh dokumen menjadi satu representasi vektor tunggal (bi-encoder pooling), yang kerap menyebabkan hilangnya nuansa terminologi spesifik dan hubungan semantik antar-kata. ColBERT (*Contextualized Late Interaction over BERT*) memelihara representasi embedding per-token untuk query dan dokumen, lalu menghitung relevansi menggunakan operator MaxSim (*Maximum Similarity*) yang sangat cepat. Digabungkan dengan BGE-Reranker-v2-m3 (cross-encoder multilingual canggih) dan RRF, sistem menghasilkan akurasi penemuan informasi yang jauh mengungguli pencarian vektor tunggal konvensional.

## Kapan Menggunakan
- RAG Pipeline yang menghasilkan *hallucination* akibat dokumen pendukung yang kurang tepat pada tahap retrieval awal.
- Sistem pencarian data hukum, medis, teknis, atau instruksi kode di mana kata kunci spesifik dan struktur kalimat krusial.
- Menggabungkan hasil multi-retriever (*Hybrid Search*: BM25 Lexical + Dense Vector + Sparse Splade) menjadi urutan peringkat akhir yang optimal.
- Memfilter ribuan *candidate chunks* menjadi top-3 hingga top-5 konteks terpadat sebelum disalurkan ke LLM.

## Prosedur & Implementasi Kode

### 1. Instalasi Dependensi
```bash
pip install FlagEmbedding sentence-transformers torch rank_bm25 numpy
```

### 2. Implementasi Hybrid Search dengan Reciprocal Rank Fusion (RRF) dan BGE-Reranker
```python
import numpy as np
from typing import List, Dict
from FlagEmbedding import FlagReranker

# Inisialisasi BGE-Reranker-v2-m3 (mendukung multilingual, multi-lingual Indo/Eng, FP16)
reranker = FlagReranker('BAAI/bge-reranker-v2-m3', use_fp16=True)

def reciprocal_rank_fusion(results_lists: List[List[str]], k: int = 60) -> List[Dict[str, float]]:
    """
    Menggabungkan multi-peringkat (misal: BM25 + Vector Search) dengan formula RRF:
    RRF_Score(d) = sum(1.0 / (k + rank(d)))
    """
    rrf_scores = {}
    for results in results_lists:
        for rank, doc in enumerate(results):
            if doc not in rrf_scores:
                rrf_scores[doc] = 0.0
            rrf_scores[doc] += 1.0 / (k + (rank + 1))
    
    sorted_docs = sorted(rrf_scores.items(), key=lambda item: item[1], reverse=True)
    return [{"doc": doc, "rrf_score": score} for doc, score in sorted_docs]

# Contoh pipeline retrieval
query = "Bagaimana cara optimasi memory footprint pada KV cache vLLM?"

# Hasil simulasi retrieval tahap 1 (Dense Retriever & BM25 Sparse)
vector_results = [
    "vLLM menggunakan PagedAttention untuk alokasi dinamis memori KV Cache.",
    "TensorRT-LLM mendukung FP8 quantization untuk KV cache.",
    "Model transformer membutuhkan memori sebanding dengan panjang konteks token."
]
bm25_results = [
    "vLLM menggunakan PagedAttention untuk alokasi dinamis memori KV Cache.",
    "Panduan instalasi CUDA 12.4 pada sistem operasi Linux Ubuntu.",
    "TensorRT-LLM mendukung FP8 quantization untuk KV cache."
]

# Tahap 1: Fusi Hasil dengan RRF
fused_candidates = reciprocal_rank_fusion([vector_results, bm25_results], k=60)
candidate_texts = [item["doc"] for item in fused_candidates[:10]]

# Tahap 2: Deep Cross-Encoder Reranking dengan BGE-Reranker
pairs = [[query, doc] for doc in candidate_texts]
scores = reranker.compute_score(pairs, normalize=True)

# Urutkan berdasarkan skor relevansi reranker tertinggi
ranked_final = sorted(
    zip(candidate_texts, scores), 
    key=lambda x: x[1], 
    reverse=True
)

print(f"--- Top Re-ranked Chunks untuk LLM Context ---")
for idx, (doc, score) in enumerate(ranked_final[:3]):
    print(f"[{idx + 1}] (Score: {score:.4f}) -> {doc}")
```

### 3. Integrasi ColBERT Late-Interaction MaxSim Logic
Konsep komputasi MaxSim ColBERT pada tensor token:
```python
import torch

def compute_colbert_maxsim(query_embeddings: torch.Tensor, doc_embeddings: torch.Tensor) -> float:
    """
    query_embeddings: [Q_len, Dim]
    doc_embeddings: [D_len, Dim]
    Late-Interaction MaxSim: sum over query tokens of max inner-product with doc tokens
    """
    # Matriks similarity inter-token [Q_len, D_len]
    sim_matrix = torch.matmul(query_embeddings, doc_embeddings.T)
    # Ambil nilai kemiripan tertinggi untuk tiap token query terhadap seluruh token dokumen
    max_sim_per_query_token, _ = torch.max(sim_matrix, dim=1)
    # Total akumulasi representasi
    score = torch.sum(max_sim_per_query_token).item()
    return score
```

## Best Practices
- **Batasi Kandidat Reranking (Pool Top-K):** Jalankan reranker hanya pada 30 hingga 100 dokumen kandidat teratas dari tahap 1 untuk menekan latensi inferensi di bawah 50-100 ms.
- **Aktifkan FP16 / TensorRT:** Model cross-encoder seperti BGE-Reranker-v2-m3 mengonsumsi komputasi kuadratik $O(N \cdot L^2)$. Selalu aktifkan `use_fp16=True` atau konversikan ke ONNX Runtime untuk akselerasi optimal.
- **Normalisasi Skor Reranker:** Gunakan `normalize=True` pada BGE-Reranker agar output berada dalam rentang [0, 1] yang dapat diberi ambang batas (*threshold filter*, misal hanya terima dokumen dengan score > 0.65).
- **RRF Constant $k$ Tuning:** Nilai standar $k=60$ sangat efektif mencegah bias dokumen yang berada di peringkat 1 pada satu mesin pencari namun absen di mesin pencari lainnya.

## Referensi Tools/Repo GitHub
- Repository: [BAAI/FlagEmbedding](https://github.com/FlagOpen/FlagEmbedding) - State-of-the-art BGE Embeddings & Reranker series
- Repository: [stanford-futuredata/ColBERT](https://github.com/stanford-futuredata/ColBERT) - Efficient and effective retrieval via late interaction
- Repository: [AnswerDotAI/RAGatouille](https://github.com/AnswerDotAI/RAGatouille) - Framework jembatan mudah untuk implementasi ColBERT
