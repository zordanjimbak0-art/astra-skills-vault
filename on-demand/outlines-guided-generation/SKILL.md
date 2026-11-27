---
name: outlines-guided-generation
description: "Generasi terstruktur FSM regex dan skema JSON bebas error berbasis Outlines."
---

# 🛡️ Outlines: Generasi Terstruktur LLM Berbasis FSM, Regex, & Skema Pydantic Bebas Parsing Error

Modul keahlian tingkat lanjut untuk mengintegrasikan dan memanfaatkan pustaka **Outlines** guna memaksa (constrain) generasi teks Large Language Model (LLM) agar selalu patuh 100% pada skema data terstruktur (**JSON Schema**, **Pydantic Model**, **Regular Expression / FSM**, dan **Context-Free Grammar**), mengeliminasi kegagalan parsing JSON, format hallucination, dan kebutuhan perulangan retry secara permanen.

---

## ## Deskripsi
Metode konvensional dalam memaksa LLM menghasilkan JSON terstruktur (seperti rekayasa prompt atau validasi pasca-generasi) memiliki kelemahan fatal: LLM sering menghasilkan tanda baca tidak seimbang, trailing comma, kunci hilang, atau teks obrolan tambahan yang memicu exception `json.decoder.JSONDecodeError`.

**Outlines** menyelesaikan masalah ini pada tingkat probabilitas token decoding (**Constrained Decoding via Logits Masking**):
1. **Konversi Skema ke Finite State Machine (FSM)**: Outlines mengonversi skema Pydantic atau regex menjadi Deterministic Finite Automaton (DFA) menggunakan engine *interegular*.
2. **Pra-Kompilasi Kosakata (Vocabulary Indexing)**: Setiap token dalam vocabulary tokenizer dipetakan ke transisi state FSM yang valid.
3. **Logits Masking Dinamis**: Sebelum melakukan sampling token berikutnya, logits dari token-token yang tidak valid untuk transisi state saat ini dimask menjadi $-\infty$.
4. **Jaminan Sintaksis Deterministik**: Model secara matematis **mustahil** menghasilkan token yang melanggar aturan skema atau tata bahasa yang telah ditetapkan, dengan tetap mempertahankan distribusi probabilitas alami di antara pilihan token yang legal.

---

## ## Kapan Menggunakan
- **Sistem Pemanggilan Alat Agen AI (Autonomous Tool & Function Calling)**: Menghasilkan argumen fungsi yang dijamin valid sesuai tanda tangan fungsi Python tanpa exception.
- **Ekstraksi Informasi & Named Entity Recognition (NER)**: Mentransformasi dokumen mentah, log sistem, atau percakapan menjadi objek data Python yang terikat tipe data ketat.
- **Validasi Format Sintaksis Kaku**: Memastikan output mengikuti standar formal seperti Semantic Versioning (`v1.2.3`), IPv4/IPv6 address, nomor UUID, kode pos, atau query SQL.
- **Efisiensi Token Output**: Menghilangkan respons basa-basi (chitchat) seperti *"Berikut adalah data yang Anda minta..."*, sehingga menghemat token decoding dan waktu komputasi.

---

## ## Prosedur & Implementasi Teknis

### 1. Ekstraksi Data Terstruktur Menggunakan Outlines & Pydantic
Berikut adalah implementasi Python lengkap untuk mendefinisikan skema Pydantic kompleks dan mengarahkan model LLM lokal:

```python
import outlines
from pydantic import BaseModel, Field
from typing import List, Literal, Optional
from enum import Enum

# 1. Definisi Enum dan Model Pydantic untuk Analisis Ancaman Sistem
class SeverityLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class VulnerabilityReport(BaseModel):
    cve_id: str = Field(..., pattern=r"^CVE-\d{4}-\d{4,7}$", description="Format resmi CVE")
    target_service: str = Field(..., max_length=50)
    severity: SeverityLevel
    cvss_score: float = Field(..., ge=0.0, le=10.0)
    exploitable_remotely: bool
    affected_ports: List[int] = Field(..., max_items=5)
    mitigation_steps: List[str] = Field(..., min_items=1, max_items=3)

# 2. Muat model Hugging Face dengan backend Outlines
# Dapat menggunakan backend Transformers, llama.cpp, atau vLLM
model = outlines.models.transformers(
    "Qwen/Qwen2.5-7B-Instruct",
    device="cuda"
)

# 3. Buat generator terstruktur berdasarkan skema Pydantic
generator = outlines.generate.json(model, VulnerabilityReport)

# 4. Prompt ekstraksi teks log mentah
raw_log_incident = """
[ALERT 2026-09-14 02:15:00] Deteksi eksploitasi remote code execution pada layanan OpenSSH v8.9p1.
CVE-2024-6387 terdeteksi memicu buffer overflow pada port 22 dan port listener sekunder 2222.
Tingkat keparahan dinilai sangat tinggi dengan CVSS score 8.1.
Langkah penanganan segera: Lakukan patching sshd daemon ke versi terbaru dan batasi akses via firewall UFW.
"""

prompt = f"""
Kamu adalah analis keamanan cyber profesional. Ekstrak data kerentanan dari log berikut ke dalam struktur JSON yang valid.
Log:
{raw_log_incident}
"""

# 5. Eksekusi generasi terpandu
result: VulnerabilityReport = generator(prompt)

# Output dijamin bertipe VulnerabilityReport dan 100% valid
print("=== HASIL EKSTRAKSI TERSTRUKTUR (PYDANTIC) ===")
print(f"CVE ID        : {result.cve_id}")
print(f"Layanan       : {result.target_service}")
print(f"Severity      : {result.severity.value}")
print(f"CVSS Score    : {result.cvss_score}")
print(f"Remote Exploit: {result.exploitable_remotely}")
print(f"Ports         : {result.affected_ports}")
print(f"Mitigasi      : {result.mitigation_steps}")
```

### 2. Generasi Terpandu Menggunakan Regex FSM
Memaksa model hanya menghasilkan teks yang cocok persis dengan ekspresi reguler yang ditentukan:

```python
import outlines

# Buat model generator dengan regex ketat
# Contoh: Format lisensi software 'ASTRA-XXXX-XXXX-XXXX' di mana X adalah huruf kapital/angka
license_regex = r"ASTRA-[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}"

regex_generator = outlines.generate.regex(model, license_regex)

prompt = "Hasilkan kunci lisensi aktivasi baru untuk modul pertahanan ASTRA:"
license_key = regex_generator(prompt)

print(f"Generated Valid License Key: {license_key}")
# Contoh output yang dijamin valid: ASTRA-8K9F-2D7M-PQ11
```

### 3. Integrasi Outlines Melalui Endpoint Server vLLM
vLLM mengintegrasikan engine Outlines secara langsung ke antarmuka server OpenAI-compatible melalui parameter `guided_json` atau `guided_regex`:

```python
import requests
import json
from pydantic import BaseModel

class AgentAction(BaseModel):
    action_type: str
    target_path: str
    priority: int

# Schema JSON diekstrak langsung dari Pydantic
schema_dict = AgentAction.model_json_schema()

payload = {
    "model": "casperhansen/llama-3-8b-instruct-awq",
    "messages": [
        {"role": "system", "content": "Tentukan aksi otomatis selanjutnya untuk backup data."},
        {"role": "user", "content": "Direktori game save terdeteksi memiliki perubahan baru."}
    ],
    "temperature": 0.1,
    # Menghubungkan engine Outlines di dalam vLLM
    "guided_json": schema_dict
}

response = requests.post("http://localhost:8000/v1/chat/completions", json=payload)
data = response.json()
generated_json_str = data["choices"][0]["message"]["content"]

# Parsing dijamin selalu berhasil tanpa try-catch exception
action = AgentAction.model_validate_json(generated_json_str)
print("Parsed Valid Action Object:", action)
```

### 4. Pengujian Otomatis & Caching FSM
Skrip uji ketahanan (stress test) untuk memverifikasi reliabilitas 100% dari 100 iterasi generasi:

```python
def stress_test_guided_generation(generator, test_prompts: list):
    success_count = 0
    total = len(test_prompts)
    
    for idx, p in enumerate(test_prompts):
        try:
            res = generator(p)
            assert isinstance(res, VulnerabilityReport)
            success_count += 1
        except Exception as e:
            print(f"Kegagalan pada iterasi {idx}: {e}")
            
    success_rate = (success_count / total) * 100
    print(f"Tingkat Keberhasilan Skema Outlines: {success_rate:.2f}% ({success_count}/{total})")
    assert success_rate == 100.0, "Kegagalan integritas FSM terdeteksi!"
```

---

## ## Best Practices
1. **Pemanfaatan FSM Caching**:
   - Kompilasi skema Pydantic atau regex yang rumit menjadi FSM membutuhkan kalkulasi DFA graph pada CPU saat startup.
   - Jangan membuat objek `outlines.generate.json()` baru di dalam fungsi loop per-request; buat objek generator satu kali saat inisialisasi modul dan gunakan berulang kali.
2. **Batasi Fleksibilitas String Bebas**:
   - Jika suatu field hanya memiliki beberapa opsi, gunakan `Literal["opt1", "opt2"]` atau `Enum` daripada tipe data `str` bebas. Hal ini memperkecil state machine dan mempercepat inferensi token.
3. **Konfigurasi Boundary Numeric yang Realistis**:
   - Selalu sertakan batasan `ge` (greater than or equal) dan `le` (less than or equal) pada field numerik `int` atau `float` untuk mencegah model melompat ke deretan angka yang tidak masuk akal.
4. **Hindari Regex Bersarang Eksponensial**:
   - Jangan gunakan regex dengan *catastrophic backtracking* atau unbounded recursive grammar yang dapat menyebabkan ledakan jumlah state pada DFA compiler.

---

## ## Referensi Tools
- **Repositori Resmi:** [dottxt-ai/outlines](https://github.com/dottxt-ai/outlines)
- **FSM Regex Engine:** [danieldne/interegular](https://github.com/danieldne/interegular)
- **Framework Skema Data:** [pydantic/pydantic](https://github.com/pydantic/pydantic)
- **Integrasi Serving:** [vLLM Guided Decoding](https://docs.vllm.ai/en/latest/features/spec_decode.html)
