---
name: llama-index-advanced-rag
description: "Pipeline RAG tingkat lanjut LlamaIndex."
---

# 📚 LlamaIndex Advanced RAG Pipelines & Hybrid Fusion Retrieval

Modul keahlian tingkat lanjut untuk merancang, mengimplementasikan, dan mengevaluasi arsitektur **Retrieval-Augmented Generation (RAG)** modern menggunakan framework **LlamaIndex**. Modul ini melampaui pendekatan naive RAG (chunk-and-vector search sederhana) dengan menerapkan strategi dekonstruksi pertanyaan kompleks (*sub-question query decomposition*), pencarian hibrida multi-modal (*dense semantic + sparse keyword BM25 fusion*), serta pemfilteran kontekstual menggunakan *cross-encoder rerankers*.

---

## ## Deskripsi
Dalam lingkungan data korporat atau dokumen teknis skala besar, pencarian berbasis kemiripan kosinus (cosine similarity) sederhana kerap gagal menangkap kata kunci spesifik (seperti nomor SKU, kode error, atau akronim khusus) serta gagal menjawab pertanyaan yang membutuhkan sintesis dari berbagai bagian dokumen.

LlamaIndex Advanced RAG mengintegrasikan teknik-teknik canggih:
1. **Hybrid Search Fusion (Reciprocal Rank Fusion / RRF)**: Menggabungkan kekuatan embedding vektor semantik (Dense Retriever) untuk memahami nuansa makna konseptual dengan algoritma BM25 (Sparse Retriever) untuk akurasi kata kunci eksak.
2. **Sub-Question Query Decomposition**: Memecah query pengguna yang kompleks dan multitafsir menjadi sub-pertanyaan yang lebih kecil dan fokus, mengeksekusi retrieval pada subset data yang tepat, lalu menggabungkan jawabannya secara holistik.
3. **Contextual Reranking**: Menggunakan model Cross-Encoder (seperti Cohere Rerank atau BGE-Reranker) untuk menghitung skor relevansi sejati antara pertanyaan pengguna dan kandidat chunk dokumen, membuang informasi yang tidak relevan (noise) sebelum diserahkan ke LLM generator.
4. **Hierarchical & Sentence Window Retrieval**: Menyimpan unit pencarian kecil (kalimat/paragraf pendek) untuk presisi retrieval vektor, namun memperluas jendela konteks ke paragraf sekitarnya saat teks diinjeksikan ke prompt LLM.

---

## ## Kapan Menggunakan
- **Analisis Dokumen Komparatif**: Menjawab pertanyaan seperti *"Bandingkan arsitektur memori GPU pada dokumen Whitepaper A dengan dokumen Whitepaper B"*.
- **Pencarian Data Teknis & Hukum Presisi Tinggi**: Domain di mana satu kesalahan kata kunci atau angka klausul hukum dapat berakibat fatal.
- **Minimasi Halusinasi Konteks**: Dokumen panjang yang memerlukan sitasi sumber yang dapat diverifikasi secara eksak.
- **RAG Multi-Koleksi**: Sistem yang harus mencari data melintasi beberapa basis data berbeda (misal: FAQ internal, dokumentasi API, dan log percakapan).

---

## ## Prosedur & Implementasi Kode

### 1. Konfigurasi Hybrid Retriever dengan Reciprocal Rank Fusion (RRF)
Bangun indeks vektor dan sparse retriever, lalu gabungkan hasil pencarian secara optimal:

```python
import os
from llama_index.core import Document, VectorStoreIndex, Settings
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core.retrievers import QueryFusionRetriever
from llama_index.retrievers.bm25 import BM25Retriever
from llama_index.embeddings.openai import OpenAIEmbedding
from llama_index.llms.openai import OpenAI

# 1. Konfigurasi Global Model & Embedding
Settings.llm = OpenAI(model="gpt-4o", temperature=0.1)
Settings.embed_model = OpenAIEmbedding(model="text-embedding-3-small")

# 2. Parsing Dokumen dengan Chunking Terstruktur
splitter = SentenceSplitter(chunk_size=512, chunk_overlap=64)
sample_docs = [
    Document(text="ASTRA AI Architecture 2026 beroperasi menggunakan model hybrid neural state.", metadata={"doc_id": "tech_spec_01"}),
    Document(text="vLLM memanfaatkan PagedAttention untuk mengeliminasi fragmentasi memori KV Cache.", metadata={"doc_id": "infra_spec_02"}),
]
nodes = splitter.get_nodes_from_documents(sample_docs)

# 3. Bangun Dense Vector Index
vector_index = VectorStoreIndex(nodes)
vector_retriever = vector_index.as_retriever(similarity_top_k=5)

# 4. Bangun Sparse BM25 Keyword Retriever
bm25_retriever = BM25Retriever.from_defaults(nodes=nodes, similarity_top_k=5)

# 5. Gabungkan menjadi QueryFusionRetriever (RRF)
fusion_retriever = QueryFusionRetriever(
    [vector_retriever, bm25_retriever],
    similarity_top_k=5,
    num_queries=1,           # Set > 1 jika ingin otomatis membangkitkan parafrase query
    mode="reciprocal_rerank", # Reciprocal Rank Fusion
    use_async=True
)
```

### 2. Implementasi Cross-Encoder Reranker & Sub-Question Query Engine
Tambahkan tahap penyaringan relevansi tingkat tinggi dan dekonstruksi query:

```python
from llama_index.core.postprocessor import SentenceTransformerRerank
from llama_index.core.query_engine import RetrieverQueryEngine, SubQuestionQueryEngine
from llama_index.core.tools import QueryEngineTool, ToolMetadata

# 1. Post-processor Reranker untuk menyaring noise
reranker = SentenceTransformerRerank(
    model="BAAI/bge-reranker-large",
    top_n=3  # Ambil hanya 3 chunk dengan relevansi tertinggi setelah scoring
)

# 2. Query Engine Utama dengan Reranker
base_query_engine = RetrieverQueryEngine.from_args(
    retriever=fusion_retriever,
    node_postprocessors=[reranker]
)

# 3. Setup Tools untuk SubQuestionQueryEngine
query_engine_tools = [
    QueryEngineTool(
        query_engine=base_query_engine,
        metadata=ToolMetadata(
            name="core_architecture_engine",
            description="Mesin pencarian untuk dokumentasi arsitektur sistem dan infrastruktur komputasi"
        )
    )
]

# 4. Inisialisasi SubQuestionQueryEngine untuk query kompleks
sub_question_engine = SubQuestionQueryEngine.from_defaults(
    query_engine_tools=query_engine_tools,
    use_async=True
)

# Eksekusi Query Komparatif Kompleks
complex_query = "Bagaimana integrasi vLLM mendukung efisiensi memori pada arsitektur sistem ASTRA AI?"
response = sub_question_engine.query(complex_query)

print("\n=== RESPON AKHIR SUB-QUESTION ENGINE ===")
print(response)
```

---

## ## Best Practices
1. **Pisahkan Ukuran Chunk Embedding dan Retrieval Context**: Gunakan teknik *Sentence Window* atau *Parent-Document Retriever* agar embedding dapat menangkap makna kalimat pendek yang tajam, sementara LLM menerima seluruh konteks paragraf induk.
2. **Kombinasikan RRF dengan Reranker**: Selalu ambil kandidat lebih banyak pada tahap retrieval awal (`similarity_top_k=15-20`), lalu gunakan reranker untuk memangkasnya menjadi `top_n=3-5` paling akurat sebelum prompt LLM dibentuk.
3. **Optimasi Metadata Filtering**: Tambahkan metadata terstruktur (seperti `kategori`, `tanggal_rilis`, `versi_sistem`) pada setiap dokumen agar agen dapat melakukan pra-filter sebelum pencarian vektor dimulai.
4. **Validasi Kualitas dengan Framework Ragas / TruLens**: Ukur metrik kuantitatif seperti *Faithfulness* (apakah respon bersumber murni dari konteks) dan *Context Relevancy* (apakah chunk yang ditarik relevan dengan pertanyaan).
5. **Caching Embedding**: Simpan hasil embedding vektor dalam database vektor persisten (Qdrant, Milvus, Chroma) untuk menghindari komputasi ulang embedding saat pipeline dimulai kembali.

---

## ## Referensi Tools/Repo GitHub
- **Repositori Utama:** [run-llama/llama_index](https://github.com/run-llama/llama_index)
- **Katalog Ekstensi:** [run-llama/llama-hub](https://github.com/run-llama/llama-hub)
- **Model Reranker:** BAAI/bge-reranker-large, Cohere Rerank API
- **Pustaka Python:** `pip install llama-index llama-index-retrievers-bm25 llama-index-postprocessor-sentence-transformer-rerank`
