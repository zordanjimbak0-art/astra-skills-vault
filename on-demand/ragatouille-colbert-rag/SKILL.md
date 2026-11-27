---
name: ragatouille-colbert-rag
description: "Implementasi RAG berkecepatan tinggi dengan RAGatouille ColBERT."
---

# RAGatouille ColBERT High-Speed RAG & PLAID Indexing

Keahlian tingkat lanjut untuk mengimplementasikan *Retrieval-Augmented Generation* (RAG) modern berkecepatan tinggi menggunakan pustaka RAGatouille, mesin pengindeksan teroptimasi PLAID (*Performance-optimized Late Interaction for Asymmetric Information Retrieval*), serta representasi semantik multi-vektor tingkat token.

## Deskripsi
RAGatouille (dikembangkan oleh AnswerDotAI) menyederhanakan penggunaan model *late-interaction* canggih ColBERTv2 menjadi API Python yang elegan dan modular. Dibandingkan sistem RAG berbasis *dense vector embedding* konvensional (yang memadatkan 500 kata menjadi 1 vektor berukuran 1536 float), ColBERT memetakan setiap token dokumen ke dalam vektor embedding tersendiri. Berkat mesin pengindeksan PLAID, RAGatouille mampu melakukan pencarian semantik dengan akurasi setara *cross-encoder* pada latensi sub-milidetik (< 10 ms) untuk jutaan dokumen, tanpa overhead komputasi kuadratik.

## Kapan Menggunakan
- Menggantikan pipeline RAG dense tradisional yang gagal menemukan referensi spesifik akibat hilangnya detail saat *vector averaging / pooling*.
- Membangun sistem pencarian dokumen skala besar (ratusan ribu halaman) yang menuntut latensi pencarian di bawah 10-20 milidetik.
- Aplikasi tanya-jawab teknis di mana pertanyaan pengguna mengandung istilah langka, kode fungsi, singkatan industri, atau jargon khusus.
- Memerlukan integrasi cepat ColBERT ke dalam framework LangChain, LlamaIndex, atau backend kustom.

## Prosedur & Implementasi Kode

### 1. Instalasi Dependensi
```bash
pip install ragatouille
```

### 2. Membangun Indexing Dokumen dengan RAGatouille (PLAID Index)
```python
from ragatouille import RAGPretrainedModel

# Inisialisasi model ColBERTv2 yang telah dilatih (pre-trained)
RAG = RAGPretrainedModel.from_pretrained("colbert-ir/colbertv2.0")

# Koleksi dokumen teks enterprise
dokumen_korpus = [
    "Sistem ASTRA AI menggunakan arsitektur microservices terdistribusi dengan orkestrasi gRPC.",
    "Protokol komunikasi MCP (Model Context Protocol) memungkinkan LLM mengakses tools lokal via JSON-RPC.",
    "Optimasi vLLM menggunakan teknik PagedAttention untuk mencegah fragmentasi memori KV Cache pada GPU.",
    "WhisperX memanfaatkan model Wav2Vec 2.0 untuk melakukan forced phoneme alignment dengan presisi kata.",
    "RAGatouille membungkus ColBERTv2 dan menggunakan PLAID indexing untuk retrieval sub-milidetik."
]

# Dokumen ID dan metadata opsional
doc_ids = ["doc_1", "doc_2", "doc_3", "doc_4", "doc_5"]
doc_metadatas = [{"kategori": "arsitektur"}, {"kategori": "protokol"}, {"kategori": "gpu"}, {"kategori": "audio"}, {"kategori": "rag"}]

# Langkah Indexing: Kompresi tensor token ke PLAID index (nbits=2 untuk efisiensi RAM masif)
index_path = RAG.index(
    index_name="Astra_Knowledge_ColBERT",
    collection=dokumen_korpus,
    document_ids=doc_ids,
    document_metadatas=doc_metadatas,
    max_document_length=256,
    split_documents=True
)

print(f"Index berhasil dibangun di: {index_path}")
```

### 3. Pemuatan Index Tersimpan dan Eksekusi Retrieval Cepat
```python
from ragatouille import RAGPretrainedModel

# Memuat index PLAID yang telah dibuat sebelumnya dari disk
RAG = RAGPretrainedModel.from_index(".ragatouille/colbert/indexes/Astra_Knowledge_ColBERT")

query = "Bagaimana cara menangani pemborosan memori KV Cache pada inferensi GPU?"

# Eksekusi pencarian late-interaction MaxSim
results = RAG.search(query=query, k=2)

print("--- Hasil Pencarian Teratas ColBERT ---")
for hit in results:
    print(f"Skor Relevansi: {hit['score']:.4f}")
    print(f"ID Dokumen    : {hit['document_id']}")
    print(f"Konten Teks   : {hit['content']}")
    print(f"Metadata      : {hit['document_metadata']}")
    print("-" * 50)
```

### 4. Integrasi LangChain Retriever
```python
# Menggunakan RAGatouille sebagai retriever native pada LangChain
langchain_retriever = RAG.as_langchain_retriever(k=3)
```

## Best Practices
- **Konfigurasi `nbits` untuk Ukuran Index:** Default kuantisasi PLAID adalah 2-bit (`nbits=2`). Ini memangkas ukuran index disk hingga 90% dengan degradasi akurasi kurang dari 1%. Gunakan `nbits=4` hanya jika akurasi adalah prioritas mutlak di atas efisiensi memori.
- **Segmentasi Panjang Dokumen (`max_document_length`):** Atur panjang chunk antara 180 hingga 256 token. ColBERT beroperasi pada tingkat token, sehingga chunk yang lebih pendek dan fokus memberikan representasi yang lebih tajam dibandingkan chunk raksasa 1000 token.
- **Dukungan Multilingual:** Model default `colbertv2.0` optimal untuk Bahasa Inggris. Untuk korpus multilingual campuran (Indonesia/Inggris), gunakan varian ColBERT multilingual seperti `jinaai/jina-colbert-v1-en` atau checkpoint yang di-fine-tune dengan dataset multibahasa.
- **Hindari Re-Indexing Berulang:** Simpan hasil index ke direktori permanen dan gunakan `RAGPretrainedModel.from_index()` pada fase produksi untuk menghemat waktu inisialisasi.

## Referensi Tools/Repo GitHub
- Repository: [AnswerDotAI/RAGatouille](https://github.com/AnswerDotAI/RAGatouille) - ColBERT made simple for RAG
- Repository: [stanford-futuredata/ColBERT](https://github.com/stanford-futuredata/ColBERT) - The ColBERT retrieval model and PLAID index engine
- Paper: *PLAID: An Efficient Engine for Late Interaction Retrieval* (Santhanam et al.)
