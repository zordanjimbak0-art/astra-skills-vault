---
name: modular-level-design-kitbash
description: "Perancangan level modular kitbash (lorong sci-fi, stasiun antariksa, arena tempur), grid snapping, trim sheets, dan collision generation."
---

# 🏗️ Modular Level Design & Kitbash Engineering

Modul keahlian khusus ini membekali agen AI arsitektur **DAFFA AI / ASTRA** dengan metodologi perancangan lingkungan 3D tingkat industri berbasis komponen modular (*kitbash*), arsitektur *snap-to-grid*, teknik pemetaan tekstur *trim sheets*, serta otomatisasi kalkulasi fisika tabrakan (*collision generation*).

---

## 1. Deskripsi
Desain level modular adalah proses merakit dunia game yang luas, kompleks, dan terperinci menggunakan pustaka komponen geometri 3D yang dapat digunakan berulang kali (*reusable kit assets*). Dalam skenario fiksi ilmiah (sci-fi), hangar luar angkasa, stasiun orbit, dan koridor bunker futuristik dibangun menggunakan set modular:
- **Snap-to-Grid Architecture:** Penyusunan modul dinding, lantai, langit-langit, dan pintu pada kelipatan unit standar (misal: grid 2 meter atau 4 meter).
- **Trim Sheets & Decal Systems:** Teknik tekstur di mana satu atlas tekstur horizontal/vertikal memetakan seluruh detail panel baja, pipa pendingin, kisi ventilasi, dan lampu strip ke ratusan mesh berbeda tanpa perlu *unique unwrapping*.
- **Mesh Merging & GPU Instancing:** Penggabungan geometri statis dan instansiasi modul berulang untuk memangkas ribuan *draw calls* menjadi hitungan jari.
- **Automated Collision Mesh Generation:** Pembentukan collider sederhana (AABB box atau simplified convex hull) yang terpisah dari geometri visual tinggi poligon.

---

## 2. Kapan Menggunakan
- Membangun koridor stasiun luar angkasa, pangkalan militer sci-fi, atau arena pertempuran antariksa berskala masif dengan cepat dan terstruktur.
- Mempertahankan konsistensi visual arsitektur dan proporsi skala karakter di seluruh level game.
- Menghemat konsumsi memori VRAM GPU dan meminimalkan waktu pemuatan (*loading time*) aset game.
- Membutuhkan sistem level prosedural atau level editor berbasis grid (*tilemap 3D*) yang dapat dimuat secara dinamis melalui data array JSON.

---

## 3. Prosedur & Alur Kerja
1. **Penetapan Standar Metrik & Grid (Metric Standard):**
   - Tetapkan skala grid patokan (misal: 1 grid unit = 4.0m panjang, 3.5m tinggi plafon, 0.2m tebal dinding, 2.4m tinggi pintu).
   - Pastikan titik poros (*pivot point*) setiap modul kitbash berada tepat di sudut grid snap atau pusat rotasi (0, 0, 0) agar rotasi 90°, 180°, dan 270° selalu presisi tanpa celah (*light leaks*).
2. **Perancangan Kit Pustaka Komponen (Kitbash Library):**
   - Buat variasi modul: `Wall_Straight`, `Wall_Corner_90`, `Wall_Doorway`, `Floor_Tile`, `Ceiling_Grate`, `Pillar_Support`.
3. **Penyelarasan Trim Sheet UV:**
   - Bentangkan UV face modul secara lurus (*straighten UV*) dan posisikan di atas strip tekstur trim sheet material (PBR Normal, Roughness, Metalness, Emissive).
4. **Penyusunan Data Level (Level Matrix Parser):**
   - Representasikan denah lantai dalam struktur data matriks 2D atau 3D berisi kode tipe modul dan sudut rotasi.
5. **Batching & Collider Synthesis:**
   - Kelompokkan modul identik ke dalam `InstancedMesh` per jenis material.
   - Buat kotak tabrakan (*Physics Collision Box*) untuk dinding dan rintangan untuk mesin fisika game.

---

## 4. Implementasi Kode Nyata (JavaScript / Three.js Modular Level Builder with Instancing & Collision)

Berikut kode modular level generator berbasis grid JSON yang mengelompokkan modul dinding dan lantai ke dalam `InstancedMesh` serta mengekstrak data tabrakan AABB:

```javascript
import * as THREE from 'three';

export class ModularLevelBuilder {
  constructor(scene, gridSize = 4.0) {
    this.scene = scene;
    this.gridSize = gridSize;
    this.colliders = []; // Koleksi AABB Box untuk physics detection

    // Pustaka prototipe geometri kitbash modular
    this.kits = {
      floor: new THREE.BoxGeometry(gridSize, 0.2, gridSize),
      wall: new THREE.BoxGeometry(gridSize, 3.5, 0.4),
      pillar: new THREE.BoxGeometry(0.8, 3.5, 0.8)
    };

    // Shared material menggunakan simulasi Trim Sheet sci-fi
    this.sharedMaterial = new THREE.MeshStandardMaterial({
      color: 0x2a313d,
      roughness: 0.35,
      metalness: 0.85
    });
  }

  /**
   * Membaca matriks level dan menginstansiasi geometri secara optimal
   * 0: Kosong, 1: Lantai, 2: Dinding Utara, 3: Dinding Timur, 4: Pilar
   */
  buildFromLayout(layoutMatrix) {
    const counts = { floor: 0, wall: 0, pillar: 0 };

    // 1. Pre-pass: Hitung jumlah instans per jenis modul
    for (let z = 0; z < layoutMatrix.length; z++) {
      for (let x = 0; x < layoutMatrix[z].length; x++) {
        const cell = layoutMatrix[z][x];
        if (cell === 1) counts.floor++;
        else if (cell === 2 || cell === 3) counts.wall++;
        else if (cell === 4) counts.pillar++;
      }
    }

    // 2. Buat InstancedMesh untuk masing-masing tipe modul (Hanya 3 Draw Calls total!)
    const instancedFloors = new THREE.InstancedMesh(this.kits.floor, this.sharedMaterial, counts.floor);
    const instancedWalls = new THREE.InstancedMesh(this.kits.wall, this.sharedMaterial, counts.wall);
    const instancedPillars = new THREE.InstancedMesh(this.kits.pillar, this.sharedMaterial, counts.pillar);

    let idxFloor = 0;
    let idxWall = 0;
    let idxPillar = 0;

    const dummy = new THREE.Object3D();

    // 3. Masukkan transformasi posisi & rotasi ke buffer instance matrix
    for (let z = 0; z < layoutMatrix.length; z++) {
      for (let x = 0; x < layoutMatrix[z].length; x++) {
        const cell = layoutMatrix[z][x];
        const worldX = x * this.gridSize;
        const worldZ = z * this.gridSize;

        if (cell === 1) { // Lantai
          dummy.position.set(worldX, -0.1, worldZ);
          dummy.rotation.set(0, 0, 0);
          dummy.updateMatrix();
          instancedFloors.setMatrixAt(idxFloor++, dummy.matrix);
        } else if (cell === 2) { // Dinding Horizontal (Utara/Selatan)
          dummy.position.set(worldX, 1.75, worldZ);
          dummy.rotation.set(0, 0, 0);
          dummy.updateMatrix();
          instancedWalls.setMatrixAt(idxWall++, dummy.matrix);

          // Daftarkan kotak tabrakan fisika (AABB Collision)
          this.colliders.push(new THREE.Box3().setFromCenterAndSize(
            new THREE.Vector3(worldX, 1.75, worldZ),
            new THREE.Vector3(this.gridSize, 3.5, 0.4)
          ));
        } else if (cell === 3) { // Dinding Vertikal (Timur/Barat - Rotasi 90 derajat)
          dummy.position.set(worldX, 1.75, worldZ);
          dummy.rotation.set(0, Math.PI * 0.5, 0);
          dummy.updateMatrix();
          instancedWalls.setMatrixAt(idxWall++, dummy.matrix);

          this.colliders.push(new THREE.Box3().setFromCenterAndSize(
            new THREE.Vector3(worldX, 1.75, worldZ),
            new THREE.Vector3(0.4, 3.5, this.gridSize)
          ));
        } else if (cell === 4) { // Pilar Sudut
          dummy.position.set(worldX, 1.75, worldZ);
          dummy.rotation.set(0, 0, 0);
          dummy.updateMatrix();
          instancedPillars.setMatrixAt(idxPillar++, dummy.matrix);

          this.colliders.push(new THREE.Box3().setFromCenterAndSize(
            new THREE.Vector3(worldX, 1.75, worldZ),
            new THREE.Vector3(0.8, 3.5, 0.8)
          ));
        }
      }
    }

    instancedFloors.instanceMatrix.needsUpdate = true;
    instancedWalls.instanceMatrix.needsUpdate = true;
    instancedPillars.instanceMatrix.needsUpdate = true;

    this.scene.add(instancedFloors);
    this.scene.add(instancedWalls);
    this.scene.add(instancedPillars);

    console.log(`[ModularLevel] Level spawned! Total Colliders: ${this.colliders.length}`);
  }

  checkCollision(entityBoundingBox) {
    for (let i = 0; i < this.colliders.length; i++) {
      if (this.colliders[i].intersectsBox(entityBoundingBox)) {
        return true; // Terjadi benturan fisik
      }
    }
    return false;
  }
}
```

---

## 5. Panduan Optimasi untuk Komandan DAFFA (Hardware: Ryzen 5 5600 + RX 580 4GB)

### Mitigasi Bottleneck Draw Call & VRAM RX 580 4GB:
- **Draw Call Batching:** Jika level memiliki 2.000 modul dinding dan lantai yang dirender sebagai mesh terpisah, GPU RX 580 akan mengalami *pipeline stall* parah di sisi driver WebGL / DirectX. Dengan teknik `THREE.InstancedMesh` di atas, 2.000 objek dirender hanya dengan **3 Draw Calls**, berjalan mulus di 144 FPS.
- **Konservasi VRAM dengan Trim Sheets:** Menggunakan 1 Trim Sheet PBR (Albedo, Normal, Roughness, Emissive) berukuran 2048×2048 hanya menghabiskan sekitar **21 MB VRAM**. Hindari pembuatan tekstur individual per-ruangan yang dapat dengan cepat menghabiskan 4GB VRAM RX 580.
- **Occlusion & Frustum Culling:** Untuk interior koridor berliku, terapkan sistem ruangan / portal culling sederhana agar GPU tidak perlu memproses poligon di balik dinding tertutup.

### Komputasi Spatial Hash pada CPU Ryzen 5 5600:
- Prosesor Ryzen 5 5600 memiliki L3 Cache 32MB super cepat. Untuk puluhan ribu pemeriksaan tabrakan (*collision detection*), jangan gunakan pencarian linear $O(N)$ ke semua collider.
- Gunakan **Spatial Hash Grid 2D**: Petakan collider ke dalam ember sel grid `hash = (floor(x / gridSize) << 16) ^ floor(z / gridSize)`. Karakter hanya memeriksa tabrakan dengan 4 sel tetangga terdekat, memangkas waktu komputasi fisika CPU menjadi $< 0.05\text{ ms}$.

---

## 6. Best Practices
1. **Zero Seam Alignment:** Selalu gunakan vertex snapping di Blender/editor 3D sebelum mengekspor aset kitbash. Celah sekecil 0.001 unit dapat menyebabkan garis cahaya bocor (*light leaking*) saat shadow mapping aktif.
2. **Weighted Normals:** Aktifkan *Weighted Normal Modifier* pada geometri modular di Blender. Ini menghasilkan tampilan permukaan bevel melengkung halus yang memantulkan specular cahaya indah tanpa perlu menambah poligon bevel ekstra.
3. **Decal Placement:** Gunakan *deferred decals* atau geometri planar tipis dengan offset normal $+0.005$ untuk detail noda oli, tanda bahaya sci-fi, atau bekas tembakan agar tidak terjadi *Z-fighting*.

---

## 7. Referensi Tools
- **Blender 3D:** Pemodelan kitbash modular, Bevel Modifier, dan pemetaan UV Trim Sheets.
- **TrenchBroom / KenShape:** Prototyping level modular dan greyboxing cepat.
- **Three.js BufferGeometryUtils:** Penggabungan geometri statis (*mesh merging*).
- **Jolt Physics / Rapier:** Engine fisika modern berkecepatan tinggi untuk kalkulasi collision mesh kompleks.
