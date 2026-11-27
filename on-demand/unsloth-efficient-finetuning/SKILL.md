---
name: unsloth-efficient-finetuning
description: "Fine-tuning LLM ultra-cepat 5x lebih hemat VRAM dengan Unsloth."
---

# 🦥 Unsloth Efficient LLM Fine-Tuning & Quantized Model Export

Modul keahlian tingkat lanjut untuk melakukan fine-tuning Large Language Models (LLM) secara ultra-cepat dan hemat konsumsi memori GPU menggunakan framework **Unsloth**. Modul ini mencakup pemanfaatan kernel OpenAI Triton yang ditulis ulang secara manual untuk mempercepat backward pass dan attention, teknik **QLoRA (4-bit)** / **LoRA (16-bit)**, optimasi hyperparameter, pencegahan catastrophic forgetting, serta ekspor model hasil training langsung ke format GGUF untuk deployment lokal di Ollama dan vLLM.

---

## ## Deskripsi
Unsloth adalah framework akselerasi open-source terkemuka yang menyelesaikan inefisiensi komputasi pada library PyTorch dan HuggingFace Transformers standar. Dengan menulis ulang kalkulasi Cross Entropy Loss, RoPE (Rotary Positional Embedding), RMSNorm, dan MLP activations langsung dalam kernel Triton, Unsloth mampu mempercepat proses training 2x hingga 5x lebih cepat dan memangkas penggunaan VRAM hingga 70%-80% tanpa penurunan akurasi matematis (0% loss degradation).

Fitur arsitektural utama:
1. **Manual Triton GPU Kernels**: Menggantikan layer autograd standar dengan kernel teroptimasi tingkat hardware, mengeliminasi bottleneck memori dan overhead alokasi tensor sementara.
2. **Native 4-bit QLoRA & 16-bit LoRA**: Mendukung pelatihan model fondasi besar (seperti Llama 3/3.1/3.2, Qwen 2.5, Gemma 2, Mistral) pada GPU berkapasitas VRAM terbatas (bahkan dapat berjalan pada GPU 8GB-16GB VRAM seperti RTX 3060/4060 atau Google Colab T4).
3. **Seamless TRL (Transformer Reinforcement Learning) Integration**: Beroperasi secara harmonis di atas `SFTTrainer`, `DPOTrainer`, dan `ORPOTrainer`.
4. **Direct Quantized Export Engine**: Mengonversi adapter LoRA yang telah digabung (*merged*) langsung ke format kuantisasi GGUF (`q4_k_m`, `q5_k_m`, `q8_0`, dll.) atau 16-bit Float untuk disajikan via llama.cpp, Ollama, atau vLLM.

---

## ## Kapan Menggunakan
- **Adaptasi Domain Spesifik**: Menyesuaikan model fondasi agar menguasai sintaks bahasa khusus, logika game engine, format data privat Komandan DAFFA, atau istilah internal organisasi.
- **Resource-Constrained Fine-Tuning**: Melakukan pelatihan model LLM berukuran 7B, 8B, hingga 14B pada single consumer GPU tanpa memerlukan cluster A100/H100 yang mahal.
- **Iterasi Cepat Model Kustom**: Siklus eksperimen prompt tuning ke fine-tuning bobot model yang membutuhkan waktu training di bawah 1 jam.
- **Penerbitan Model Ringan Siap Pakai**: Menghasilkan file model berformat `.gguf` yang siap dijalankan secara native di laptop atau edge device menggunakan Ollama.

---

## ## Prosedur & Implementasi Kode

### 1. Inisialisasi Model & Konfigurasi LoRA Adapters
Muat model dengan arsitektur 4-bit teroptimasi Unsloth dan pasang adapter parameter-efficient:

```python
import torch
from unsloth import FastLanguageModel
from datasets import Dataset
from trl import SFTTrainer
from transformers import TrainingArguments

# 1. Konfigurasi Parameter Dasar
max_seq_length = 2048
dtype = None # Auto-detect (Float16 untuk GPU Turing/Ampere, Bfloat16 untuk Ampere/Ada/Hopper)
load_in_4bit = True # Aktifkan 4-bit QLoRA untuk efisiensi VRAM maksimal

# 2. Muat Model Fondasi Teroptimasi
model, tokenizer = FastLanguageModel.from_pretrained(
    model_name="unsloth/Meta-Llama-3.1-8B-Instruct",
    max_seq_length=max_seq_length,
    dtype=dtype,
    load_in_4bit=load_in_4bit,
)

# 3. Konfigurasi LoRA Adapter pada Seluruh Modul Linear Kunci
model = FastLanguageModel.get_peft_model(
    model,
    r=16,                         # LoRA Rank (16 atau 32 optimal untuk sebagian besar tugas)
    target_modules=[
        "q_proj", "k_proj", "v_proj", "o_proj",
        "gate_proj", "up_proj", "down_proj",
    ],
    lora_alpha=32,                # Biasanya 2 * r
    lora_dropout=0,               # Unsloth merekomendasikan 0 untuk optimasi kernel maksimal
    bias="none",
    use_gradient_checkpointing="unsloth", # Gradient checkpointing hemat memori bawaan Unsloth
    random_state=3407,
)
```

### 2. Pelatihan Dataset & Ekspor ke Format GGUF/Ollama
Format data percakapan, jalankan `SFTTrainer`, dan simpan model terkuantisasi:

```python
# 1. Format Template Percakapan (Contoh dataset instruksi singkat)
instruction_template = """<|begin_of_text|><|start_header_id|>system<|end_header_id|>
{system_prompt}<|eot_id|><|start_header_id|>user<|end_header_id|>
{instruction}<|eot_id|><|start_header_id|>assistant<|end_header_id|>
{response}<|eot_id|>"""

# Contoh dataset dummy untuk domain game automation
raw_data = {
    "system_prompt": ["Kamu adalah asisten otomasi sistem ASTRA AI."],
    "instruction": ["Bagaimana cara mengoptimalkan alokasi VRAM pada GPU consumer?"],
    "response": ["Gunakan arsitektur QLoRA 4-bit dengan kernel Triton dan PagedAttention."]
}
dataset = Dataset.from_dict(raw_data)

def format_prompts(examples):
    texts = []
    for sys, inst, resp in zip(examples["system_prompt"], examples["instruction"], examples["response"]):
        text = instruction_template.format(system_prompt=sys, instruction=inst, response=resp)
        texts.append(text)
    return {"text": texts}

formatted_dataset = dataset.map(format_prompts, batched=True)

# 2. Inisialisasi SFTTrainer
trainer = SFTTrainer(
    model=model,
    tokenizer=tokenizer,
    train_dataset=formatted_dataset,
    dataset_text_field="text",
    max_seq_length=max_seq_length,
    dataset_num_proc=2,
    packing=False, # Set True untuk dataset besar guna mempercepat throughput
    args=TrainingArguments(
        per_device_train_batch_size=2,
        gradient_accumulation_steps=4,
        warmup_steps=5,
        max_steps=60,
        learning_rate=2e-4,
        fp16=not torch.cuda.is_bf16_supported(),
        bf16=torch.cuda.is_bf16_supported(),
        logging_steps=1,
        optim="adamw_8bit",
        weight_decay=0.01,
        lr_scheduler_type="linear",
        seed=3407,
        output_dir="outputs_unsloth",
    ),
)

trainer_stats = trainer.train()

# 3. Ekspor Langsung ke Format GGUF untuk Ollama
# Menyimpan model dengan kuantisasi Q4_K_M (keseimbangan sempurna ukuran & akurasi)
model.save_pretrained_gguf(
    "llama3_astra_custom_model",
    tokenizer,
    quantization_method="q4_k_m"
)
```

---

## ## Best Practices
1. **Target Modules Komprehensif**: Selalu pasang LoRA pada seluruh 7 modul proyeksi (`q_proj`, `k_proj`, `v_proj`, `o_proj`, `gate_proj`, `up_proj`, `down_proj`). Menargetkan hanya attention module (`q, v`) akan menurunkan kemampuan adaptasi nalar model.
2. **Gunakan AdamW 8-bit**: Pilihan `optim="adamw_8bit"` menghemat gigabyte VRAM pada optimizer states tanpa memengaruhi stabilitas konvergensi bobot.
3. **Pembersihan Cache VRAM**: Selalu panggil `torch.cuda.empty_cache()` sebelum dan sesudah training untuk mencegah fragmentasi alokator PyTorch.
4. **Cegah Overfitting pada Data Kecil**: Jika melatih pada dataset kurang dari 1.000 sampel, gunakan nilai learning rate rendah (antara `1e-4` hingga `2e-4`) dan batasi epoch pelatihan ke 1-3 epoch.
5. **Kesesuaian Format Chat Template**: Pastikan template tokenizer (misal ChatML, Llama-3, atau Alpaca) konsisten persis antara tahap training dan tahap inferensi produksi.

---

## ## Referensi Tools/Repo GitHub
- **Repositori Utama:** [unslothai/unsloth](https://github.com/unslothai/unsloth)
- **Komponen Pendukung:** [huggingface/trl](https://github.com/huggingface/trl), [ggerganov/llama.cpp](https://github.com/ggerganov/llama.cpp)
- **Dokumentasi Resmi:** https://docs.unsloth.ai/
- **Pustaka Python:** `pip install unsloth "xformers<0.0.28" trl peft accelerate bitsandbytes`
