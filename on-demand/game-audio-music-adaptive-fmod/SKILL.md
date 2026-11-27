---
name: game-audio-music-adaptive-fmod
description: "Sistem musik adaptif & interaktif game (vertical layering, horizontal re-sequencing), transisi intensitas tempur dinamis, audio ducking, low-pass filter saat darah kritis/jeda, dan Web Audio API spatial 3D."
---

# Game Audio & Adaptive Music Systems

Skill ini memandu perancangan sistem audio interaktif (*Dynamic & Adaptive Game Music*), peredaman frekuensi (*Low-Pass Filter Ducking*), pemodelan audio spasial 3D (*HRTF & Panning*), serta transisi musik otomatis berdasarkan intensitas pertempuran (*Combat Threat State*).

---

## 1. Kapan Menggunakan Skill Ini
Gunakan skill ini ketika:
- Mengubah musik eksplorasi tenang menjadi soundtrack tempur yang menegangkan secara mulus saat musuh menyerang, tanpa memotong nada secara kasar.
- Menggunakan teknik *Vertical Layering* (menambah instrumen drum/bass saat intensitas tempur meningkat).
- Menerapkan *Audio Ducking & Low-Pass Filtering* saat darah karakter sekarat (< 25%) atau saat permainan dijeda (*Pause Menu*).
- Menghasilkan efek suara spasial 3D (posisi ledakan atau desingan peluru terdengar sesuai posisi stereo telinga kiri/kanan pemain).

---

## 2. Arsitektur Musik Interaktif

### A. Vertical Layering (Stem Stems Mixing)
Soundtrack dibagi menjadi beberapa track independen yang berjalan bersamaan dalam satu tempo (BPM) dan panjang birama yang sama:
- **Layer 0 (Ambient/Pad):** Selalu aktif (atmosfer luar angkasa / dungeon).
- **Layer 1 (Melodi / Bassline):** Aktif saat pemain berada di zona ancaman sedang.
- **Layer 2 (Percussion / Heavy Drums / Synth Arp):** Aktif saat pertarungan bos atau gelombang musuh memuncak.
Pencampuran dilakukan cukup dengan menaikkan/menurunkan *Gain* (volume) tiap layer menggunakan kurva linier atau eksponensial.

### B. Dynamic Low-Pass Filter (Muffled Underwater Effect)
Ketika game dijeda atau lambung pesawat hampir hancur, sinyal audio dilewatkan melalui `BiquadFilterNode` tipe `lowpass` dengan frekuensi cutoff diturunkan dari 20.000 Hz (normal) ke 400 Hz (teredam dramatis).

---

## 3. Implementasi Kode Nyata (Web Audio API / Zero Third-Party Dependency)

```javascript
// AdaptiveAudioEngine.js
class AdaptiveMusicManager {
    constructor() {
        this.ctx = null;
        this.masterGain = null;
        this.filterNode = null;
        this.isMuted = false;

        // Layer Audio Stems
        this.layers = {
            ambient: { node: null, gain: null, targetGain: 0.8 },
            tension: { node: null, gain: null, targetGain: 0.0 },
            battle: { node: null, gain: null, targetGain: 0.0 }
        };
    }

    init() {
        const AudioContext = window.AudioContext || window.webkitAudioContext;
        this.ctx = new AudioContext();

        // 1. Master Low-Pass Filter
        this.filterNode = this.ctx.createBiquadFilter();
        this.filterNode.type = 'lowpass';
        this.filterNode.frequency.setValueAtTime(20000, this.ctx.currentTime); // Normal

        // 2. Master Gain
        this.masterGain = this.ctx.createGain();
        this.masterGain.gain.setValueAtTime(0.7, this.ctx.currentTime);

        this.filterNode.connect(this.masterGain);
        this.masterGain.connect(this.ctx.destination);
    }

    setCombatIntensity(level) { // 0: Aman/Eksplorasi, 1: Waspada, 2: Pertempuran Sengit / Boss
        if (!this.ctx) return;
        const now = this.ctx.currentTime;
        const fadeTime = 2.0; // 2 detik transisi mulus

        if (level === 0) {
            this.fadeGain(this.layers.ambient.gain, 0.85, fadeTime);
            this.fadeGain(this.layers.tension.gain, 0.0, fadeTime);
            this.fadeGain(this.layers.battle.gain, 0.0, fadeTime);
        } else if (level === 1) {
            this.fadeGain(this.layers.ambient.gain, 0.6);
            this.fadeGain(this.layers.tension.gain, 0.75, fadeTime);
            this.fadeGain(this.layers.battle.gain, 0.0, fadeTime);
        } else if (level >= 2) {
            this.fadeGain(this.layers.ambient.gain, 0.4);
            this.fadeGain(this.layers.tension.gain, 0.8);
            this.fadeGain(this.layers.battle.gain, 0.95, fadeTime);
        }
    }

    fadeGain(gainNode, targetVal, duration = 1.5) {
        if (!gainNode) return;
        const now = this.ctx.currentTime;
        gainNode.gain.cancelScheduledValues(now);
        gainNode.gain.linearRampToValueAtTime(targetVal, now + duration);
    }

    setCriticalHealthState(isCritical) {
        if (!this.filterNode) return;
        const now = this.ctx.currentTime;
        this.filterNode.frequency.cancelScheduledValues(now);
        if (isCritical) {
            // Muffled Heartbeat effect: Pangkas frekuensi di atas 550 Hz
            this.filterNode.frequency.exponentialRampToValueAtTime(550, now + 0.6);
        } else {
            // Kembali jernih normal
            this.filterNode.frequency.exponentialRampToValueAtTime(20000, now + 0.8);
        }
    }

    setPaused(isPaused) {
        if (!this.filterNode) return;
        const now = this.ctx.currentTime;
        this.filterNode.frequency.cancelScheduledValues(now);
        if (isPaused) {
            this.filterNode.frequency.exponentialRampToValueAtTime(800, now + 0.25);
        } else {
            this.filterNode.frequency.exponentialRampToValueAtTime(20000, now + 0.25);
        }
    }
}
```

---

## 4. Panduan Optimasi Workstation Komandan
- **Hardware RAM & VRAM Preservasi:**
  - Jangan memuat file `.wav` uncompressed berukuran ratusan MB ke dalam memori. Gunakan audio kompresi OGG Vorbis (`.ogg`) atau Web Audio procedural synthesizers yang hanya membutuhkan 0 byte RAM aset suara eksternal!
- **Keyboard 60% Mute Key:**
  - Pasang tombol `M` untuk instan toggle mute master gain tanpa perlu membuka menu audio terpisah.
