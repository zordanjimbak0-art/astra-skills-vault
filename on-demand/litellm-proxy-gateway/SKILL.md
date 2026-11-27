---
name: litellm-proxy-gateway
description: "Gateway proxy universal LiteLLM untuk 100+ LLM APIs, load balancing."
---

# 🌐 LiteLLM Unified Proxy Gateway & Enterprise Routing

Modul keahlian tingkat lanjut untuk mengonfigurasi, mengamankan, dan mengoperasikan gateway proxy universal **LiteLLM**. Framework ini menyatukan lebih dari 100+ API penyedia model LLM (OpenAI, Anthropic Claude, Google Gemini, AWS Bedrock, Azure OpenAI, Groq, Ollama, hingga vLLM lokal) ke dalam format antarmuka standar OpenAI. Modul ini mencakup arsitektur toleransi kegagalan (*zero-downtime fallback routing*), load balancing dinamis, pembatasan anggaran token (*spend tracking & budgets*), serta caching respon via Redis.

---

## ## Deskripsi
Dalam arsitektur agentic AI skala produksi, ketergantungan pada satu penyedia API LLM tunggal adalah kerentanan arsitektural yang berisiko tinggi terhadap insiden *rate limit* (HTTP 429), lonjakan latensi (*latency spike*), atau *downtime* penyedia layanan (HTTP 500/503).

LiteLLM mengatasi tantangan ini melalui:
1. **Unified Interface Standard**: Mengubah format permintaan dan respon ratusan LLM ke format standar `chat/completions` yang kompatibel dengan seluruh library OpenAI.
2. **Dynamic Fallback Cascading**: Jika panggilan ke model utama (misal: Claude 3.5 Sonnet) mengalami kegagalan atau timeout, LiteLLM secara transparan mengalihkan permintaan ke model cadangan (misal: GPT-4o atau DeepSeek API) tanpa menyebabkan exception pada aplikasi pemanggil.
3. **Smart Load Balancing**: Mendistribusikan lalu lintas permintaan secara merata atau berbasis pembobotan latensi lintas beberapa kunci API (API keys) atau region cloud berbeda.
4. **Virtual Keys & Granular Cost Governance**: Menerbitkan virtual API key untuk setiap agen, tim, atau sub-sistem dengan kuota pengeluaran maksimum (misal: `$10/hari`) dan batas kecepatan RPM (Requests Per Minute) serta TPM (Tokens Per Minute).
5. **High-Performance Semantic & Exact Caching**: Menyimpan respon inferensi di Redis untuk menghilangkan biaya dan waktu tunggu pada prompt yang berulang.

---

## ## Kapan Menggunakan
- **Arsitektur Zero-Downtime Agentic System**: Menjamin alur kerja agen otonom tetap berjalan tanpa terhenti saat satu provider LLM mengalami gangguan operasional.
- **Konsolidasi Infrastruktur AI Multi-Provider**: Menghindari impor lusinan SDK berbeda di codebase dengan cukup menggunakan satu endpoint proxy sentral.
- **Tata Kelola Biaya & Anggaran (FinOps AI)**: Membatasi pengeluaran token pada pengujian otomatis atau mencegah tagihan membengkak akibat loop agen yang tidak terkendali.
- **Hybrid Cloud & Local Fallback**: Mengarahkan beban kerja berat ke cloud LLM dan otomatis beralih ke server vLLM/Ollama lokal saat koneksi internet terputus.

---

## ## Prosedur & Implementasi Kode

### 1. Konfigurasi Gateway Proxy (`config.yaml`)
Rancang file konfigurasi declarative proxy dengan dukungan load balancing dan fallback:

```yaml
model_list:
  # Model Primer: Anthropic Claude Sonnet
  - model_name: production-reasoning-model
    litellm_params:
      model: anthropic/claude-3-5-sonnet-20241022
      api_key: "os.environ/ANTHROPIC_API_KEY"
      rpm: 1000

  # Model Sekunder: OpenAI GPT-4o (Fallback 1)
  - model_name: production-reasoning-model
    litellm_params:
      model: openai/gpt-4o
      api_key: "os.environ/OPENAI_API_KEY"
      rpm: 2000

  # Model Tersier Cepat: Groq Llama 3.3 70B (Fallback 2)
  - model_name: production-reasoning-model
    litellm_params:
      model: groq/llama-3.3-70b-versatile
      api_key: "os.environ/GROQ_API_KEY"

router_settings:
  routing_strategy: "latency-based-routing" # Routing dinamis ke endpoint tercepat
  redis_host: "localhost"
  redis_port: 6379
  timeout: 15.0 # Timeout dalam detik sebelum fallback terpicu

general_settings:
  master_key: "sk-astra-master-admin-token"
  database_url: "postgresql://user:pass@localhost:5432/litellm_db" # Tracking spend & user keys
```

### 2. Implementasi Terprogram via Python SDK Router
Gunakan class `Router` bawaan LiteLLM langsung di dalam kode aplikasi tanpa server terpisah:

```python
import os
from litellm import Router

# Inisialisasi daftar model dengan mekanisme fallback otomatis
model_list = [
    {
        "model_name": "smart-agent-core",
        "litellm_params": {
            "model": "anthropic/claude-3-5-sonnet-20241022",
            "api_key": os.getenv("ANTHROPIC_API_KEY"),
        },
    },
    {
        "model_name": "smart-agent-core",
        "litellm_params": {
            "model": "gpt-4o",
            "api_key": os.getenv("OPENAI_API_KEY"),
        },
    },
    {
        "model_name": "smart-agent-core",
        "litellm_params": {
            "model": "ollama/llama3.1:8b",
            "api_base": "http://localhost:11434",
        },
    },
]

# Konfigurasi Fallback Cascade
fallbacks = [{"smart-agent-core": ["gpt-4o", "ollama/llama3.1:8b"]}]

router = Router(
    model_list=model_list,
    fallbacks=fallbacks,
    num_retries=2,
    timeout=10.0
)

# Eksekusi Panggilan AI dengan Perlindungan Penuh
response = router.completion(
    model="smart-agent-core",
    messages=[
        {"role": "system", "content": "Kamu adalah sistem orkestrator yang tangguh."},
        {"role": "user", "content": "Verifikasi integritas pipeline pemrosesan data."}
    ],
    temperature=0.2
)

print(f"Respon Diterima dari Model: {response.model}")
print(response.choices[0].message.content)
```

---

## ## Best Practices
1. **Tetapkan Strict Timeout**: Jangan biarkan request menunggu lebih dari 10-15 detik pada model cloud primer. Setel parameter `timeout` agar router segera beralih ke fallback sebelum agen mengalami freeze.
2. **Hierarki Model Tiering Berbasis Biaya**: Gunakan model ultra-cepat dan murah (seperti GPT-4o-mini atau Groq) untuk routing dan klasifikasi sederhana, lalu arahkan tugas penalaran mendalam ke model frontier.
3. **Amankan Master Key Proxy**: Selalu gunakan environment variable untuk menyimpan API keys asli, dan hanya distribusikan virtual API keys yang memiliki batas kuota (`max_budget`) kepada agen atau pengguna akhir.
4. **Gunakan Redis Caching**: Aktifkan Redis exact caching untuk query yang sering diajukan berulang kali (seperti pengecekan status sistem) untuk menghemat biaya token hingga 40%.
5. **Audit Log & Callback**: Manfaatkan callback integrasi LiteLLM ke platform observabilitas seperti Langfuse, OpenLLMetry, atau Prometheus untuk memantau metrik latensi dan pengeluaran token secara real-time.

---

## ## Referensi Tools/Repo GitHub
- **Repositori Utama:** [BerriAI/litellm](https://github.com/BerriAI/litellm)
- **Container Registry:** `ghcr.io/berriai/litellm:main-latest`
- **Dokumentasi Resmi:** https://docs.litellm.ai/
- **Pustaka Python:** `pip install litellm "litellm[proxy]"`
