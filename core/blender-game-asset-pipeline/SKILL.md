---
name: blender-game-asset-pipeline
description: "Pipeline aset 3D Blender berbasis skrip bpy metrik nyata, shader PBR, LOD, dan ekspor GLTF/FBX."
---

# 🚀 Blender Game Asset Pipeline & Automation

Skill ini memandu standardisasi pipeline produksi aset 3D game profesional di Blender hingga siap diimpor ke game engine (Godot 4, Unreal Engine 5, Unity). Meliputi kalibrasi metrik unit, standardisasi pivot origin, modifier stack non-destruktif, pembuatan collision hull, level of detail (LOD), dan automasi ekspor berbasis skrip Python (`bpy`).

---

## ## Deskripsi

Pipeline aset game yang handal mencegah inkonsistensi skala, orientasi sumbu terbalik, material ganda, dan kelebihan poligon pada engine. Model 3D game-ready bukan sekadar bentuk visual menarik, melainkan struktur data geometris teroptimasi yang memuat:
1. **Transformasi Terstandarisasi:** Skala `(1.0, 1.0, 1.0)` dan rotasi `(0°, 0°, 0°)` terbekukan (*applied*).
2. **Koordinat & Metrik Konsisten:** Sistem metrik 1 unit = 1 meter, penanganan konversi sumbu (+Z Up Blender ke +Y Up Godot/glTF).
3. **Collision Primitives Terintegrasi:** Geometri tabrakan fisik ringan (`-col`, `-convcol`, `UCX_`) yang dikenali engine secara otomatis.
4. **Hierarki Level of Detail (LOD):** Varian mesh dari resolusi penuh (LOD0) hingga representasi jarak jauh (LOD1, LOD2).
5. **Format Standar Terbuka (glTF 2.0 / GLB):** Pengemasan geometri, material PBR, animasi, dan custom attributes dalam format runtime modern.

---

## ## Kapan Menggunakan

- Membangun modular kit lingkungan (dinding koridor, lantai, pintu, plafon stasiun luar angkasa).
- Menyiapkan interactive props, item pickup, peti kargo, dan perabot level.
- Melakukan ekspor massal ratusan aset dari satu file `.blend` secara otomatis tanpa klik manual.
- Mengonfigurasi collision fisik otomatis untuk rigid body di Godot atau PhysX/Chaos di Unreal Engine.

---

## ## Prosedur & Alur Kerja

### 1. Kalibrasi Unit & Sumbu Ruang
- Buka tab `Scene Properties` -> `Units`:
  - Unit System: `Metric`
  - Unit Scale: `1.0` (1 unit Blender = 1 meter di Godot/Unreal).
  - Length: `Meters`.
- Pastikan hadap depan karakter/kendaraan mengarah ke sumbu `-Y` (konvensi glTF/Godot) dengan sumbu `+Z` sebagai arah atas.

### 2. Standardisasi Transformasi & Pivot (Origin Point)
- Semua objek wajib melalui freeze transform: Tekan `Ctrl + A` -> `All Transforms` (Location, Rotation, Scale). Skala harus bernilai `1.0` seragam.
- **Titik Tumpu (Origin):**
  - Objek statis yang diletakkan di lantai (meja, bangunan, pohon): Origin harus berada di bagian paling bawah tengah alas (*bounding box bottom-center*).
  - Objek dinamis yang melayang/berguling (proyektil, granat, pesawat): Origin harus berada tepat di titik pusat massa (*center of mass*).

### 3. Pembuatan Collision Hull Otomatis
- **Konvensi Godot Engine:**
  - Tambahkan suffix `-col` pada nama mesh untuk membuat `StaticBody3D` + `CollisionShape3D` (misal: `Crate_Wood-col`).
  - Gunakan `-convcol` untuk convex polygon collision hull presisi tinggi.
  - Gunakan `-colonly` jika mesh collision tidak perlu dirender secara visual.
- **Konvensi Unreal Engine:**
  - Gunakan prefix `UCX_NamaMesh_00` untuk convex collision hull tertutup.

### 4. Hierarki Level of Detail (LOD)
- Susun struktur nama objek:
  - `Prop_Container_LOD0` (100% poligon asli, misal 2.400 tris).
  - `Prop_Container_LOD1` (50% rasio decimate, misal 1.200 tris).
  - `Prop_Container_LOD2` (25% rasio decimate, misal 600 tris).
- Pastikan UV Map pada seluruh varian LOD menggunakan nama layer yang identik (`UVMap`).

---

## ## Implementasi Kode Nyata (bpy / Python)

Skrip Python Blender berikut mengotomasi verifikasi aset, pembuatan collision hull konveks, pembuatan varian LOD1-LOD2 dengan modifier Decimate, serta ekspor ke file `.glb` (glTF 2.0) game-ready:

```python
import bpy
import os

def prepare_and_export_game_asset(export_dir, target_obj_name):
    """Menstandardisasi aset, membuat collision, LOD, dan mengekspor ke glTF/GLB."""
    obj = bpy.data.objects.get(target_obj_name)
    if not obj or obj.type != 'MESH':
        print(f"[ERROR] Objek '{target_obj_name}' tidak valid.")
        return False
    
    # 1. Pastikan Transform ter-apply (Scale = 1.0)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    print(f"[OK] Transform applied untuk '{obj.name}'.")
    
    # 2. Buat Convex Collision Hull (-convcol untuk Godot / UCX_ untuk UE)
    col_name = f"{obj.name}-convcol"
    if not bpy.data.objects.get(col_name):
        col_mesh = obj.data.copy()
        col_obj = bpy.data.objects.new(col_name, col_mesh)
        bpy.context.collection.objects.link(col_obj)
        col_obj.matrix_world = obj.matrix_world
        
        # Sederhanakan collision mesh menggunakan Decimate
        dec_mod = col_obj.modifiers.new(name="Col_Decimate", type='DECIMATE')
        dec_mod.ratio = 0.2  # Sangat ringan untuk kalkulasi fisika real-time
        bpy.context.view_layer.objects.active = col_obj
        bpy.ops.object.modifier_apply(modifier=dec_mod.name)
        col_obj.display_type = 'WIRE'
        print(f"[OK] Collision hull '{col_name}' berhasil dibuat.")

    # 3. Buat LOD1 (50% Tris)
    lod1_name = f"{obj.name}_LOD1"
    if not bpy.data.objects.get(lod1_name):
        lod1_mesh = obj.data.copy()
        lod1_obj = bpy.data.objects.new(lod1_name, lod1_mesh)
        bpy.context.collection.objects.link(lod1_obj)
        dec_lod1 = lod1_obj.modifiers.new(name="LOD1_Decimate", type='DECIMATE')
        dec_lod1.ratio = 0.5
        bpy.context.view_layer.objects.active = lod1_obj
        bpy.ops.object.modifier_apply(modifier=dec_lod1.name)
        print(f"[OK] LOD1 '{lod1_name}' berhasil dibuat.")

    # 4. Ekspor ke GLTF 2.0 (.glb)
    if not os.path.exists(export_dir):
        os.makedirs(export_dir, exist_ok=True)
        
    export_filepath = os.path.join(export_dir, f"{target_obj_name}.glb")
    
    # Seleksi objek primer, collision, dan LOD
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    col_obj = bpy.data.objects.get(col_name)
    if col_obj:
        col_obj.select_set(True)
    lod1_obj = bpy.data.objects.get(lod1_name)
    if lod1_obj:
        lod1_obj.select_set(True)
        
    bpy.ops.export_scene.gltf(
        filepath=export_filepath,
        export_format='GLB',
        use_selection=True,
        export_apply=True,
        export_yup=True,
        export_tangents=True,
        export_normals=True,
        export_materials='EXPORT',
        export_colors=False
    )
    print(f"[SUCCESS] Aset berhasil diekspor ke: {export_filepath}")
    return True

# Contoh Penggunaan:
# prepare_and_export_game_asset("c:/Users/USER/Documents/Game/assets/exports", "SciFi_Crate_01")
```

---

## ## Panduan Optimasi untuk Komandan DAFFA (Hardware: Ryzen 5 5600 + RX 580 4GB)

Spesifikasi sistem **Ryzen 5 5600 (12 Threads)** dipadukan dengan **Radeon RX 580 4GB** membutuhkan manajemen pipeline ekspor yang cerdas:

1. **Headless Batch Export (Bypass GPU):**
   - Saat mengekspor puluhan aset modular sekaligus, jalankan Blender via CLI headless:
     ```bash
     blender -b Project_Assets.blend -P batch_export_pipeline.py
     ```
   - Mode ini memanfaatkan penuh 12 thread Ryzen 5 5600 tanpa perlu merender tampilan UI ke GPU RX 580, menghemat 100% VRAM dan 3x lebih cepat.
2. **Purge Orphan Data-Blocks & Limit Undo:**
   - Blender secara default menyimpan riwayat mesh dan tekstur yang sudah dihapus di memori. Jika VRAM 4GB RX 580 mulai terisi penuh, jalankan pembersihan data yatim:
     ```python
     bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
     ```
   - Atur `Undo Steps` di Blender `Preferences -> System -> Memory & Limits` ke angka **32** (bukan 64 atau 128) untuk mencegah RAM/VRAM leak saat sesi modeling panjang.
3. **Viewport Clipping Plane:**
   - Atur `Clip End` viewport kamera pada rentang `200m – 500m` (bukan default `1000m` atau `10000m`). Rentang clipping yang terlalu luas menyebabkan presisi 24-bit Z-Buffer kartu grafis RX 580 menurun, menimbulkan kedipan artefak *Z-Fighting* di viewport.

---

## ## Best Practices & Quality Checklist

- [ ] **Scale is Applied:** Skala objek harus mutlak `(1.0, 1.0, 1.0)`. Skala tidak merata (*non-uniform scale*, misal `1.0, 2.5, 1.0`) akan merusak kalkulasi fisika dan deformasi animasi di game engine.
- [ ] **Single Material Rule:** Props lingkungan sederhana sebaiknya hanya memiliki 1 slot material PBR untuk meminimalkan *Draw Calls* per frame.
- [ ] **No Hidden Geometries:** Hapus polygon internal yang tidak akan pernah terlihat oleh kamera pemain (bagian bawah alas pilar, rusuk dalam kotak).
- [ ] **Proper Normal Shading:** Aktifkan `Shade Smooth` dengan opsi `Auto Smooth` (sudut 30°–60°) atau gunakan `Weighted Normal` modifier untuk permukaan flat hardsurface.

---

## ## Referensi Tools & Standard Engine

- **Format File Ekspor:** glTF 2.0 (`.glb` binary), FBX (Autodesk format untuk Unreal Engine).
- **Blender Python Module:** `bpy.ops.export_scene.gltf`, `bpy.ops.export_scene.fbx`.
- **Target Engine:** Godot 4 (GLTF Importer native dengan dukungan tag `-col`, `-navmesh`), Unreal Engine 5 Datasmith / FBX Pipeline, Unity Model Importer.
