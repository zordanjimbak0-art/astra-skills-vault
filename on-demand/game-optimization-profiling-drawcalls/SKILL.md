---
name: game-optimization-profiling-drawcalls
description: "Optimasi performa game tingkat lanjut, pemangkasan draw calls GPU, instanced rendering, level of detail (LOD), frustum & occlusion culling, serta profil alokasi VRAM untuk AMD Radeon RX 580 dan Ryzen 5 5600."
---

# Game Optimization, Profiling & Draw Calls

Skill ini memandu teknik audit performa grafis mendalam (*Game Performance Profiling*), eliminasi hambatan CPU/GPU (*Bottleneck Detection*), penggabungan draw call (*Batching & Instanced Rendering*), sistem LOD (*Level of Detail*), serta strategi pencegahan kebocoran memori pada workstation Komandan DAFFA (AMD Ryzen 5 5600, Radeon RX 580 4GB VRAM, 16GB RAM).

---

## 1. Kapan Menggunakan Skill Ini
Gunakan skill ini ketika:
- Game mengalami penurunan frame rate (*FPS drops*) atau patah-patah (*micro-stuttering*).
- Jumlah *Draw Calls* melampaui 1.500 panggilan per frame yang membebani jalur perintah CPU ke GPU.
- Penggunaan VRAM melebihi batas 4GB RX 580 sehingga memicu spill-over ke sistem RAM (yang menyebabkan drop drastis dari 60 FPS ke 15 FPS).
- Menerapkan Frustum Culling (menyembunyikan objek di luar sudut pandang kamera) dan Occlusion Culling (menyembunyikan objek yang terhalang dinding besar).

---

## 2. Arsitektur Profiling & Aturan Batas Kritis

### A. Budget Kinerja Workstation Komandan
- **Target Frame Time:** $\le 16.6\text{ ms}$ (60 FPS stabil) atau $\le 6.9\text{ ms}$ (144 FPS).
- **Maksimal Draw Calls:** $\le 800 - 1.200$ draw calls per frame untuk Direct3D 11 / WebGL.
- **Budget VRAM Alokasi Aman:** $\le 3.4\text{ GB}$ (Menyisakan 600MB untuk Windows Desktop Window Manager dan driver AMD).
- **Triangle / Polycount Budget:** $\le 1.500.000$ segitiga aktif di dalam frustum kamera.

### B. Tiga Pilar Optimasi GPU Utama
1. **Instanced Rendering:** Merender ribuan objek identik (seperti asteroid, proyektil, pohon, musuh kroco) hanya dengan **1 Draw Call tunggal** menggunakan `THREE.InstancedMesh` atau `glDrawElementsInstanced`.
2. **Texture Atlasing:** Menggabungkan lusinan tekstur kecil menjadi satu lembar tekstur 2048x2048 besar untuk menghindari pergantian material (*material state switching*).
3. **Discrete LOD (Level of Detail):**
   - LOD 0 (< 30m): Model penuh berdetail tinggi (4.000 polygon).
   - LOD 1 (30m - 100m): Model sedang (1.200 polygon).
   - LOD 2 (> 100m): Model kotak/silinder sederhana atau billboard (150 polygon).

---

## 3. Implementasi Kode Nyata (Three.js / WebGL / Instancing Engine)

```javascript
// GamePerformanceGovernor.js - AAA Optimization Engine
class AsteroidFieldOptimizer {
    constructor(scene, count = 2000) {
        this.scene = scene;
        this.count = count;
        this.dummy = new THREE.Object3D();

        // 1 Geometri + 1 Material = 1 Draw Call untuk 2000 Asteroid!
        const geo = new THREE.DodecahedronGeometry(2.0, 1);
        const mat = new THREE.MeshStandardMaterial({
            color: 0x64748b,
            roughness: 0.85,
            metalness: 0.2
        });

        this.instancedMesh = new THREE.InstancedMesh(geo, mat, count);
        this.instancedMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
        this.instancedMesh.castShadow = true;
        this.instancedMesh.receiveShadow = true;

        // Data Transformasi Per-Asteroid
        this.transforms = [];
        for (let i = 0; i < count; i++) {
            const pos = new THREE.Vector3(
                (Math.random() - 0.5) * 600,
                (Math.random() - 0.5) * 300,
                -Math.random() * 800
            );
            const rotSpeed = new THREE.Vector3(
                (Math.random() - 0.5) * 0.02,
                (Math.random() - 0.5) * 0.02,
                (Math.random() - 0.5) * 0.02
            );
            const scale = 0.5 + Math.random() * 2.5;

            this.transforms.push({ pos, rot: new THREE.Euler(), rotSpeed, scale });

            this.dummy.position.copy(pos);
            this.dummy.scale.set(scale, scale, scale);
            this.dummy.updateMatrix();
            this.instancedMesh.setMatrixAt(i, this.dummy.matrix);
        }

        this.instancedMesh.instanceMatrix.needsUpdate = true;
        this.scene.add(this.instancedMesh);
    }

    update() {
        for (let i = 0; i < this.count; i++) {
            const t = this.transforms[i];
            t.rot.x += t.rotSpeed.x;
            t.rot.y += t.rotSpeed.y;

            this.dummy.position.copy(t.pos);
            this.dummy.rotation.copy(t.rot);
            this.dummy.scale.set(t.scale, t.scale, t.scale);
            this.dummy.updateMatrix();

            this.instancedMesh.setMatrixAt(i, this.dummy.matrix);
        }
        this.instancedMesh.instanceMatrix.needsUpdate = true;
    }
}

// Real-Time Diagnostic Performance Monitor
class PerformanceHUD {
    constructor(renderer) {
        this.renderer = renderer;
        this.lastTime = performance.now();
        this.frames = 0;
        this.fps = 60;
    }

    tick() {
        this.frames++;
        const now = performance.now();
        if (now - this.lastTime >= 1000) {
            this.fps = this.frames;
            this.frames = 0;
            this.lastTime = now;

            const info = this.renderer.info;
            console.log(
                `[PERF AUDIT] FPS: ${this.fps} | ` +
                `Draw Calls: ${info.render.calls} | ` +
                `Triangles: ${info.render.triangles} | ` +
                `Textures: ${info.memory.textures} | ` +
                `Geometries: ${info.memory.geometries}`
            );
        }
    }
}
```

---

## 4. Panduan Khusus Workstation Komandan (Ryzen 5 5600 + RX 580)
- **Driver AMD Adrenalin Shader Cache:**
  - Jangan membersihkan cache shader DirectX/Vulkan secara berulang kecuali ada bug tekstur. Kompilasi shader pertama kali (*shader pipeline hitch*) adalah penyebab utama stuttering game modern.
- **Garbage Collection Optimization:**
  - Hindari membuat objek vector baru `new THREE.Vector3()` di dalam loop per frame `updateSimulation()`. Gunakan vektor global reusable (*temporary dummy vectors*) untuk menjaga thread JavaScript bebas dari jeda GC.
