---
name: davinci-resolve-editing
description: "Video editing & color grading DaVinci Resolve, Fusion compositing."
---

# 🎞️ DaVinci Resolve Post-Production & Color Mastery

Skill ini memandu agen AI dalam seluruh siklus alur kerja pascaproduksi profesional di DaVinci Resolve Studio: perakitan timeline di Edit Page, color grading berbasis node tree (ACES / DaVinci YRGB Color Managed), visual effects dan motion graphics di Fusion Page, pemrosesan audio mixing & mastering di Fairlight Page, serta optimasi ekspor di Deliver Page dan automasi Python Resolve API.

## ## Deskripsi
DaVinci Resolve adalah software all-in-one standar industri perfilman dan penyiaran untuk editing, color grading, VFX, dan audio post-production. Keunggulan teknisnya terletak pada engine color grading 32-bit floating point, color management tersertifikasi ACES, serta kemampuan compositing berbasis node.

Keahlian ini mencakup:
- **Edit & Cut Page:** Penyuntingan presisi dengan J-Cut, L-Cut, slip & slide editing, pancake timelines, dan dynamic zoom.
- **Color Page & Scopes:** Arsitektur node tree terstruktur (serial, parallel, layer mixer, outside nodes), kurva exposure, printer lights, qualify HSL, 3D tracking mask, dan color space transforms (CST).
- **Fusion Page:** Compositing node-based untuk title animation, delta keyer (green screen), planar tracker, dan clean plate removal.
- **Fairlight Audio:** Pengolahan dialog (Voice Isolation, Dialog Leveler), multi-band EQ, dynamic compression, dan standar loudness EBU R128 / ITU-R BS.1770 (-14 LUFS untuk online streaming).
- **Deliver & Scripting:** Konfigurasi encoder hardware (NVENC/Apple Silicon), mastering ProRes/DNxHR/H.265, serta automasi pipeline via DaVinci Resolve Python API.

## ## Kapan Menggunakan
- Produksi video sinematik, film pendek, dokumenter, dan iklan komersial berkualitas tinggi.
- Color grading rekaman Log dari berbagai vendor kamera (Sony S-Log3/S-Gamut3.Cine, Canon Log 2/3, Blackmagic RAW, ARRI LogC3/LogC4, Panasonic V-Log).
- Pembuatan lower-thirds dan motion graphics kustom di Fusion tanpa perlu software eksternal.
- Restorasi audio kotor, pembersihan desis kebisingan latar belakang, dan standardisasi volume siaran.
- Automasi render proyek batch atau assembly timeline menggunakan script Python eksternal.

## ## Prosedur

### 1. Manajemen Warna Proyek (Color Management Setup)
- Buka Project Settings > Color Management:
  - **Opsi 1 (DaVinci YRGB Color Managed):** Atur Color science ke *DaVinci YRGB Color Managed*, centang *Automatic color management*, pilih Color processing mode *HDR DaVinci Wide Gamut Intermediate*, dan Output Color Space *Rec.709 Gamma 2.4*.
  - **Opsi 2 (Manual CST Node Workflow):** Gunakan node *Color Space Transform* di awal (Input CST: Camera Log/Gamut ke DaVinci Wide Gamut) dan di akhir node tree (Output CST: DaVinci Wide Gamut ke Rec.709).

### 2. Arsitektur Node Tree Standar Industri
Bangun node tree terstruktur pada Color Page secara berurutan:
- **Node 1 (Noise Reduction / Denoise):** Temporal & Spatial NR (diterapkan di awal sebelum kontras dinaikkan).
- **Node 2 (Exposure & White Balance):** Penyesuaian Offset dan Lift/Gamma/Gain untuk menyeimbangkan gambar sesuai Waveform Scope.
- **Node 3 (Primary Contrast & Pivot):** Mengatur dynamic range dan kedalaman bayangan (shadows) serta sorotan (highlights).
- **Node 4 (Saturation & RGB Mixer):** Optimasi saturasi warna alami dan perataan skin-tone pada Vectorscope (garis skin-tone indicator).
- **Node 5 (Parallel Nodes - Secondaries):**
  - Node 5A: Window mask untuk mencerahkan wajah subjek dengan 3D Tracking.
  - Node 5B: HSL Qualifier untuk menurunkan saturasi latar belakang yang mengganggu.
- **Node 6 (Creative Look / Film Emulation):** Penerapan tone kurva sinematik atau LUT terkalibrasi.
- **Node 7 (Film Grain & Halation):** Tekstur organik halus berstandar 35mm/16mm.

### 3. Pembersihan dan Mastering Audio di Fairlight Page
- Rapikan trek audio:
  - Terapkan `Voice Isolation` pada trek dialog untuk menghilangkan noise ruangan atau dengungan AC seketika.
  - Tambahkan `Fairlight FX > Dialog Leveler` untuk meratakan fluktuasi volume vokal secara dinamis.
  - Buka Track EQ: Pasang High-Pass Filter (HPF) pada 80 Hz untuk memotong low-end rumble yang tidak diinginkan.
  - Periksa Loudness Meter: Pastikan Integrated Loudness mencapai target `-14 LUFS` (toleransi +/- 1 LUFS) dengan True Peak tidak melebihi `-1.0 dBFS`.

### 4. Eksekusi Skrip Automasi Resolve Python API
- Kontrol DaVinci Resolve secara programatis via API:
  ```python
  import DaVinciResolveScript as dvr_script

  resolve = dvr_script.scriptapp("Resolve")
  project_manager = resolve.GetProjectManager()
  current_project = project_manager.GetCurrentProject()

  # Set resolusi timeline
  current_project.SetSetting("timelineResolutionWidth", "3840")
  current_project.SetSetting("timelineResolutionHeight", "2160")
  current_project.SetSetting("timelineFrameRate", "24")

  # Dapatkan media pool dan buat timeline baru
  media_pool = current_project.GetMediaPool()
  root_folder = media_pool.GetRootFolder()
  clips = root_folder.GetClipList()
  new_timeline = media_pool.CreateTimelineFromClips("Astra_Master_Timeline", clips)
  ```

### 5. Optimasi Pengaturan Render (Deliver Page)
- Format: `QuickTime` atau `MP4`.
- Video Codec: `H.265 / HEVC` (Hardware Accelerated NVENC) untuk ukuran efisien dengan kualitas tinggi, atau `Apple ProRes 422 HQ` / `Avid DNxHR HQX` untuk master file arsip.
- Audio Codec: `Linear PCM` 24-bit 48kHz (atau AAC 320 kbps untuk web streaming).

## ## Best Practices
1. **Patuhi Pembacaan Scopes, Jangan Percayai Mata Semata:** Selalu pantau *Parade Scope* untuk white balance, *Waveform* untuk batas clipping 0 s.d. 1023 (10-bit), dan *Vectorscope* untuk akurasi skin-tone.
2. **Gunakan Proxy Media / Render Cache:** Untuk rekaman resolusi 4K/6K/8K, aktifkan *Playback > Render Cache > Smart* dan generate ProRes Proxy agar scrub timeline berjalan 60 fps tanpa patah-patah.
3. **Posisikan Temporal Noise Reduction di Awal:** Selalu letakkan node denoise di Node 1 sebelum operasi manipulasi kontras dan saturasi yang dapat mengeksaserbasi artefak kompresi.
4. **Hindari Hard Clipping Audio:** Pasang Brickwall Limiter di Master Bus Fairlight dengan ceiling `-1.0 dBFS` untuk menjamin tidak akan terjadi distorsi digital pada speaker perangkat penonton.

## ## Referensi Tools
- **DaVinci Resolve Studio (v18 / 19+):** Software post-produksi NLE terlengkap dari Blackmagic Design.
- **DaVinci Resolve Python/Lua API:** Antarmuka scripting untuk integrasi automasi pipeline studio.
- **Fusion Compositor:** Engine efek visual 2D/3D berbasis node di dalam Resolve.
- **DaVinci Speed Editor & Mini Panel:** Hardware surface control untuk grading dan editing cepat.
