---
name: whisperx-forced-alignment
description: "Transkripsi suara akurasi tinggi dengan WhisperX."
---

# WhisperX Forced Alignment & Speaker Diarization

Keahlian tingkat lanjut untuk transkripsi audio multi-bahasa dengan akurasi temporal tingkat kata/fonem (*word-level timestamps*) menggunakan WhisperX, pembersihan segmentasi suara via VAD (*Voice Activity Detection*), sinkronisasi fonem Wav2Vec 2.0, dan penandaan pembicara (*speaker diarization*) berbasis PyAnnote Audio.

## Deskripsi
WhisperX mengatasi kelemahan utama model standar OpenAI Whisper, yaitu timestamp yang sering bergeser (*hallucinated timestamps*) dan tidak adanya label pembicara. Dengan mengintegrasikan backend `faster-whisper` (CTranslate2), WhisperX mempercepat inferensi hingga 70x real-time di GPU, memotong segmen hening dengan VAD pra-transkripsi, mencocokkan fonem menggunakan Wav2Vec 2.0 untuk timestamp presisi sub-detik, serta membedakan pembicara dengan PyAnnote 3.1.

## Kapan Menggunakan
- Menghasilkan subtitle video (SRT / VTT) dengan sinkronisasi kata presisi tinggi (karaoke style / word-by-word animation).
- Transkripsi rapat, wawancara, podcast, atau persidangan dengan multi-pembicara (*speaker identification*).
- Pembuatan dataset audio untuk *speech synthesis* (TTS/Voice Cloning) yang memerlukan pemotongan klip audio tepat pada batas kata.
- Analisis temporal percakapan untuk *call center quality assurance*.

## Prosedur & Implementasi Kode

### 1. Instalasi dan Persiapan Lingkungan
Pastikan CUDA Toolkit dan PyTorch dengan akselerasi GPU telah terpasang.
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
pip install git+https://github.com/m-bain/whisperx.git
```
*Catatan:* PyAnnote memerlukan Hugging Face Access Token dengan persetujuan lisensi pada `pyannote/speaker-diarization-3.1` dan `pyannote/segmentation-3.0`.

### 2. Implementasi Pipeline Transkripsi Python Lengkap
```python
import whisperx
import gc
import torch

device = "cuda" if torch.cuda.is_available() else "cpu"
batch_size = 16
compute_type = "float16" if device == "cuda" else "int8"
audio_file = "rapat_proyek.wav"
hf_token = "YOUR_HF_TOKEN"

# Langkah 1: Transkripsi dengan Faster-Whisper + VAD
model = whisperx.load_model("large-v3", device, compute_type=compute_type, language="id")
audio = whisperx.load_audio(audio_file)
result = model.transcribe(audio, batch_size=batch_size)

# Bersihkan VRAM sebelum tahap alignment
del model
gc.collect()
torch.cuda.empty_cache()

# Langkah 2: Forced Phoneme Alignment dengan Wav2Vec2
align_model, metadata = whisperx.load_align_model(
    language_code=result["language"], 
    device=device
)
result = whisperx.align(
    result["segments"], 
    align_model, 
    metadata, 
    audio, 
    device, 
    return_char_alignments=False
)

del align_model
gc.collect()
torch.cuda.empty_cache()

# Langkah 3: Speaker Diarization menggunakan PyAnnote
diarize_model = whisperx.DiarizationPipeline(
    use_auth_token=hf_token, 
    device=device
)
diarize_segments = diarize_model(audio, min_speakers=1, max_speakers=5)

# Langkah 4: Sinkronisasi Transkripsi dengan Pembicara
result = whisperx.assign_word_speakers(diarize_segments, result)

# Output hasil
for segment in result["segments"]:
    speaker = segment.get("speaker", "UNKNOWN")
    start = segment["start"]
    end = segment["end"]
    text = segment["text"]
    print(f"[{start:.2f}s -> {end:.2f}s] {speaker}: {text}")
```

### 3. Eksekusi Cepat via Command Line Interface (CLI)
```bash
whisperx rapat_proyek.wav --model large-v3 --align_model WAV2VEC2_ASR_LARGE_LV60K_960H \
    --diarize --hf_token YOUR_HF_TOKEN --min_speakers 2 --max_speakers 4 \
    --language id --output_format srt --compute_type float16
```

## Best Practices
- **Manajemen Memori GPU (VRAM):** Selalu lakukan garbage collection (`gc.collect()` dan `torch.cuda.empty_cache()`) di antara tahap Transcribe, Align, dan Diarize untuk mencegah CUDA OOM pada GPU dengan VRAM <= 8GB.
- **Optimasi Quantization:** Gunakan `compute_type="float16"` untuk akurasi terbaik di kartu grafis modern (RTX/Tesla) atau `compute_type="int8"` jika memori VRAM sangat terbatas.
- **Pembersihan Noise:** Jika rekaman mengandung background noise tinggi atau musik latar, jalankan pra-pemrosesan Demucs atau DeepFilterNet sebelum memasukkannya ke WhisperX.
- **Kalibrasi Speaker Diarization:** Tentukan batas eksplisit `min_speakers` dan `max_speakers` jika jumlah partisipan telah diketahui untuk menghindari over-clustering identitas pembicara.

## Referensi Tools/Repo GitHub
- Repository: [m-bain/whisperX](https://github.com/m-bain/whisperX) - Ekosistem WhisperX time-accurate transcription
- Repository: [pyannote/pyannote-audio](https://github.com/pyannote/pyannote-audio) - Neural speaker diarization
- Repository: [SYSTRAN/faster-whisper](https://github.com/SYSTRAN/faster-whisper) - Reimplementasi Whisper berbasis CTranslate2
