---
name: chathistory-token-pruning
description: "Kompresi konteks riwayat percakapan LLM, mitigasi Lost-in-the-Middle."
---

# Chat History Token Pruning, Context Compression & LLMLingua

Keahlian tingkat lanjut untuk memangkas konsumsi token percakapan multi-turn hingga 80%, mengeliminasi fenomena *Lost-in-the-Middle*, serta mempercepat *Time-to-First-Token* (TTFT) menggunakan algoritma kompresi semantik berbasis perplexity (LLMLingua-2 & LongLLMLingua).

## Deskripsi
Ketika sesi percakapan LLM bertambah panjang, akumulasi token riwayat dialog menimbulkan tiga masalah kritis: pembengkakan biaya API, peningkatan drastis latensi generasi, dan penurunan akurasi penalaran akibat fenomena **Lost-in-the-Middle** (model cenderung mengabaikan informasi yang terletak di tengah-tengah rentang konteks panjang). Pendekatan *token pruning* cerdas menggunakan model bahasa pemeringkat ringan (SLM) untuk mengukur entropi informasi dan *perplexity* setiap token. Token redundan, konjungsi berlebih, atau basa-basi dipangkas, sementara entitas krusial, angka, fakta logika, dan token instruksi esensial dipertahankan seutuhnya.

## Kapan Menggunakan
- Percakapan asisten virtual multi-turn yang berlangsung berjam-jam tanpa ingin kehilangan ingatan konteks penting.
- Pipeline RAG dengan puluhan kutipan dokumen panjang yang perlu dipadatkan sebelum disalurkan ke model penalaran.
- Aplikasi berbasis token-pricing (seperti Claude Opus atau GPT-4o) untuk memotong tagihan hingga 50-70%.
- Menata ulang konteks dialog agar fakta krusial berada di posisi *primacy* (awal) dan *recency* (akhir) konteks window.

## Prosedur & Implementasi Kode

### 1. Instalasi LLMLingua
```bash
pip install llmlingua torch transformers
```

### 2. Implementasi Kompresi Konteks Menggunakan LLMLingua-2
LLMLingua-2 menggunakan arsitektur *token classification* yang jauh lebih cepat (3-6x lipat) dibandingkan generasi pertama:
```python
from llmlingua import PromptCompressor
from typing import List, Dict

# Inisialisasi kompresor berbasis LLMLingua-2
# Model ringan ini berjalan cepat di CPU atau GPU VRAM rendah
compressor = PromptCompressor(
    model_name="microsoft/llmlingua-2-xlm-roberta-large-meeting",
    use_llmlingua2=True,
    device_map="cuda" # atau "cpu"
)

def compress_chat_history(messages: List[Dict[str, str]], target_rate: float = 0.5) -> List[Dict[str, str]]:
    """
    Memangkas riwayat percakapan dengan mempertahankan pesan sistem dan pesan pengguna terakhir.
    Pesan-pesan tengah yang panjang dikompresi secara semantik.
    """
    if len(messages) <= 2:
        return messages

    system_msg = messages[0] if messages[0]["role"] == "system" else None
    latest_msg = messages[-1]
    middle_messages = messages[1:-1] if system_msg else messages[:-1]

    # Gabungkan riwayat tengah menjadi satu transkrip teks
    middle_text_block = "\n".join([
        f"{m['role'].upper()}: {m['content']}" 
        for m in middle_messages
    ])

    # Eksekusi kompresi semantik berbasis token pruning
    compression_result = compressor.compress_prompt(
        middle_text_block,
        rate=target_rate,
        force_reserve_digit=True,          # Lindungi data angka/numerik
        drop_consecutive=True,
        chunk_end_tokens=['\n', '.', '?']
    )

    compressed_middle_text = compression_result["compressed_prompt"]
    saved_tokens = compression_result["origin_tokens"] - compression_result["compressed_tokens"]
    
    print(f"[LLMLingua] Token Asal: {compression_result['origin_tokens']} -> "
          f"Token Baru: {compression_result['compressed_tokens']} "
          f"(Hemat: {saved_tokens} tokens / {compression_result['ratio']})")

    # Bentuk kembali daftar pesan yang teroptimasi
    reconstructed_messages = []
    if system_msg:
        reconstructed_messages.append(system_msg)

    # Masukkan riwayat yang dipangkas sebagai ringkasan kontekstual
    reconstructed_messages.append({
        "role": "system",
        "content": f"[Riwayat Percakapan Terkompresi]:\n{compressed_middle_text}"
    })
    
    # Pesan terakhir tetap 100% utuh demi integritas intent pengguna
    reconstructed_messages.append(latest_msg)
    
    return reconstructed_messages

# Contoh Penggunaan:
raw_messages = [
    {"role": "system", "content": "Anda adalah asisten AI teknis internal Astra."},
    {"role": "user", "content": "Tolong jelaskan langkah konfigurasi Nginx reverse proxy untuk upstream port 8080 dengan websocket support."},
    {"role": "assistant", "content": "Tentu! Pertama, buka /etc/nginx/nginx.conf. Tambahkan proxy_pass http://localhost:8080, lalu set proxy_http_version 1.1, dan pastikan header Upgrade serta Connection diatur ke $http_upgrade."},
    {"role": "user", "content": "Sekarang bagaimana cara menambahkan limit request rate 10 req/s pada konfigurasi tadi?"}
]

optimized_messages = compress_chat_history(raw_messages, target_rate=0.4)
```

### 3. Mitigasi Lost-in-the-Middle (Struktur Posisi Konteks)
Saat merangkai prompt final untuk LLM:
1. **Posisi Awal (0% - 20%):** Taruh System Prompt inti, instruksi format, dan persona.
2. **Posisi Tengah (20% - 80%):** Taruh referensi dokumen latar belakang atau riwayat terkompresi.
3. **Posisi Akhir (80% - 100%):** Taruh pertanyaan pengguna saat ini, batasan kritis (*critical constraints*), dan perintah *Chain-of-Thought*.

## Best Practices
- **Proteksi Struktur Token Krusial:** Selalu aktifkan `force_reserve_digit=True` saat mengompresi agar parameter port, tanggal, UUID, atau angka finansial tidak terpotong secara keliru.
- **Isolasi Turn Terkini (*Recency Invariance*):** Jangan pernah mengompresi pesan pengguna yang paling baru (*latest user prompt*). Kualitas pemahaman niat utama bergantung pada keutuhan kata-kata asli pengguna.
- **Kombinasi dengan Rolling Summary Buffer:** Untuk obrolan yang melebihi puluhan ribu token, gabungkan LLMLingua dengan mekanisme rolling summarization (meringkas 10 turn sebelumnya ke dalam satu paragraf pendek).
- **Benchmarking Rasio Kompresi:** Rasio kompresi 0.4 - 0.5 (mempertahankan 40-50% token) terbukti aman tanpa mengurangi skor akurasi pemecahan masalah pada pengujian benchmark GSM8K/MMLU.

## Referensi Tools/Repo GitHub
- Repository: [microsoft/LLMLingua](https://github.com/microsoft/LLMLingua) - Prompt compression for efficient LLM inference
- Repository: [microsoft/LongLLMLingua](https://github.com/microsoft/LongLLMLingua) - Mitigate lost-in-the-middle in long contexts
- Paper: *LLMLingua-2: Data Distillation for Efficient and Faithful Task-Agnostic Prompt Compression*
