---
name: axolotl-llm-trainer
description: "Pelatihan model LLM berbasis konfigurasi YAML Axolotl."
---

# Axolotl LLM Training & Multi-GPU Distributed Engine

Keahlian tingkat lanjut untuk orkestrasi pelatihan dan fine-tuning model LLM open-source (LLaMA-3, Qwen 2.5, Mistral, DeepSeek) menggunakan framework deklaratif Axolotl, akselerasi FlashAttention-2, optimasi memori DeepSpeed ZeRO-2/3, FSDP, serta teknik *sample packing*.

## Deskripsi
Axolotl adalah standar industri *open-source* untuk fine-tuning model bahasa skala besar (LLM). Dengan pendekatan *YAML-driven configuration*, Axolotl mengabstraksi kompleksitas PyTorch, Hugging Face Transformers, PEFT, dan Deepspeed. Fitur unggulannya meliputi *Multipack / Sample Packing* yang memadatkan beberapa contoh data ke dalam satu sequence length tanpa padding sia-sia (meningkatkan efisiensi komputasi hingga 200-500%), integrasi native FlashAttention-2, serta dukungan LoRA, QLoRA (4-bit bitsandbytes), dan Full Parameter Training.

## Kapan Menggunakan
- Menyesuaikan model LLM dasar (*base/instruct*) dengan dataset instruksi domain spesifik (medis, hukum, keamanan, coding).
- Pelatihan terdistribusi pada satu atau beberapa node GPU (single-GPU RTX 3090/4090, multi-GPU A100/H100 SXM).
- Memerlukan kontrol ketat terhadap format tokenisasi percakapan (*ChatML, Alpaca, ShareGPT, Llama-3 formatting*).
- Menghindari pemborosan memori dan waktu komputasi akibat token `<pad>` pada batch training konvensional.

## Prosedur & Implementasi Kode

### 1. Instalasi Ekosistem Axolotl
```bash
git clone https://github.com/axolotl-ai-cloud/axolotl
cd axolotl
pip install packaging ninja torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
pip install -e .[flash-attn,deepspeed]
```

### 2. File Konfigurasi Pelatihan YAML Komprehensif (`config.yaml`)
Berikut konfigurasi standar QLoRA untuk model LLaMA-3 / Qwen-2.5:
```yaml
base_model: meta-llama/Meta-Llama-3.1-8B-Instruct
model_type: LlamaForCausalLM
tokenizer_type: AutoTokenizer

load_in_8bit: false
load_in_4bit: true
strict: false

datasets:
  - path: ./dataset_instruksi.jsonl
    type: sharegpt
    conversation: llama3

dataset_prepared_path: ./last_run_prepared
val_set_size: 0.05
output_dir: ./lora-llama3-1-output

sequence_len: 4096
sample_packing: true
pad_to_sequence_len: true

adapter: qlora
lora_r: 32
lora_alpha: 64
lora_dropout: 0.05
lora_target_linear: true
lora_target_modules:
  - q_proj
  - k_proj
  - v_proj
  - o_proj
  - gate_proj
  - up_proj
  - down_proj

gradient_accumulation_steps: 4
micro_batch_size: 2
num_epochs: 3
optimizer: paged_adamw_8bit
lr_scheduler: cosine
learning_rate: 0.0002

bf16: auto
fp16: false
tf32: true

gradient_checkpointing: true
gradient_checkpointing_kwargs:
  use_reentrant: false
early_stopping_patience: 3

flash_attention: true
warmup_ratio: 0.05
evals_per_epoch: 2
saves_per_epoch: 1
weight_decay: 0.01

deepspeed: deepspeed_configs/zero2.json
```

### 3. Validasi Dataset dan Peluncuran Eksekusi
```bash
# Tahap 1: Verifikasi dan preprocessing dataset dengan sample packing
CUDA_VISIBLE_DEVICES=0,1 accelerate launch -m axolotl.cli.preprocess config.yaml

# Tahap 2: Menjalankan Distributed Training
CUDA_VISIBLE_DEVICES=0,1 accelerate launch -m axolotl.cli.train config.yaml
```

### 4. Merge LoRA Adapter ke Base Model untuk Deployment
Setelah pelatihan selesai, gabungkan bobot LoRA ke model dasar agar siap di-serve via vLLM atau diubah ke GGUF:
```python
import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

base_model_path = "meta-llama/Meta-Llama-3.1-8B-Instruct"
lora_weights_path = "./lora-llama3-1-output"
export_dir = "./final_merged_model"

tokenizer = AutoTokenizer.from_pretrained(base_model_path)
base_model = AutoModelForCausalLM.from_pretrained(
    base_model_path,
    return_dict=True,
    torch_dtype=torch.bfloat16,
    device_map="cpu"
)

merged_model = PeftModel.from_pretrained(base_model, lora_weights_path)
merged_model = merged_model.merge_and_unload()

merged_model.save_pretrained(export_dir, safe_serialization=True)
tokenizer.save_pretrained(export_dir)
print(f"Model berhasil digabung dan disimpan ke: {export_dir}")
```

## Best Practices
- **Manfaatkan Sample Packing:** Selalu atur `sample_packing: true` bersama `pad_to_sequence_len: true`. Ini mengeliminasi token padding buatan sehingga GPU bekerja pada kapasitas 100% throughput token aktual.
- **Strategi LoRA Rank & Alpha:** Gunakan rasio 2:1 (`lora_alpha = 2 * lora_r`, misal $r=32, \alpha=64$) dan targetkan semua linear modules (`lora_target_linear: true`) untuk retensi pengetahuan domain optimal.
- **Gunakan DeepSpeed ZeRO:** Untuk pelatihan Full Fine-Tuning pada multi-GPU, gunakan ZeRO-3 dengan parameter offload; sedangkan untuk QLoRA, ZeRO-2 sudah cukup untuk sinkronisasi gradient.
- **Pengecekan Bfloat16:** Selalu gunakan `bf16: true` pada GPU berbasis Ampere, Ada Lovelace, atau Hopper (RTX 30xx/40xx, A100, H100) untuk stabilitas numerik gradien tanpa risiko underflow.

## Referensi Tools/Repo GitHub
- Repository: [axolotl-ai-cloud/axolotl](https://github.com/axolotl-ai-cloud/axolotl) - Framework fine-tuning LLM terbaik
- Repository: [microsoft/DeepSpeed](https://github.com/microsoft/DeepSpeed) - Pustaka optimasi komputasi terdistribusi
- Repository: [Dao-AILab/flash-attention](https://github.com/Dao-AILab/flash-attention) - Fast and memory-efficient exact attention
