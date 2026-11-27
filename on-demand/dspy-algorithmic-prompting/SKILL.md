---
name: dspy-algorithmic-prompting
description: "Pemrograman prompt deklaratif dan optimasi algoritmik Stanford DSPy."
---

# 🧠 Stanford DSPy Algorithmic Prompting & Programmatic Optimization

Modul keahlian tingkat lanjut untuk menguasai paradigma pemrograman deklaratif LLM menggunakan framework **DSPy (Stanford NLP)**. Framework ini memisahkan aliran kontrol program (*program logic*) dari representasi string prompt mentah. Alih-alih melakukan *prompt engineering* manual berbasis coba-coba (trial-and-error string hacking), DSPy memperlakukan LLM sebagai lapisan komputasi yang dapat dioptimalkan secara algoritmik menggunakan **Signatures**, **Modules**, dan **Teleprompters / Optimizers**.

---

## ## Deskripsi
Dalam pengembangan aplikasi AI tradisional, perubahan kecil pada model dasar (misalnya migrasi dari GPT-4o ke Llama-3 lokal atau Claude 3.5) sering merusak format respon karena prompt teks ditulis secara statis dan rapuh (*brittle*).

DSPy merevolusi pendekatan ini dengan konsep:
1. **Signatures**: Kontrak deklaratif yang mendefinisikan apa yang harus dilakukan oleh modul komputasi (input fields -> output fields) tanpa menentukan secara kaku bagaimana kalimat prompt harus disusun.
2. **Modules**: Komponen komputasi yang dapat disusun secara modular (mirip layer di PyTorch seperti `nn.Module`), seperti `dspy.Predict`, `dspy.ChainOfThought`, dan `dspy.ReAct`.
3. **Teleprompters / Optimizers**: Algoritma kompilasi cerdas (seperti `BootstrapFewShot`, `MIPROv2`, dan `BayesianSignatureOptimizer`) yang secara otomatis mensintesis instruksi terbaik dan memilih contoh few-shot paling efektif berdasarkan metrik evaluasi kuantitatif yang ditentukan oleh developer.
4. **Model Agnostic Portability**: Program yang ditulis dalam DSPy dapat dikompilasi ulang untuk model LLM mana pun hanya dengan mengganti target LM dan menjalankan optimizer.

---

## ## Kapan Menggunakan
- **Pipeline Penalaran Multitahap (Multi-Hop Reasoning)**: Sistem yang membutuhkan dekomposisi logika kompleks di mana prompting manual menghasilkan akumulasi kesalahan berantai.
- **Migrasi Model LLM Lintas Provider**: Memindahkan beban kerja dari model proprietary cloud ke model open-source lokal tanpa harus merancang ulang seluruh template teks prompt.
- **Ekstraksi & Klasifikasi Data Berakurasi Tinggi**: Tugas di mana sistem harus mematuhi format dan logika inferensi dengan tingkat kegagalan mendekati nol.
- **Optimasi Otomatis Berbasis Data Uji**: Memiliki 20-50 contoh validasi dan ingin membiarkan algoritma menemukan formulasi prompt paling optimal secara matematis.

---

## ## Prosedur & Implementasi Kode

### 1. Definisi Signature & Module Declaratif
Rancang kontrak input-output dan bangun modul pemrosesan berbasis penalaran:

```python
import dspy

# 1. Konfigurasi Language Model
lm = dspy.LM("openai/gpt-4o-mini", api_key="YOUR_OPENAI_API_KEY")
dspy.configure(lm=lm)

# 2. Definisi Signature Menggunakan Class Sintaks
class TechnicalAnalysisSignature(dspy.Signature):
    """Menganalisis bottleneck arsitektur sistem dan menghasilkan solusi teroptimasi."""
    system_log: str = dspy.InputField(desc="Log diagnostik sistem atau metrik latensi")
    architecture_context: str = dspy.InputField(desc="Penjelasan komponen arsitektur yang aktif")
    root_cause: str = dspy.OutputField(desc="Akar penyebab utama terjadinya degradasi performa")
    remediation_steps: list[str] = dspy.OutputField(desc="Daftar langkah aksi taktis untuk perbaikan")

# 3. Pembangunan DSPy Module Modular
class SystemDiagnosticPipeline(dspy.Module):
    def __init__(self):
        super().__init__()
        # Menggunakan ChainOfThought untuk memicu penalaran bertahap sebelum menghasilkan output
        self.diagnose = dspy.ChainOfThought(TechnicalAnalysisSignature)

    def forward(self, system_log: str, architecture_context: str):
        prediction = self.diagnose(
            system_log=system_log,
            architecture_context=architecture_context
        )
        return prediction
```

### 2. Evaluasi Metrik & Kompilasi dengan Teleprompter (Optimizer)
Optimalkan modul secara algoritmik menggunakan dataset validasi:

```python
from dspy.teleprompt import BootstrapFewShot

# 1. Dataset Validasi Ringkas (Ground Truth Examples)
trainset = [
    dspy.Example(
        system_log="GPU VRAM OOM error on sequence length 8192 with batch size 16.",
        architecture_context="Standard PyTorch transformer attention without KV cache paging.",
        root_cause="Fragmentasi memori akibat alokasi KV-Cache statis kontigu.",
        remediation_steps=["Aktifkan PagedAttention via vLLM", "Gunakan chunked prefill", "Turunkan batch size ke 8"]
    ).with_inputs("system_log", "architecture_context"),
    # Tambahkan contoh lain untuk melatih optimizer...
]

# 2. Definisi Metrik Evaluasi Kualitatif / Kuantitatif
def diagnostic_metric(gold, pred, trace=None):
    # Validasi apakah akar penyebab menangkap kata kunci memori/cache dan ada rekomendasi
    has_root = len(pred.root_cause) > 10
    has_steps = isinstance(pred.remediation_steps, list) and len(pred.remediation_steps) >= 2
    return has_root and has_steps

# 3. Kompilasi Program Menggunakan Teleprompter
teleprompter = BootstrapFewShot(
    metric=diagnostic_metric,
    max_bootstrapped_demos=3,
    max_labeled_demos=3
)

# Kompilasi: DSPy akan secara mandiri mengeksplorasi few-shot terbaik
uncompiled_pipeline = SystemDiagnosticPipeline()
compiled_pipeline = teleprompter.compile(uncompiled_pipeline, trainset=trainset)

# 4. Eksekusi Program Terkompilasi
test_log = "Critical alert: Thread pool exhausted under 5000 RPS concurrent bursts."
test_ctx = "FastAPI synchronous worker setup behind Nginx reverse proxy."

result = compiled_pipeline(system_log=test_log, architecture_context=test_ctx)
print("=== HASIL PREDIKSI PROGRAM TEROPTIMASI ===")
print(f"Akar Penyebab:\n{result.root_cause}")
print(f"Langkah Remediasi:\n{result.remediation_steps}")
```

---

## ## Best Practices
1. **Docstring Signature yang Presisi**: Docstring pada class `dspy.Signature` bertindak sebagai instruksi primer model. Tulis instruksi yang padat, jelas, dan tanpa metafora berlebihan.
2. **Definisi Deskripsi Field**: Berikan argumen `desc="..."` pada setiap `dspy.InputField` dan `dspy.OutputField` agar LLM memahami semantik eksak yang diharapkan pada variabel tersebut.
3. **Desain Metrik Evaluasi yang Ketat**: Semakin deterministik dan ketat fungsi `metric`, semakin unggul kualitas few-shot examples yang disintesis oleh optimizer.
4. **Mulai dari Teleprompter Sederhana**: Mulai eksperimen dengan `BootstrapFewShot`. Jika memerlukan instruksi otomatis tingkat lanjut untuk model kompleks, naikkan ke `MIPROv2` (Multi-prompt Instruction Proposal Optimizer).
5. **Inspeksi Riwayat Prompt**: Gunakan `lm.inspect_history(n=1)` untuk melihat wujud nyata string prompt terkompilasi yang dikirimkan ke model LLM di balik layar.

---

## ## Referensi Tools/Repo GitHub
- **Repositori Utama:** [stanfordnlp/dspy](https://github.com/stanfordnlp/dspy)
- **Komunitas & Tutorial:** [Stanford NLP Group](https://dspy-docs.vercel.app/)
- **Dokumentasi Resmi:** https://dspy.ai/
- **Pustaka Python:** `pip install dspy-ai`
