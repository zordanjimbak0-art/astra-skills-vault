---
name: after-effects-motion
description: "Motion graphics Adobe After Effects, expression scripting."
---

# 🎬 Adobe After Effects Motion Graphics & Scripting

Skill ini memberikan panduan mendalam dalam produksi motion graphics, animasi antarmuka (UI motion), rigging karakter 2D, ekspresi berbasis JavaScript (Expressions), kamera 3D spasial, dan optimasi alur rendering di Adobe After Effects.

## ## Deskripsi
Adobe After Effects adalah standar industri dalam animasi grafis bergerak dan komposisi visual efek. Tingkat profesionalisme sebuah proyek animasi di After Effects sangat ditentukan oleh penerapan 12 Prinsip Animasi (terutama *Squash and Stretch*, *Anticipation*, dan *Easing* kurva), efisiensi matematis ekspresi (Expressions), rigging fleksibel dengan Puppet Tool / Duik Bassel, serta alur rendering headless via command line.

Keahlian ini mencakup:
- **Expression Scripting:** Penulisan ekspresi JavaScript modern untuk menganimasikan properti tanpa keyframe manual berlebih (`wiggle`, `linear`, `clamp`, `valueAtTime`, inertia bounce).
- **Graph Editor Mastery:** Pengaturan kurva Speed Graph dan Value Graph untuk dynamic easing (kurva bezier eksponensial).
- **Rigging & Deformasi:** Pemanfaatan Puppet Pin Tool (Advanced, Warp, Bend) dan inverse kinematics 2D.
- **Kamera 3D & Depth:** Pengaturan 2-node camera, depth of field (DoF), parallax multi-layer, dan optical lighting.
- **Automasi Rendering:** Penggunaan Adobe Media Encoder dan utilitas CLI headless `aerender` untuk batch rendering cepat.

## ## Kapan Menggunakan
- Pembuatan motion graphics promosi, teaser game, title sequence, dan bumper intro animasi.
- Prototyping animasi mikro antarmuka UI/UX (animasi icon, lottie json exports via Bodymovin).
- Animasi karakter 2D dengan rigging tulang (skeletal rigging) dan sinkronisasi bibir (lip sync).
- Komposisi efek visual sinematik: screen replacement, motion tracking, rotoscoping, dan chromatic aberration.
- Render video massal otomatis dengan template terparameterisasi (nama, gambar, dan warna dinamis).

## ## Prosedur

### 1. Fondasi Setup Komposisi & Timeline
- Tetapkan standar broadcast atau web:
  - Resolusi: 1920x1080 (FHD), 3840x2160 (4K), atau 1080x1920 (Vertical 9:16 untuk Reels/Shorts).
  - Frame Rate: 24 fps (sinematik) atau 60 fps (ultra fluid UI animation).
  - Pixel Aspect Ratio: Selalu gunakan `Square Pixels (1.0)`.

### 2. Implementasi JavaScript Expressions Tingkat Lanjut
- **Overshoot / Inertia Bounce (Otomatis memantul setelah keyframe):**
  ```javascript
  // Pasang pada properti Scale atau Position setelah 2 keyframe
  var n = 0;
  if (numKeys > 0) {
      n = nearestKey(time).index;
      if (key(n).time > time) n--;
  }
  if (n == 0) {
      t = 0;
  } else {
      t = time - key(n).time;
  }
  if (n > 0 && t < 1) {
      var v = velocityAtTime(key(n).time - thisComp.frameDuration/10);
      var amp = 0.05;
      var freq = 4.0;
      var decay = 8.0;
      value + v * amp * Math.sin(freq * t * 2 * Math.PI) / Math.exp(decay * t);
  } else {
      value;
  }
  ```
- **Organic Shake & Wiggle:**
  ```javascript
  // wiggle(frekuensi_per_detik, amplitudo_piksel)
  wiggle(3, 25);
  ```
- **Looping Animasi Mulus:**
  ```javascript
  loopOut("cycle"); // Mengulang animasi keyframe tanpa henti
  loopOut("pingpong"); // Mengulang bolak-balik
  ```

### 3. Rigging Puppet Tool & Deformasi Karakter
- Buat mesh deformasi pada ilustrasi vektor atau PNG transparan:
  - Tancapkan Pin Puppet pada sendi utama (kaki, lutut, pinggul, siku, pergelangan).
  - Gunakan `Puppet Overlap Pin` untuk menentukan bagian mana yang berada di depan/belakang saat melipat.
  - Hubungkan pin ke Null Objects menggunakan expression sederhana:
    ```javascript
    thisComp.layer("Null_Hand_Controller").transform.position
    ```

### 4. Setup Kamera 3D & Parallax Efek
- Konversi layer 2D menjadi 3D Layer (centang ikon kubus 3D).
- Buat `Camera` baru (Type: `Two-Node Camera`, Lens: `50mm`).
- Buat `Null Object` baru di koordinat tengah, ubah menjadi 3D layer, lalu jadikan Null sebagai parent dari Kamera.
- Atur jarak layer pada sumbu Z (misal: Background Z = 1500, Midground Z = 500, Foreground Z = -200) untuk menciptakan efek kedalaman sinematik alami saat Null diputar atau digeser.

### 5. Headless Batch Rendering via CLI (`aerender`)
- Eksekusi render di background tanpa membebani GPU/RAM dengan GUI After Effects:
  ```powershell
  & "C:\Program Files\Adobe\Adobe After Effects 2024\Support Files\aerender.exe" `
      -project "C:\Projects\PromoVideo\main.aep" `
      -comp "Final_Render_Comp" `
      -output "C:\Projects\Exports\final_video.mov" `
      -outputMode "ProRes422"
  ```

## ## Best Practices
1. **Gunakan Graph Editor untuk Easing Alami:** Jangan pernah membiarkan keyframe animasi dalam kondisi linear default (`F9` Easy Ease adalah awal, sesuaikan kurva bezier di Graph Editor untuk akselerasi tajam di awal dan perlambatan mulus di akhir).
2. **Kendalikan Nilai Expression dengan Slider Controls:** Selalu tambahkan effect `Slider Control` atau `Color Control` pada layer Null master agar parameter expression dapat diubah dengan mudah tanpa mengedit baris kode kembali.
3. **Optimasi Viewport dengan Draft Quality:** Nonaktifkan Motion Blur dan Depth of Field saat masa editing/previewing, aktifkan kembali hanya sebelum proses render akhir.
4. **Gunakan Shape Layers daripada Bitmap:** Sebisa mungkin gunakan Shape Layers atau file Illustrator vektor (`.ai`) dengan fitur *Continuously Rasterize* (ikon bintang) aktif agar aset tetap tajam pada zoom berapa pun.

## ## Referensi Tools
- **Adobe After Effects:** Platform compositing dan motion graphics utama.
- **`aerender.exe`:** Engine command-line After Effects untuk headless background rendering.
- **Duik Bassel:** Plugin rigging animasi karakter dan inverse kinematics paling komprehensif.
- **Bodymovin (Lottie):** Ekstensi untuk mengekspor animasi After Effects langsung ke file Lottie JSON web-ready.
- **Flow / Motion 4 Plugin:** Manajemen library kurva animasi bezier instan.
