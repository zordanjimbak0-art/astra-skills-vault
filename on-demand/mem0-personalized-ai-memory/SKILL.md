---
name: mem0-personalized-ai-memory
description: "Lapisan memori cerdas persisten lintas sesi Mem0."
---

# 🧠 Mem0 Intelligent Persistent Memory Layer & Personalized Knowledge Recall

Modul keahlian tingkat lanjut untuk mengintegrasikan dan mengoperasikan lapisan memori cerdas persisten **Mem0** (arsitektur memori generasi berikutnya untuk agen AI dan asisten virtual). Mem0 melampaui teknik penumpukan seluruh riwayat pesan teks mentah ke dalam *context window* dengan melakukan ekstraksi fakta secara otonom, pelacakan preferensi pengguna dinamis, resolusi konflik memori adaptif, dan penarikan semantik (*semantic recall*) instan lintas sesi percakapan.

---

## ## Deskripsi
Jika sistem memori RAG standar hanya menyimpan potongan dokumen statis, Mem0 bertindak layaknya memori kognitif manusia. Mem0 secara otomatis mendengarkan dialog, mengekstrak entitas penting, memverifikasi apakah informasi baru melengkapi, memperbarui (*update*), atau membatalkan (*delete/overwrite*) ingatan lama, dan menyimpannya ke dalam struktur hybrid (vektor semantik + graf relasi pengetahuan).

Fitur arsitektural utama:
1. **Adaptive Memory Extraction**: Menggunakan model LLM internal untuk mengekstrak fakta granular (misal: "Komandan DAFFA lebih menyukai kode Python dengan type hints ketat dan formatting black").
2. **Conflict Resolution & State Synchronization**: Jika pengguna menyatakan preferensi baru yang bertentangan dengan preferensi lama (misal: "Saya sekarang beralih dari PyTorch ke JAX"), Mem0 otomatis memperbarui entry memori terkait alih-alih menduplikasi dua preferensi yang saling bertolak belakang.
3. **Multi-Tier Identity Partitioning**: Memori dipartisi secara rapi berdasarkan hierarki `user_id` (data pengguna spesifik), `agent_id` (ingatan perilaku agen tertentu), dan `run_id` (lingkup sesi tugas tunggal).
4. **Graph + Vector Hybrid Storage**: Menggabungkan pencarian kemiripan kosinus berbasis embeddings dengan traversal graf relasional untuk melacak hubungan antar subjek dan objek secara mendalam.

---

## ## Kapan Menggunakan
- **Asisten Pribadi Jangka Panjang (Long-Term Personal AI)**: Asisten cerdas untuk Komandan DAFFA yang harus mengingat proyek yang sedang dikerjakan, gaya coding favorit, arsitektur hardware, dan preferensi lingkungan kerja.
- **Sistem Dukungan Pengguna Berkelanjutan**: Mempertahankan riwayat masalah teknis dan preferensi solusi tanpa meminta pengguna mengulangi latar belakang masalah di setiap sesi baru.
- **Agen Otonom Multi-Sesi**: Agen yang menjalankan tugas berkala (seperti health check harian atau pemindaian repositori) dan perlu mengingat pola anomali masa lalu.
- **Efisiensi Token Context Window**: Memangkas biaya dan latensi dengan hanya menyuntikkan fakta memori yang relevan daripada ribuan token riwayat obrolan masa lalu.

---

## ## Prosedur & Implementasi Kode

### 1. Inisialisasi Mem0 Client dengan Konfigurasi Vector Store
Setup memori persisten menggunakan konfigurasi lokal atau database vektor mandiri (Qdrant):

```python
from mem0 import Memory

# 1. Konfigurasi Penyimpanan Vektor & LLM Embedder
config = {
    "vector_store": {
        "provider": "qdrant",
        "config": {
            "host": "localhost",
            "port": 6333,
            "collection_name": "astra_agent_memory",
        }
    },
    "llm": {
        "provider": "openai",
        "config": {
            "model": "gpt-4o-mini",
            "temperature": 0.0
        }
    },
    "embedder": {
        "provider": "openai",
        "config": {
            "model": "text-embedding-3-small"
        }
    }
}

# 2. Inisialisasi Instance Memori
memory_client = Memory.from_config(config)
```

### 2. Ekstraksi Fakta, Penarikan Konteks, dan Injeksi Prompt
Simpan dialog, cari fakta relevan, dan kombinasikan ke dalam prompt sistem:

```python
# 1. Menambahkan Percakapan (Mem0 otomatis mengekstrak fakta kunci)
user_id = "komandan_daffa"

dialog_turn = [
    {"role": "user", "content": "Halo, saya sedang mengembangkan engine game di C++ dan butuh alokasi memori manual yang ketat."},
    {"role": "assistant", "content": "Siap Komandan, kita akan fokus pada manual memory management, smart pointers, dan RAII di C++."}
]

# Ekstraksi dan penyimpanan memori secara cerdas
memory_client.add(dialog_turn, user_id=user_id, metadata={"category": "game_dev"})

# 2. Pada Sesi Baru: Pencarian Semantik Terkait Topik Bahasan
current_query = "Bagaimana rekomendasi terbaik untuk mengelola resource GPU?"
relevant_memories = memory_client.search(query=current_query, user_id=user_id, limit=3)

# 3. Format Memori Menjadi Context Prompt
memory_context = "\n".join([f"- {mem['memory']}" for mem in relevant_memories.get("results", [])])

system_prompt = f"""Kamu adalah ASTRA AI Core Assistant untuk Komandan DAFFA.
Gunakan memori pengguna berikut untuk mempersonalisasi responmu:
[MEMORI PENGGUNA]:
{memory_context}
"""

print("=== INJEKSI SYSTEM PROMPT MEMORI ===")
print(system_prompt)

# 4. Inspeksi Seluruh Fakta Pengguna yang Tersimpan
all_memories = memory_client.get_all(user_id=user_id)
print("\n=== DAFTAR FAKTA TERAKUMULASI ===")
for item in all_memories.get("results", []):
    print(f"ID: {item['id']} | Fakta: {item['memory']}")
```

---

## ## Best Practices
1. **Pemisahan Metadata yang Ketat**: Selalu sertakan `user_id` yang konsisten dan tambahkan tag `metadata` (seperti domain proyek) untuk mencegah pencemaran data antar pengguna atau antar proyek berbeda.
2. **Pembersihan Memori Berkala**: Gunakan `memory_client.delete(memory_id)` untuk menghapus fakta usang yang tidak lagi berlaku guna menjaga basis data tetap bersih dari informasi kadaluwarsa.
3. **Penyaringan Relevansi Ambang Batas**: Evaluasi skor kemiripan sebelum menyuntikkan fakta ke dalam prompt sistem; hindari memasukkan memori yang memiliki skor relevansi di bawah 0.75.
4. **Sanitasi Kredensial & PII**: Jangan biarkan pengguna memasukkan password atau secret API key ke dalam dialog tanpa enkripsi, karena Mem0 akan mengekstraknya sebagai fakta persisten.
5. **Kombinasi dengan Short-Term Buffer**: Gunakan Mem0 untuk memori jangka panjang konseptual dan padukan dengan ringkasan buffer 3-5 pesan terakhir untuk alur percakapan instan yang mulus.

---

## ## Referensi Tools/Repo GitHub
- **Repositori Utama:** [mem0ai/mem0](https://github.com/mem0ai/mem0)
- **Vector DB Partner:** [qdrant/qdrant](https://github.com/qdrant/qdrant)
- **Dokumentasi Resmi:** https://docs.mem0.ai/
- **Pustaka Python:** `pip install mem0ai qdrant-client`
