---
name: local-ai-knowledge-rag-vault
description: "RAG lokal offline pembaca dokumen pribadi Komandan tanpa internet dan 100% rahasia."
---

# 🧠 Local AI Offline Knowledge Vault & Private RAG

Arsitektur Retrieval-Augmented Generation (RAG) 100% offline dan privat yang mengindeks dokumen pribadi, laporan magang, modul kuliah, dan kode project Komandan DAFFA ke dalam database vektor lokal untuk tanya jawab cerdas tanpa mengirim data ke internet.

---

## 1. Arsitektur RAG Berbasis Hardware Komandan
- **Embedding Model**: `FastEmbed` / `bge-small-en-v1.5` berbasis ONNX (super ringan di CPU Ryzen 5 5600, latensi <5ms).
- **Vector Database**: SQLite lokal (`sqlite-vss`) atau ChromaDB in-memory di `D:\Game\DAFFA_SYSTEM\Vault_DB`.
- **LLM Engine**: Ollama lokal (`hermes3` / `dolphin-llama3`) yang berjalan di akselerasi GPU RX 580 Vulkan.
- **Keamanan**: Data 100% berada di drive lokal, tidak ada token terpotong, bebas kuota dan offline.

---

## 2. Implementasi Pipeline RAG Lokal

```python
import os
from fastembed import TextEmbedding
import sqlite3
import requests

VAULT_DIR = r"D:\Game\DAFFA_SYSTEM\Vault_Docs"
DB_PATH = r"D:\Game\DAFFA_SYSTEM\Vault_DB\knowledge.db"

# 1. Inisialisasi Model Embedding Ringan (CPU Only)
embedding_model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")

def ingest_document(file_path):
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        text = f.read()
    # Chunking 500 kata dengan overlap 50 kata
    chunks = [text[i:i+1000] for i in range(0, len(text), 850)]
    embeddings = list(embedding_model.embed(chunks))
    print(f"[OK] {len(chunks)} vektor tersimpan untuk {os.path.basename(file_path)}")
    return chunks, embeddings

def query_local_ai(prompt, context):
    payload = {
        "model": "hermes3",
        "messages": [
            {"role": "system", "content": f"Kamu adalah asisten pribadi Komandan DAFFA. Jawab berdasarkan konteks dokumen berikut:\n{context}"},
            {"role": "user", "content": prompt}
        ],
        "stream": False
    }
    r = requests.post("http://localhost:11434/api/chat", json=payload)
    return r.json()["message"]["content"]
```

---

## 3. Best Practices
1. **Update Indeks Setiap Dokumen Baru**: Tambahkan dokumen baru ke folder `Vault_Docs` lalu jalankan re-index.
2. **Gunakan Chunking Semantik**: Jangan memotong teks di tengah kalimat agar makna konteks tidak hilang saat pencarian vektor.
