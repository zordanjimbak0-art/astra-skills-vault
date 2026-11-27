---
name: game-shader-materials-glsl
description: "Rekayasa shader material kustom (GLSL/HLSL/Three.js), Fresnel energy shield, hologram scanline, PBR BRDF, dan post-processing bloom."
---

# 🔮 Game Shader Materials & GLSL Engineering

Modul keahlian khusus ini membekali agen AI arsitektur **DAFFA AI / ASTRA** dengan kapasitas mendalam dalam perancangan grafis berbasis shader tingkat rendah (GLSL / HLSL / Three.js WebGL2), pemodelan pencahayaan matematika, rekayasa material sci-fi futuristik, dan post-processing rendering pipeline.

---

## 1. Deskripsi
Shader material adalah program mikro yang dieksekusi langsung pada ribuan core komputasi GPU untuk menentukan bentuk geometri (*Vertex Shader*) dan warna/pencahayaan pixel (*Fragment Shader*). Dalam ranah game aksi dan sci-fi modern, modul ini menguasai:
- **Fresnel Energy Shields:** Efek perisai gaya dengan kilau tepi sudut pandang (grazing angle glow), pola heksagonal prosedural, dan gelombang ripple saat terkena benturan proyektil.
- **Holographic Displays & Sci-Fi Scanlines:** Efek proyeksi hologram berkedip, garis pemindai dinamis (*scanlines*), dan distorsi aberasi kromatik (*chromatic aberration*).
- **Custom PBR (Physically Based Rendering) BRDF:** Formulasi Cook-Torrance mikro-permukaan (GGX Normal Distribution, Schlick Fresnel, Smith Geometric Shadowing).
- **Post-Processing Pipeline:** Dual-filter downsample bloom, thresholding emisif, dan ACES filmic tone mapping.

---

## 2. Kapan Menggunakan
- Membutuhkan efek visual khas sci-fi yang tidak dapat diakomodasi oleh material standar engine (`MeshStandardMaterial` / `MeshPhysicalMaterial`).
- Membuat visual pelindung energi pesawat atau karakter yang bereaksi secara parametrik terhadap koordinat benturan peluru tanpa memodifikasi geometri dasar.
- Mendesain UI diegetik 3D dalam game seperti terminal hologram komputer antariksa, radar proyeksi, atau transmisi komunikasi digital.
- Mengurangi beban fillrate GPU dengan mengganti tekstur berat menjadi persamaan matematika prosedural instan di dalam ALU GPU.

---

## 3. Prosedur & Alur Kerja
1. **Analisis Transformasi Ruang Geometri (Space Transforms):**
   - Pahami transformasi posisi dan vektor normal dari *Object Space* $\to$ *World Space* $\to$ *View/Camera Space* $\to$ *Clip Space*.
2. **Kalkulasi Vektor Optik Kunci:**
   - Evaluasi $\vec{N}$ (Surface Normal), $\vec{V}$ (View Direction dari permukaan ke kamera), $\vec{L}$ (Light Direction), dan $\vec{H} = \frac{\vec{L} + \vec{V}}{\|\vec{L} + \vec{V}\|}$ (Half Vector).
3. **Formulasi Pola Heksagonal Prosedural:**
   - Gunakan koordinat tiling grid 2D matematika untuk menghasilkan kisi heksagonal murni tanpa memerlukan file tekstur eksternal.
4. **Interaksi Uniform & Input Dinamis:**
   - Hubungkan parameter seragam (*Uniforms*) dari CPU ke GPU: waktu (`uTime`), koordinat benturan (`uImpactPos`), intensitas energi (`uShieldHealth`), dan warna pijaran (`uColor`).
5. **Alpha & Depth Blending Pipeline:**
   - Konfigurasikan parameter material: `transparent: true`, `depthWrite: false`, dan `blending: THREE.AdditiveBlending` untuk efek proyeksi cahaya murni.

---

## 4. Implementasi Kode Nyata (Three.js Custom Shader: Hexagonal Sci-Fi Shield Material)

Berikut implementasi lengkap material pelindung energi heksagonal dengan efek Fresnel, animasi pulsing, dan gelombang benturan peluru:

```javascript
import * as THREE from 'three';

export function createHexShieldMaterial() {
  const uniforms = {
    uTime: { value: 0.0 },
    uColor: { value: new THREE.Color(0x00d4ff) },        // Cyan plasma glow
    uRimColor: { value: new THREE.Color(0xff00aa) },     // Magenta grazing rim
    uFresnelPower: { value: 2.5 },
    uHexScale: { value: 20.0 },
    uImpactCenter: { value: new THREE.Vector3(0, 0, 0) },
    uImpactRadius: { value: 0.0 },                        // Animasi dari 0 ke N
    uImpactStrength: { value: 0.0 }
  };

  const vertexShader = `
    varying vec3 vWorldPosition;
    varying vec3 vNormal;
    varying vec3 vViewDirection;
    varying vec2 vUv;

    void main() {
      vUv = uv;
      vNormal = normalize(normalMatrix * normal);
      vec4 worldPos = modelMatrix * vec4(position, 1.0);
      vWorldPosition = worldPos.xyz;

      // Vektor dari titik vertex ke posisi kamera
      vViewDirection = normalize(cameraPosition - worldPos.xyz);

      gl_Position = projectionMatrix * viewMatrix * worldPos;
    }
  `;

  const fragmentShader = `
    uniform float uTime;
    uniform vec3 uColor;
    uniform vec3 uRimColor;
    uniform float uFresnelPower;
    uniform float uHexScale;
    uniform vec3 uImpactCenter;
    uniform float uImpactRadius;
    uniform float uImpactStrength;

    varying vec3 vWorldPosition;
    varying vec3 vNormal;
    varying vec3 vViewDirection;
    varying vec2 vUv;

    // Fungsi matematika kisi heksagonal prosedural
    float hexDist(vec2 p) {
      p = abs(p);
      float c = dot(p, normalize(vec2(1.0, 1.7320508)));
      c = max(c, p.x);
      return c;
    }

    vec4 hexCoords(vec2 uv) {
      vec2 r = vec2(1.0, 1.7320508);
      vec2 h = r * 0.5;
      vec2 a = mod(uv, r) - h;
      vec2 b = mod(uv - h, r) - h;
      vec2 gv = dot(a, a) < dot(b, b) ? a : b;
      float x = atan(gv.x, gv.y);
      float y = 0.5 - hexDist(gv);
      return vec4(gv.x, gv.y, x, y);
    }

    void main() {
      // 1. Fresnel Effect (Pendaran sudut miring)
      float NdotV = max(dot(vNormal, vViewDirection), 0.0);
      float fresnel = pow(1.0 - NdotV, uFresnelPower);

      // 2. Procedural Hexagonal Grid
      vec4 hex = hexCoords(vUv * uHexScale);
      float hexEdge = smoothstep(0.01, 0.08, hex.w); // Batas garis kisi
      float hexGrid = 1.0 - hexEdge;

      // 3. Pulse Wave (Animasi denyut energi latar belakang)
      float pulse = sin(vWorldPosition.y * 3.0 - uTime * 4.0) * 0.5 + 0.5;

      // 4. Ripple Benturan Proyektil (Impact Wave)
      float distToImpact = distance(vWorldPosition, uImpactCenter);
      float wave = sin((distToImpact - uImpactRadius) * 12.0);
      float waveMask = smoothstep(1.5, 0.0, abs(distToImpact - uImpactRadius)) * uImpactStrength;
      float rippleGlow = max(0.0, wave * waveMask);

      // 5. Komposisi Warna Akhir
      vec3 finalColor = mix(uColor, uRimColor, fresnel);
      float baseAlpha = (fresnel * 0.7 + hexGrid * 0.4 + pulse * 0.15) + (rippleGlow * 2.0);

      gl_FragColor = vec4(finalColor + vec3(rippleGlow * 0.8), clamp(baseAlpha, 0.0, 1.0));
    }
  `;

  const material = new THREE.ShaderMaterial({
    uniforms: uniforms,
    vertexShader: vertexShader,
    fragmentShader: fragmentShader,
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    side: THREE.DoubleSide
  });

  return {
    material,
    triggerImpact: (position) => {
      uniforms.uImpactCenter.value.copy(position);
      uniforms.uImpactRadius.value = 0.0;
      uniforms.uImpactStrength.value = 1.0;
    },
    update: (delta) => {
      uniforms.uTime.value += delta;
      if (uniforms.uImpactStrength.value > 0.001) {
        uniforms.uImpactRadius.value += delta * 6.0;   // Kecepatan rambat gelombang
        uniforms.uImpactStrength.value *= Math.pow(0.1, delta * 3.0); // Decay redaman
      }
    }
  };
}
```

---

## 5. Panduan Optimasi untuk Komandan DAFFA (Hardware: Ryzen 5 5600 + RX 580 4GB)

### Pemanfaatan Kemampuan Komputasi RX 580 4GB (Polaris GCN 4.0):
- **ALU Compute vs. VRAM Bandwidth:** Radeon RX 580 memiliki 2304 Stream Processors (36 Compute Units) dengan daya kalkulasi FP32 tinggi (~6.17 TFLOPS). Menggunakan matematika prosedural (seperti fungsi kisi heksagonal di atas) jauh lebih hemat memori dan bandwidth daripada melakukan sampling tekstur 4K berulang kali.
- **Eliminasi Branch Divergence:** Hindari struktur `if-else` bersarang dinamis di dalam fragment shader jika kondisi pixel berbeda dengan pixel tetangga satu wavefront (64 threads di GCN). Gunakan fungsi bawaan perangkat keras GLSL: `step()`, `smoothstep()`, `clamp()`, dan `mix()`.
- **Precision Qualifiers:** Gunakan `mediump float` untuk vektor warna, interpolasi UV, dan kalkulasi scanline. Pertahankan `highp` hanya untuk matriks proyeksi posisi dunia dan perbandingan *depth buffer*.

### Alokasi Memori & Post-Processing VRAM 4GB:
- Untuk efek **Bloom**, hindari *full-resolution multi-pass Gaussian blur*. Terapkan teknik **Dual-Filtering (Kawase Blur)** dengan target resolusi setengah (*half-res 1/2*) atau seperempat (*quarter-res 1/4*). Ini menghemat bandwidth VRAM sebesar 75% pada resolusi 1080p/1440p.
- Gunakan render target berformat `THREE.HalfFloatType` (16-bit float per channel) daripada 32-bit float penuh, memangkas konsumsi VRAM render target hingga setengahnya.

### CPU Offloading Ryzen 5 5600:
- Update uniform hanya jika nilai berubah. Nilai statis (seperti warna perisai atau skala kisi) tidak boleh di-set ulang setiap frame.
- Menggunakan 1 instance shader material bersama untuk banyak entitas (dishare via `InstancedMesh`) memangkas draw calls dari ratusan menjadi 1 draw call tunggal pada CPU Ryzen 5 5600.

---

## 6. Best Practices
1. **Normalisasi Vektor di Fragment Shader:** Karena interpolasi nilai varying dari vertex ke fragment shader dapat mengurangi panjang vektor, selalu panggil `normalize(vNormal)` di dalam fragment shader untuk mencegah distorsi pencahayaan.
2. **Backface Rendering:** Untuk medan gaya perisai bulat atau tabung, aktifkan `side: THREE.DoubleSide` agar bagian dalam perisai tetap terlihat saat kamera berada di dalam kubah.
3. **Tone Mapping Safety:** Selalu pastikan output warna shader kompatibel dengan post-processing ACES Filmic tone mapping agar warna emisif terang tetap mempertahankan saturasi dan tidak menjadi putih mati (*blown out*).

---

## 7. Referensi Tools
- **The Book of Shaders & Shadertoy:** Laboratorium eksperimen algoritma visual GLSL real-time.
- **RenderDoc & Spector.js:** Alat inspeksi GPU untuk profiling pipeline WebGL shader.
- **Three.js NodeMaterial & ShaderMaterial:** Abstraksi grafis WebGL2 modern.
