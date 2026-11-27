---
name: game-audio-sfx-sound-design
description: "Desain audio game dan sintesis efek suara prosedural (laser blaster, ledakan sub-bass, mesin jet plasma, spatial 3D audio) Web Audio API."
---

# 🔊 Game Audio & Procedural SFX Sound Design

Modul keahlian komprehensif ini membekali agen AI arsitektur **DAFFA AI / ASTRA** dengan kemampuan merancang arsitektur audio game interaktif, sintesis efek suara prosedural real-time (DSP synthesis), modulasi frekuensi dinamis, dan sistem audio spasial 3D (*HRTF Spatial Audio*) menggunakan Web Audio API murni tanpa ketergantungan pada file audio statis eksternal.

---

## 1. Deskripsi
Sistem audio game modern bertanggung jawab atas imersi, umpan balik taktil (*game feel*), dan kewaspadaan situasional pemain. Sintesis audio prosedural menghasilkan efek suara langsung dari kode matematika dan gelombang osilator secara real-time:
- **Sci-Fi Laser Blasters:** Modulasi frekuensi kilat (*pitch drop chirp*) dan envelope bandpass filter untuk tembakan laser plasma.
- **Deep Sub-Bass Explosions:** Kombinasi sintesis derau putih (*white noise*), low-pass filter decay sweep, dan gelombang sinus sub-bass 40–60 Hz untuk ledakan bergetar hebat.
- **Dynamic Plasma Jet Engines:** Desiran mesin pendorong berkesinambungan (*continuous engine drone*) dengan distorsi harmonik yang merespons persentase throttle kecepatan pesawat.
- **Spatial 3D Positional Audio:** Perhitungan atenuasi jarak, efek Doppler, dan panning directional menggunakan model audio HRTF (*Head-Related Transfer Function*).

---

## 2. Kapan Menggunakan
- Mengurangi ukuran paket unduhan game hingga 0 KB untuk kebutuhan SFX (semua suara dihasilkan secara prosedural di memori RAM).
- Menghasilkan efek suara yang bereaksi secara organik terhadap parameter gameplay (kecepatan jet, daya ledak bom, ketebalan perisai).
- Menghilangkan *Audio Fatigue* (kebosanan pendengaran) dengan menerapkan variasi acak nada mikro (*pitch micro-randomization*) pada setiap tembakan senjata.
- Mengimplementasikan audio 3D presisi tinggi pada pertempuran tembak-menembak first-person atau simulator dogfight antariksa.

---

## 3. Prosedur & Alur Kerja
1. **Inisialisasi Audio Graph & User Gesture Unlock:**
   - Bangun `AudioContext` dengan penanganan status *suspended* hingga interaksi klik/sentuh pertama dari pemain.
2. **Desain Topologi Audio Nodes (DSP Graph):**
   - Rangkai: `Source Node (Oscillator / Noise Buffer)` $\to$ `Filter (BiquadFilterNode)` $\to$ `Gain Envelope (GainNode)` $\to$ `Spatial Panner (PannerNode)` $\to$ `Master Compressor` $\to$ `Destination`.
3. **Penerapan ADSR Envelopes:**
   - Gunakan `linearRampToValueAtTime()` dan `exponentialRampToValueAtTime()` untuk transisi volume yang mulus tanpa bunyi klik/letupan (*audio popping*).
4. **Pembuatan Noise Buffer Statis:**
   - Bangun satu buffer derau putih acak 2 detik di memori dan putar berulang menggunakan `AudioBufferSourceNode` untuk efisiensi CPU maksimal.
5. **Mastering & Dynamic Range Safety:**
   - Pasang `DynamicsCompressorNode` pada output utama sebagai *brickwall limiter* guna mencegah distorsi suara pecah (*digital clipping*) saat banyak suara meledak bersamaan.

---

## 4. Implementasi Kode Nyata (Pure Web Audio API: Procedural Sci-Fi Audio Synthesizer)

Berikut implementasi lengkap kelas synthesizer audio game prosedural tanpa library pihak ketiga:

```javascript
export class GameAudioSynthesizer {
  constructor() {
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    this.ctx = new AudioCtx();

    // 1. Master Compressor / Limiter (Mencegah clipping saat pertempuran ramai)
    this.masterLimiter = this.ctx.createDynamicsCompressor();
    this.masterLimiter.threshold.setValueAtTime(-3.0, this.ctx.currentTime);
    this.masterLimiter.knee.setValueAtTime(4.0, this.ctx.currentTime);
    this.masterLimiter.ratio.setValueAtTime(12.0, this.ctx.currentTime);
    this.masterLimiter.attack.setValueAtTime(0.003, this.ctx.currentTime);
    this.masterLimiter.release.setValueAtTime(0.15, this.ctx.currentTime);

    this.masterGain = this.ctx.createGain();
    this.masterGain.gain.setValueAtTime(0.8, this.ctx.currentTime);

    this.masterLimiter.connect(this.masterGain);
    this.masterGain.connect(this.ctx.destination);

    // 2. Pre-generate 2-second reusable White Noise Buffer (Hemat memori & CPU)
    const bufferSize = this.ctx.sampleRate * 2.0;
    this.noiseBuffer = this.ctx.createBuffer(1, bufferSize, this.ctx.sampleRate);
    const output = this.noiseBuffer.getChannelData(0);
    for (let i = 0; i < bufferSize; i++) {
      output[i] = Math.random() * 2.0 - 1.0;
    }
  }

  ensureUnlocked() {
    if (this.ctx.state === 'suspended') {
      this.ctx.resume();
    }
  }

  /**
   * Sintesis Tembakan Laser Sci-Fi (Chirp Pitch Sweep)
   */
  playLaser(startFreq = 880, duration = 0.18, spatialPos = null) {
    this.ensureUnlocked();
    const now = this.ctx.currentTime;

    const osc = this.ctx.createOscillator();
    const gain = this.ctx.createGain();
    osc.type = 'sawtooth';

    // Variasi nada acak +/- 5% mencegah kebosanan audio pemain
    const randomizedFreq = startFreq * (0.95 + Math.random() * 0.1);

    // Exponential Pitch Drop (Laser Swoop)
    osc.frequency.setValueAtTime(randomizedFreq, now);
    osc.frequency.exponentialRampToValueAtTime(40, now + duration);

    // Amplitude Envelope (Snappy Attack, Quick Decay)
    gain.gain.setValueAtTime(0.35, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + duration);

    // Rangkai ke Spatial Audio jika ada posisi 3D
    let outputNode = this.masterLimiter;
    if (spatialPos) {
      const panner = this.createPanner(spatialPos);
      gain.connect(panner);
      outputNode = panner;
    } else {
      gain.connect(outputNode);
    }
    osc.connect(gain);

    osc.start(now);
    osc.stop(now + duration + 0.05);
  }

  /**
   * Sintesis Ledakan Sub-Bass (Noise Filter + 50Hz Sine Thump)
   */
  playExplosion(intensity = 1.0, spatialPos = null) {
    this.ensureUnlocked();
    const now = this.ctx.currentTime;
    const duration = 1.2 * intensity;

    // Lapisan 1: Noise Decay dengan Lowpass Filter Sweep
    const noiseSource = this.ctx.createBufferSource();
    noiseSource.buffer = this.noiseBuffer;

    const filter = this.ctx.createBiquadFilter();
    filter.type = 'lowpass';
    filter.frequency.setValueAtTime(1200 * intensity, now);
    filter.frequency.exponentialRampToValueAtTime(60, now + duration);

    const noiseGain = this.ctx.createGain();
    noiseGain.gain.setValueAtTime(0.8 * intensity, now);
    noiseGain.gain.exponentialRampToValueAtTime(0.001, now + duration);

    noiseSource.connect(filter);
    filter.connect(noiseGain);

    // Lapisan 2: Sub-Bass Thump (Getaran fisik di dada)
    const subOsc = this.ctx.createOscillator();
    const subGain = this.ctx.createGain();
    subOsc.type = 'sine';
    subOsc.frequency.setValueAtTime(80, now);
    subOsc.frequency.exponentialRampToValueAtTime(25, now + 0.6);

    subGain.gain.setValueAtTime(0.7 * intensity, now);
    subGain.gain.exponentialRampToValueAtTime(0.001, now + 0.6);

    subOsc.connect(subGain);

    // Mixing ke output
    let dest = this.masterLimiter;
    if (spatialPos) {
      const panner = this.createPanner(spatialPos);
      noiseGain.connect(panner);
      subGain.connect(panner);
      dest = panner;
    } else {
      noiseGain.connect(dest);
      subGain.connect(dest);
    }

    noiseSource.start(now);
    noiseSource.stop(now + duration);
    subOsc.start(now);
    subOsc.stop(now + 0.7);
  }

  createPanner(pos) {
    const panner = this.ctx.createPanner();
    panner.panningModel = 'HRTF';
    panner.distanceModel = 'inverse';
    panner.refDistance = 3.0;
    panner.maxDistance = 150.0;
    panner.rolloffFactor = 1.2;
    panner.positionX.setValueAtTime(pos.x, this.ctx.currentTime);
    panner.positionY.setValueAtTime(pos.y, this.ctx.currentTime);
    panner.positionZ.setValueAtTime(pos.z, this.ctx.currentTime);
    panner.connect(this.masterLimiter);
    return panner;
  }

  updateListener(cameraPos, cameraForward, cameraUp) {
    const listener = this.ctx.listener;
    const now = this.ctx.currentTime;
    if (listener.positionX) {
      listener.positionX.setValueAtTime(cameraPos.x, now);
      listener.positionY.setValueAtTime(cameraPos.y, now);
      listener.positionZ.setValueAtTime(cameraPos.z, now);
      listener.forwardX.setValueAtTime(cameraForward.x, now);
      listener.forwardY.setValueAtTime(cameraForward.y, now);
      listener.forwardZ.setValueAtTime(cameraForward.z, now);
      listener.upX.setValueAtTime(cameraUp.x, now);
      listener.upY.setValueAtTime(cameraUp.y, now);
      listener.upZ.setValueAtTime(cameraUp.z, now);
    }
  }
}
```

---

## 5. Panduan Optimasi untuk Komandan DAFFA (Hardware: Ryzen 5 5600 + RX 580 4GB)

### Pemanfaatan Multi-Core Ryzen 5 5600:
- Mesin Web Audio API di browser modern (Chrome, Edge, Firefox) berjalan pada **Dedicated High-Priority Audio Thread** yang terpisah dari JavaScript Main Thread.
- Dengan arsitektur 6 Cores / 12 Threads Ryzen 5 5600, prosesor dapat mengeksekusi hingga 64 suara simultan dengan pemrosesan HRTF tanpa pernah terjadi *audio buffer underrun* (gangguan audio putus-putus/kresek).
- **Polyphony Voice Limiting:** Batasi instans suara aktif maksimal 24–32 suara bersamaan. Putuskan koneksi (`disconnect()`) dan hentikan node osilator segera setelah envelope volume mencapai titik terendah agar thread audio tidak menumpuk node mati di memori.

### Efisiensi VRAM & RAM:
- Tidak memuat puluhan megabyte file sampel audio WAV/OGG ke dalam RAM sistem. Semua audio digenerate langsung dari formula matematika, menyisakan memori 16GB/32GB PC Komandan DAFFA sepenuhnya untuk aset tekstur dan geometri 3D.
- Gunakan buffer noise statis tunggal yang di-cache di konstruktor seperti kode di atas untuk mencegah overhead alokasi memori berulang pada garbage collector.

---

## 6. Best Practices
1. **Anti-Popping Zero Crossing:** Jangan memutus nilai gain secara instan (`gain.value = 0`). Selalu gunakan `setValueAtTime()` dilanjutkan dengan `exponentialRampToValueAtTime(0.0001, time)` agar perubahan gelombang turun ke nol secara lembut tanpa distorsi klik.
2. **Eksponensial Bukan Nol Mutlak:** Fungsi `exponentialRampToValueAtTime` pada Web Audio API akan melempar *fatal error* jika target valuenya adalah angka `0.0`. Selalu gunakan angka kecil positif seperti `0.0001`.
3. **Dynamic Reverb Tail:** Untuk pertempuran di ruang tertutup/hangar luar angkasa, gunakan *ConvolverNode* dengan impulse response pendek untuk memberikan pantulan gema metalik yang meyakinkan.

---

## 7. Referensi Tools
- **Web Audio API Specification (W3C):** Standar resmi audio browser interaktif.
- **Audacity & Reaper DAW:** Analisis spektrum frekuensi dan osilogram suara referensi.
- **Bfxr / jsfxr:** Generator prototipe efek suara prosedural retro.
- **Tone.js & Howler.js:** Library abstraksi audio tingkat tinggi untuk game web.
