---
name: game-vfx-particle-systems
description: "Perancangan efek visual (VFX) game aksi & sci-fi, sistem partikel GPU, laser trails, ledakan shockwave, dan plasma thruster effects."
---

# 🌌 Game VFX & GPU Particle Systems

Modul keahlian komprehensif ini membekali agen AI arsitektur **DAFFA AI / ASTRA** dengan kemampuan merancang, memprogram, dan mengoptimalkan sistem efek visual (VFX) modern real-time berbasis GPU instancing, vertex displacement, dan procedural visual dynamics untuk game aksi dan sci-fi.

---

## 1. Deskripsi
Sistem VFX modern mengalihkan beban simulasi visual dari CPU ke kartu grafis (GPU) melalui teknik *GPU Instancing*, *Point Sprites*, atau *Transform Feedback/Compute Shaders*. Efek visual sci-fi mencakup:
- **Laser & Plasma Projectile Trails:** Ribuan partikel jejak cahaya dinamis yang melengkung mengikuti kecepatan peluru.
- **Radial Shockwave Explosions:** Distorsi gelombang kejut multi-fase (inti bola api, cincin ekspansi cepat, serpihan bara api melayang, dan asap disipatif).
- **Plasma Jet Exhaust / Thrusters:** Pancaran gas terionisasi berkecepatan tinggi dengan efek denyut frekuensi tinggi (shock diamonds).
- **Shield Impact Ripples:** Partikel energi terdispersi saat medan gaya perisai menyerap benturan proyektil.

---

## 2. Kapan Menggunakan
- Menghadirkan respon visual berdaya ledak tinggi (*game feel & juice*) pada tembakan proyektil, ledakan kendaraan/pesawat, dan dorongan mesin jet.
- Membutuhkan puluhan ribu hingga ratusan ribu partikel aktif secara bersamaan tanpa mengorbankan framerate 60–144 FPS.
- Menggantikan sistem partikel berbasis CPU (yang memicu lonjakan Garbage Collection pada JavaScript/Three.js) menjadi sistem partikel GPU instancing tanpa alokasi memori per-frame.
- Mengatur blending dinamis antara material energi berpijar (*Additive Blending*) dan material partikel pekat (*Alpha Blending*).

---

## 3. Prosedur & Alur Kerja
1. **Perancangan Siklus Hidup Partikel (Particle Lifecycle):**
   - Tentukan parameter dasar: `spawnTime`, `lifetime`, `initialVelocity`, `acceleration/drag`, `startColor`, `endColor`, dan `scaleCurve`.
2. **Setup Geometri Instanced Buffer:**
   - Gunakan geometri quad sederhana (2 segitiga / 4 vertex) sebagai basis instanced mesh.
   - Siapkan `InstancedBufferAttribute` untuk data per-partikel: `aOffset` (posisi awal), `aVelocity` (kecepatan gerak), `aBirth` (waktu lahir partikel), dan `aLife` (durasi hidup).
3. **Penyusunan Vertex Shader Dinamis:**
   - Evaluasi posisi partikel langsung di GPU: pos(t) = pos_0 + v_0 * dt + 0.5 * a * dt^2.
   - Terapkan rotasi billboard menghadap kamera (*Camera-facing Billboard*) pada level vertex shader.
4. **Fragment Shader & Color Ramp Evaluation:**
   - Hitung normalisasi usia partikel: `progress = (uTime - birth) / duration`.
   - Transisikan warna dari pijaran energi inti (*high-temperature plasma*) ke kepulan dingin dan redup sebelum menghilang.
5. **Manajemen Emitter & Ring Buffer:**
   - Implementasikan *Circular Ring Buffer* pada CPU untuk mengisi slot partikel yang kedaluwarsa tanpa perlu `splice()` atau re-alokasi array memori.

---

## 4. Implementasi Kode Nyata (Three.js & Custom GLSL GPU Particle System)

Berikut implementasi nyata sistem partikel GPU instanced shockwave & plasma sparks yang dapat langsung dijalankan pada WebGL / Three.js:

```javascript
import * as THREE from 'three';

export class GPUParticleSystem {
  constructor(scene, maxParticles = 30000) {
    this.maxParticles = maxParticles;
    this.currentIndex = 0;
    this.scene = scene;

    // 1. Base Geometry: Quad Billboard
    const baseGeo = new THREE.PlaneGeometry(1, 1);
    this.geometry = new THREE.InstancedBufferGeometry();
    this.geometry.index = baseGeo.index;
    this.geometry.attributes.position = baseGeo.attributes.position;
    this.geometry.attributes.uv = baseGeo.attributes.uv;

    // 2. Instanced Attributes (Alokasi memori tetap, zero GC)
    this.offsets = new Float32Array(maxParticles * 3);
    this.velocities = new Float32Array(maxParticles * 3);
    this.lifetimes = new Float32Array(maxParticles * 2); // [birthTime, duration]
    this.colors = new Float32Array(maxParticles * 4);    // [r, g, b, scale]

    this.geoOffset = new THREE.InstancedBufferAttribute(this.offsets, 3).setUsage(THREE.DynamicDrawUsage);
    this.geoVelocity = new THREE.InstancedBufferAttribute(this.velocities, 3).setUsage(THREE.DynamicDrawUsage);
    this.geoLifetime = new THREE.InstancedBufferAttribute(this.lifetimes, 2).setUsage(THREE.DynamicDrawUsage);
    this.geoColor = new THREE.InstancedBufferAttribute(this.colors, 4).setUsage(THREE.DynamicDrawUsage);

    this.geometry.setAttribute('aOffset', this.geoOffset);
    this.geometry.setAttribute('aVelocity', this.geoVelocity);
    this.geometry.setAttribute('aLifetime', this.geoLifetime);
    this.geometry.setAttribute('aColorScale', this.geoColor);

    // 3. GLSL Shaders
    this.material = new THREE.ShaderMaterial({
      transparent: true,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
      uniforms: {
        uTime: { value: 0.0 },
        uGravity: { value: new THREE.Vector3(0, -4.5, 0) }
      },
      vertexShader: `
        uniform float uTime;
        uniform vec3 uGravity;

        attribute vec3 aOffset;
        attribute vec3 aVelocity;
        attribute vec2 aLifetime;    // x: birthTime, y: duration
        attribute vec4 aColorScale;  // rgb: color, a: scale

        varying vec2 vUv;
        varying vec4 vColor;
        varying float vAge;

        void main() {
          vUv = uv;
          float birth = aLifetime.x;
          float duration = aLifetime.y;
          float elapsed = uTime - birth;

          // Culling partikel mati di vertex shader
          if (elapsed < 0.0 || elapsed > duration) {
            gl_Position = vec4(2.0, 2.0, 2.0, 1.0); // Di luar clip-space
            return;
          }

          vAge = elapsed / duration;
          vColor = vec4(aColorScale.rgb, 1.0 - smoothstep(0.7, 1.0, vAge));

          // Kalkulasi fisika partikel di GPU
          vec3 currentPos = aOffset + (aVelocity * elapsed) + (0.5 * uGravity * elapsed * elapsed);

          // Camera-facing billboard transformation
          vec4 mvPosition = modelViewMatrix * vec4(currentPos, 1.0);
          float currentScale = aColorScale.w * (1.0 - vAge * 0.5);
          mvPosition.xy += (position.xy * currentScale);

          gl_Position = projectionMatrix * mvPosition;
        }
      `,
      fragmentShader: `
        varying vec2 vUv;
        varying vec4 vColor;
        varying float vAge;

        void main() {
          // Bentuk lingkaran halus berpijar (Soft radial glow)
          float dist = distance(vUv, vec2(0.5));
          if (dist > 0.5) discard;

          float glow = exp(-dist * 6.0);
          float ring = smoothstep(0.48, 0.45, dist);

          vec3 finalRgb = mix(vec3(1.0, 0.9, 0.5), vColor.rgb, vAge);
          gl_FragColor = vec4(finalRgb * glow, vColor.a * ring * glow);
        }
      `
    });

    this.mesh = new THREE.Mesh(this.geometry, this.material);
    this.mesh.frustumCulled = false;
    this.scene.add(this.mesh);
  }

  emitExplosion(origin, count = 500, color = [1.0, 0.4, 0.1], maxSpeed = 15.0) {
    const now = this.material.uniforms.uTime.value;
    for (let i = 0; i < count; i++) {
      const idx = (this.currentIndex % this.maxParticles);
      const i3 = idx * 3;
      const i2 = idx * 2;
      const i4 = idx * 4;

      this.offsets[i3] = origin.x;
      this.offsets[i3 + 1] = origin.y;
      this.offsets[i3 + 2] = origin.z;

      // Distribusi arah acak pada bola (Sphere random distribution)
      const theta = Math.random() * Math.PI * 2.0;
      const phi = Math.acos(Math.random() * 2.0 - 1.0);
      const speed = (0.3 + Math.random() * 0.7) * maxSpeed;

      this.velocities[i3] = Math.sin(phi) * Math.cos(theta) * speed;
      this.velocities[i3 + 1] = Math.sin(phi) * Math.sin(theta) * speed + 2.0;
      this.velocities[i3 + 2] = Math.cos(phi) * speed;

      this.lifetimes[i2] = now;
      this.lifetimes[i2 + 1] = 0.8 + Math.random() * 1.2; // Durasi 0.8 - 2.0 detik

      this.colors[i4] = color[0];
      this.colors[i4 + 1] = color[1];
      this.colors[i4 + 2] = color[2];
      this.colors[i4 + 3] = 0.4 + Math.random() * 0.6; // Scale ukuran

      this.currentIndex++;
    }

    // Tandai buffer butuh sinkronisasi parsial ke VRAM
    this.geoOffset.needsUpdate = true;
    this.geoVelocity.needsUpdate = true;
    this.geoLifetime.needsUpdate = true;
    this.geoColor.needsUpdate = true;
  }

  update(delta) {
    this.material.uniforms.uTime.value += delta;
  }
}
```

---

## 5. Panduan Optimasi untuk Komandan DAFFA (Hardware: Ryzen 5 5600 + RX 580 4GB)
Sistem Komandan DAFFA memiliki prosesor 6-core/12-thread tangguh (**Ryzen 5 5600**) dan kartu grafis arsitektur Polaris 20 (**AMD Radeon RX 580 4GB GDDR5**). Karakteristik hardware ini menentukan strategi optimasi berikut:

### Mitigasi Overdraw & Fillrate RX 580 4GB:
- Arsitektur Polaris sangat sensitif terhadap **Pixel Fillrate Bottleneck** akibat *transparent overdraw* masif. Hindari menumpuk ratusan billboard partikel besar berukuran penuh layar di tempat yang sama.
- Selalu gunakan `depthWrite: false` dan gabungkan partikel transparan dengan `blending: THREE.AdditiveBlending` untuk proyektil energi.
- Atur ukuran partikel quad agar mengecil (*scale down*) seiring melambatnya kecepatan, mencegah pengisian pixel berlebih (*fill wasting*).

### Pemanfaatan Bandwidth VRAM GDDR5 4GB:
- Simpan seluruh geometri partikel dalam 1 `InstancedBufferGeometry`. Maksimal 30.000–60.000 partikel instanced hanya memakan memori buffer sekitar **1.5–3 MB VRAM**, menjaga headroom VRAM 4GB tetap longgar untuk tekstur game utama.
- Hindari pembuatan tekstur partikel individual berukuran 4K. Gunakan 1 lembar **VFX Atlas Sprite Sheet berukuran 1024×1024** (format kompresi BC3/DXT5 atau WebP) untuk semua variasi ledakan, debu, dan percikan.

### Penjadwalan CPU Ryzen 5 5600:
- Gunakan skema **Zero Allocation per Frame**: Array buffer `Float32Array` dialokasikan di awal (*pre-allocated*). Jangan pernah memanggil `new Float32Array()` atau `array.push()` di dalam render loop.
- Simulasi fisika proyektil (gravitasi dan pergerakan) 100% diproses oleh GPU Vertex Shader. CPU hanya memperbarui `uniform float uTime`, membebaskan 12 threads CPU untuk game logic dan navigasi musuh.

---

## 6. Best Practices
1. **Camera Distance Culling (LOD):** Matikan emitter partikel kecil jika jarak proyektil atau ledakan melebihi 150 unit dari kamera pemain.
2. **Shockwave Ring Shader:** Jangan gunakan partikel terpisah untuk cincin ledakan; gunakan mesh lingkaran tunggal dengan custom polar-coordinate shockwave shader.
3. **Thresholding Emission:** Batasi frekuensi spawn percikan proyektil saat senjata menembak dalam mode *rapid fire* (cukup emit 1 jejak partikel setiap 2–3 frame).
4. **Clean Disposal:** Selalu panggil `geometry.dispose()` dan `material.dispose()` saat level game berganti untuk mencegah kebocoran VRAM pada GPU.

---

## 7. Referensi Tools
- **Three.js InstancedMesh & ShaderMaterial:** Framework rendering WebGL utama.
- **Krita / Photoshop VFX Brush:** Pembuatan texture atlas percikan dan distorsi partikel.
- **RenderDoc & Spector.js:** Alat inspeksi WebGL draw calls dan analisis overdraw shader pada GPU RX 580.
- **Godot Engine GPUParticles3D:** Komparasi arsitektur partikel kurva GPU.
