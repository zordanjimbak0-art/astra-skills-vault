---
name: instructor-structured-outputs
description: "Ekstraksi data terstruktur JSON/Pydantic dari model LLM."
---

# 🛡️ Instructor Structured Outputs & Type-Safe Pydantic Extraction

Modul keahlian tingkat lanjut untuk menguasai ekstraksi data terstruktur dan penegakan skema tipe data yang aman (*type-safe*) dari Large Language Models menggunakan library **Instructor**. Modul ini memanfaatkan integrasi ketat dengan **Pydantic V2**, kemampuan Function Calling / Tool Calling, serta mekanisme koreksi mandiri otomatis (*automatic self-healing retries*) di mana pesan kegagalan validator Pydantic dikirim kembali ke LLM untuk diperbaiki secara instan, lengkap dengan dukungan *partial streaming* untuk antarmuka pengguna interaktif.

---

## ## Deskripsi
Meskipun model LLM modern semakin cerdas, mengandalkan prompt teks mentah untuk menghasilkan format JSON yang valid sering menghasilkan respon cacat (seperti koma hilang, tipe data integer berubah menjadi string, atau field yang hilang). Upaya parsing JSON manual kerap memicu `JSONDecodeError` atau `ValidationError` pada runtime aplikasi.

Instructor memecahkan tantangan ini dengan pendekatan:
1. **Pydantic-First Schema Validation**: Setiap skema output didefinisikan sebagai class Pydantic dengan batasan tipe data eksplisit, batas numerik, ekspresi reguler (regex), dan validator kustom.
2. **Automatic Self-Correction Loops (`max_retries`)**: Jika LLM menghasilkan payload yang melanggar aturan validasi Pydantic (misalnya nilai usia bernilai negatif atau format email salah), Instructor secara otomatis menangkap pesan error validasi tersebut dan mengirimkannya kembali ke LLM bersama instruksi koreksi hingga data lolos validasi.
3. **Multi-Provider Client Patching**: Bekerja mulus dengan berbagai model melalui antarmuka universal (OpenAI, Anthropic Claude, Groq, Mistral, Ollama, Google Gemini).
4. **Partial Streaming (`Iterable` & `Partial`)**: Memungkinkan ekstraksi objek parsial secara real-time saat token sedang di-stream dari server LLM, memungkinkan pembaruan antarmuka tabel atau form UI tanpa menunggu respon selesai 100%.

---

## ## Kapan Menggunakan
- **Ingestion & Transformasi Data Tidak Terstruktur**: Mengekstrak data faktual dari laporan PDF teknis, resume pelamar, tagihan invoice, atau log percakapan menjadi baris tabel database relasional.
- **Validasi Parameter Aksi Agen AI**: Menjamin bahwa argumen fungsi yang dipanggil oleh agen AI otonom sepenuhnya valid dan aman sebelum dieksekusi oleh tools backend.
- **Sistem Penilaian & Audit Otomatis**: Menghasilkan skor evaluasi numerik dengan justifikasi logis yang wajib mematuhi rubrik penilaian yang ditentukan.
- **Streaming UI Komponen Dinamis**: Menampilkan entitas terstruktur satu per satu ke layar dashboard pengguna secara real-time.

---

## ## Prosedur & Implementasi Kode

### 1. Definisi Skema Pydantic dengan Validator Kustom
Rancang model data yang ketat dengan aturan integritas bisnis:

```python
from typing import List, Optional
from pydantic import BaseModel, Field, field_validator
import instructor
from openai import OpenAI

# 1. Definisikan Skema Data Terstruktur dengan Batasan Ketat
class HardwareComponent(BaseModel):
    name: str = Field(description="Nama komponen perangkat keras, misal: RTX 4090 atau Ryzen 9")
    category: str = Field(description="Kategori perangkat keras: GPU, CPU, RAM, atau Storage")
    vram_or_memory_gb: Optional[int] = Field(None, description="Kapasitas memori atau VRAM dalam satuan GB")
    tdp_watt: int = Field(gt=0, description="Daya konsumsi daya (TDP) dalam Watt, wajib bernilai positif")

    @field_validator("category")
    @classmethod
    def validate_category(cls, value: str) -> str:
        allowed = ["GPU", "CPU", "RAM", "Storage"]
        if value.upper() not in [cat.upper() for cat in allowed]:
            raise ValueError(f"Kategori '{value}' tidak valid. Pilihan wajib berupa: {allowed}")
        return value.upper()

class SystemBenchmarkReport(BaseModel):
    benchmark_title: str = Field(description="Judul ringkas evaluasi benchmark sistem")
    components: List[HardwareComponent] = Field(description="Daftar komponen perangkat keras yang dianalisis")
    is_ready_for_heavy_agent_inference: bool = Field(description="Apakah sistem siap untuk beban inferensi multi-agen?")
    recommendations: List[str] = Field(min_length=1, description="Minimal satu rekomendasi teknis optimasi")
```

### 2. Patching Client & Ekstraksi dengan Automatic Self-Correction
Bungkus client OpenAI standar dengan Instructor dan lakukan ekstraksi dengan toleransi retry otomatis:

```python
# 1. Patching client menggunakan Instructor
client = instructor.from_openai(OpenAI(api_key="YOUR_OPENAI_API_KEY"))

# Teks tidak terstruktur yang akan diekstrak
unstructured_spec_text = """
Hasil pengujian laboratorium: Rig pengujian Komandan DAFFA dilengkapi dengan AMD Ryzen 9 7950X (TDP 170W)
dan kartu grafis Nvidia GeForce RTX 4090 dengan memori GDDR6X 24GB serta konsumsi daya 450W.
Sistem menunjukkan stabilitas tinggi pada komputasi FP8 vLLM dan siap melayani 100 paralel request.
Disarankan menambahkan pendingin AIO 360mm untuk menjaga kestabilan temperatur clock boost.
"""

# 2. Ekstraksi Langsung ke Objek Pydantic dengan Mekanisme Auto-Retry
report: SystemBenchmarkReport = client.chat.completions.create(
    model="gpt-4o-mini",
    response_model=SystemBenchmarkReport,
    max_retries=3,  # Jika LLM menghasilkan schema salah, otomatis diperbaiki hingga 3 kali
    messages=[
        {
            "role": "system",
            "content": "Kamu adalah analis data teknis perangkat keras sistem komputasi ASTRA AI."
        },
        {
            "role": "user",
            "content": unstructured_spec_text
        }
    ]
)

# 3. Akses Data Terstruktur Secara Aman (Type-Safe)
print(f"Judul Laporan: {report.benchmark_title}")
print(f"Siap untuk Multi-Agen: {report.is_ready_for_heavy_agent_inference}")
print("\nDaftar Komponen Terverifikasi:")
for comp in report.components:
    print(f"- {comp.name} [{comp.category}] | Memori: {comp.vram_or_memory_gb}GB | TDP: {comp.tdp_watt}W")

print(f"\nRekomendasi: {report.recommendations[0]}")
```

---

## ## Best Practices
1. **Sertakan Deskripsi Field yang Informatif**: Setiap argument `Field(description="...")` berfungsi sebagai prompt pemandu bagi LLM. Semakin detail penjelasan konteks field, semakin kecil probabilitas model salah menginterpretasikan makna data.
2. **Tulis Pesan Error Validator yang Solutif**: Saat menggunakan `@field_validator`, tulis pesan exception yang menjelaskan dengan jelas apa kesalahan dan opsi nilai yang diterima. Pesan error ini akan langsung dibaca oleh LLM pada siklus retry berikutnya.
3. **Pilih Mode yang Tepat Sesuai Provider**: Instructor mendukung berbagai mode seperti `Mode.TOOLS`, `Mode.JSON`, dan `Mode.MD_JSON`. Gunakan `Mode.TOOLS` sebagai opsi utama untuk model berbasis Function Calling (seperti GPT-4o dan Claude), atau `Mode.JSON` untuk model lokal open-source.
4. **Hindari Schema Terlalu Dalam (Deeply Nested)**: Usahakan kedalaman hierarki Pydantic maksimal 2-3 level untuk mencegah degradasi performa penalaran LLM pada struktur pohon yang terlalu kompleks.
5. **Gunakan Streaming Iterable untuk Batch Data Besar**: Jika mengekstrak ratusan item (misalnya daftar nama entitas), gunakan tipe respon `Iterable[ItemClass]` agar data dapat diproses satu per satu secara asinkron tanpa harus menunggu seluruh list selesai digenerasi.

---

## ## Referensi Tools/Repo GitHub
- **Repositori Utama:** [jxnl/instructor](https://github.com/jxnl/instructor)
- **Komponen Validasi:** [pydantic/pydantic](https://github.com/pydantic/pydantic)
- **Dokumentasi Resmi:** https://python.useinstructor.com/
- **Pustaka Python:** `pip install instructor pydantic openai`
