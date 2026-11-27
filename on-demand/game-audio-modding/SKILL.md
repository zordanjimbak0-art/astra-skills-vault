---
name: game-audio-modding
description: "Modifikasi audio game (Wwise, FMOD bank extraction)."
---

# Game Audio Modding

## Deskripsi
Skill untuk mengekstrak, mengkonversi, dan memodifikasi file audio dalam game PC. Mencakup penanganan format proprietary (Wwise .bnk/.wem, FMOD .bank/.fsb), konversi ke format standar, dan injeksi audio kustom kembali ke dalam game.

## Kapan Menggunakan
- Mengekstrak soundtrack atau sound effect dari game
- Mengganti musik latar atau efek suara dengan versi kustom
- Mengkonversi format audio game ke WAV/OGG/MP3
- Membuat sound mod pack untuk distribusi komunitas

## Prosedur

### 1. Identifikasi Audio Engine
| Engine Audio | File Extension | Game Contoh |
|-------------|----------------|-------------|
| Wwise | .bnk, .wem, .pck | Witcher 3, Dark Souls, Helldivers |
| FMOD | .bank, .fsb | Hollow Knight, Subnautica |
| CriWare | .acb, .awb, .hca | Tekken 7, Dragon Ball |
| Miles Sound System | .bik, .ss2 | Game-game lama |
| Unity built-in | .resource (dalam assets) | Game Unity kecil |
| Custom WAV/OGG | .wav, .ogg | Banyak indie game |

### 2. Ekstraksi Wwise Audio
```bash
# Langkah 1: Ekstrak .bnk menjadi .wem
# Gunakan BNK Extractor atau wwiser
python wwiser.py game_audio.bnk

# Langkah 2: Konversi .wem ke .ogg
ww2ogg.exe sound_001.wem --pcb packed_codebooks_aoTuV_603.bin
revorb.exe sound_001.ogg
```

### 3. Ekstraksi FMOD Audio
```bash
# Gunakan FMOD Bank Tools atau python-fsb5
python extract_fsb.py Master.bank

# Atau gunakan fsb_aud_extr
fsb_aud_extr.exe sound.fsb
# Output: file WAV/OGG per entry
```

### 4. Ekstraksi CriWare Audio
```bash
# Ekstrak .acb/.awb menggunakan VGMToolbox atau CriPakTools
# Konversi .hca ke .wav
hca_decoder.exe bgm_001.hca
```

### 5. Injeksi Audio Kustom (Re-pack)
```
Wwise Re-injection:
1. Konversi audio kustom ke format yang sama (sample rate, channels)
2. Encode ke .wem menggunakan Wwise Authoring Tool (gratis)
3. Replace file .wem di dalam folder game
4. Jika .bnk, gunakan wwiser untuk re-pack

FMOD Re-injection:
1. Beberapa game baca loose files dari folder tertentu
2. Untuk .bank, gunakan FMOD Studio untuk re-build
3. Pastikan nama event ID sama dengan aslinya
```

### 6. Konversi Format Audio
```bash
# FFmpeg universal converter
ffmpeg -i input.wem output.wav
ffmpeg -i input.wav -c:a libvorbis -q:a 6 output.ogg
ffmpeg -i input.ogg -ar 44100 -ac 2 output.wav
```

## Best Practices
- Selalu backup file audio asli game sebelum modifikasi
- Cocokkan sample rate (44100/48000 Hz) dan channel (mono/stereo)
- Perhatikan ukuran file — file terlalu besar bisa menyebabkan lag
- Gunakan nama file yang persis sama dengan yang diganti
- Test di game setelah setiap perubahan
- Normalisasi volume audio kustom agar seimbang dengan audio game lain

## Referensi Tools
- **wwiser**: Python tool untuk analisis dan ekstraksi Wwise .bnk
- **ww2ogg + ReVorb**: Konversi .wem ke .ogg
- **Wwise Authoring Tool**: Tool resmi Audiokinetic (gratis untuk non-komersial)
- **FMOD Studio**: Tool resmi FMOD untuk audio authoring
- **VGMToolbox**: Multi-format video game music extractor
- **FFmpeg**: Konversi audio universal
- **Audacity**: Editor audio open-source untuk editing waveform
