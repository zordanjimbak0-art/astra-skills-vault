---
name: blender-procedural-modeling
description: "Pemodelan prosedural Blender menggunakan Geometry Nodes."
---

# 🧊 Blender Procedural Modeling & Geometry Nodes

Skill ini memandu agen AI dalam menciptakan geometri 3D prosedural non-destruktif, lanskap dinamis, sebaran instancing, shader material berbasis node, serta automasi pipeline pemodelan menggunakan Python API (`bpy`) di Blender.

## ## Deskripsi
Pemodelan prosedural di Blender modern berpusat pada sistem Geometry Nodes berbasis *Fields* dan *Simulation Zones*, yang menggantikan pemodelan manual tradisional untuk aset yang memerlukan skalabilitas, variasi parametrik tak terbatas, dan automasi.

Keahlian ini mencakup:
- **Geometry Nodes Fields Architecture:** Manipulasi kurva (Curves), mesh primitif, sebaran titik (Distribute Points on Faces), dan instancing (Instance on Points).
- **Sistem Atribut & Vektor Matematika:** Deformasi geometri berbasis fungsi matematika, noise textures (Perlin, Voronoi, Musgrave), dan proximity detection (`Geometry Proximity`).
- **Shader Node Procedural:** Pembuatan tekstur material realistis tanpa unwrapping UV manual melalui Triplanar Mapping, Object Coordinates, dan ColorRamps.
- **Python Scripting (`bpy`):** Automasi pembuatan node tree, eksekusi batch modifier, dan ekspor aset 3D otomatis.

## ## Kapan Menggunakan
- Pembuatan lanskap alam prosedural (terrain pegunungan, lembah, formasi batuan batuan, dan sistem sungai).
- Sebaran vegetasi dan lingkungan (foliage, hutan lebat, rerumputan acak dengan variasi rotasi dan skala realistis).
- Aset arsitektur parametrik (bangunan bertingkat dinamis, jembatan, tangga berputar, railing, dan sistem perpipaan kota).
- Generative art, motion design sci-fi HUD, dan partikel animasi abstrak.
- Pipeline game asset creation: generasi Level of Detail (LOD) otomatis dan mesh baking sebelum diekspor ke Unreal Engine atau Godot.

## ## Prosedur

### 1. Inisialisasi Geometry Nodes Modifier
- Tambahkan modifier Geometry Nodes ke objek dasar:
  ```python
  import bpy

  obj = bpy.context.active_object
  modifier = obj.modifiers.new(name="AstraProcedural", type='NODES')
  node_group = bpy.data.node_groups.new(name="AstraGeoTree", type='GeometryNodeTree')
  modifier.node_group = node_group
  ```

### 2. Membangun Node Graph Deformasi Prosedural
- Susun alur input-proses-output:
  1. **Input Geometri:** Hubungkan socket `Group Input` ke node transformasi atau primitive generator (misal: `Grid` atau `Mesh Line`).
  2. **Noise Displacement:** Hubungkan `Set Position` node. Masukkan `Noise Texture` (tipe 3D/4D) ke dalam `Vector Math (Multiply)` untuk mengontrol ketinggian offset pada sumbu Z, lalu masukkan ke socket `Offset`.
  3. **Normal Recalculation:** Jika terjadi deformasi ekstrem, gunakan `Set Mesh Normal` atau triangulate untuk menjaga kelancaran shading.

### 3. Instancing Vegetasi & Scatter System
- Untuk menyebarkan objek (batu, pohon, rumput) di atas permukaan:
  - Hubungkan permukaan ke node `Distribute Points on Faces` (gunakan mode `Poisson Disk` untuk menghindari tumpang tindih dengan mengatur `Distance Min`).
  - Sambungkan output ke node `Instance on Points`.
  - Pasang node `Random Value (Vector)` ke input `Rotation` (rotasi acak pada sumbu Z) dan `Random Value (Float)` ke input `Scale` agar sebaran terlihat alami.
  - Masukkan koleksi objek variasi ke input `Instance` menggunakan node `Collection Info` dengan centang `Separate Children` dan `Reset Children`.

### 4. Expose Parameter ke Modifier Panel
- Tarik socket parameter internal (seperti `Density Min`, `Displacement Height`, `Seed`, `Noise Scale`) langsung ke socket kosong pada node `Group Input`.
- Hal ini memungkinkan user memodifikasi nilai parameter di tab modifier properties tanpa perlu membuka node editor.

### 5. Baking dan Realisasi Geometri untuk Game Engine
- Tambahkan node `Realize Instances` sebelum `Group Output` bila data instance perlu digabungkan menjadi satu kesatuan mesh statis untuk ekspor file `.fbx` atau `.gltf`.
- Terapkan operator konversi: `bpy.ops.object.modifier_apply(modifier="AstraProcedural")`.

## ## Best Practices
1. **Gunakan Poisson Disk untuk Instancing:** Hindari mode Random mentah saat menyebarkan instance objek agar tidak ada dua objek yang saling tembus/bertabrakan secara canggung.
2. **Hati-hati dengan Realize Instances:** Node `Realize Instances` mengonversi instanced geometry menjadi jutaan poligon unik di memori RAM, yang dapat menyebabkan lag ekstrem. Gunakan hanya di akhir pipeline saat baking ekspor.
3. **Posisikan Pivot / Origin di Dasar:** Pastikan setiap objek yang di-instance memiliki titik pivot (origin) tepat di titik kontak dasar (tanah), bukan di titik tengah mesh.
4. **Bersihkan Node Graph:** Manfaatkan frame grouping (`Ctrl + J`) dan label deskriptif pada setiap section node network agar mudah diaudit.

## ## Referensi Tools
- **Blender (Versi 3.6 LTS / 4.x+):** Software 3D open-source utama dengan engine Geometry Nodes mutakhir.
- **`bpy` (Blender Python API):** Modul Python untuk mengontrol semua aspek scene, data-block, dan operator.
- **Node Wrangler Add-on:** Add-on resmi bawaan untuk preview cepat node (`Ctrl + Shift + Click`) dan automasi pemetaan socket.
- **Bagapie Modifier / Geo-Scatter:** Referensi arsitektur geometry nodes tingkat industri.
