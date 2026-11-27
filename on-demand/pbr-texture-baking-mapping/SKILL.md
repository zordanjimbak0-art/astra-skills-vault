---
name: pbr-texture-baking-mapping
description: "Baking tekstur PBR industri (Normal map, AO, Curvature, Roughness, Metalness), UV unwrapping tanpa distorsi, texel density, dan texture packing."
---

# 🎨 PBR Texture Baking, UV Mapping & Channel Packing

Skill ini memandu alur kerja lengkap pembuatan peta tekstur Physically Based Rendering (PBR), unwrap UV bebas distorsi, standardisasi texel density, proyeksi baking detail geometris (High-Poly ke Low-Poly), serta pengemasan kanal tekstur (Channel Packing / ORM) untuk efisiensi komputasi shader game real-time.

---

## ## Deskripsi

Teknologi PBR memisahkan karakteristik optik permukaan material menjadi komponen fisik: warna dasar (*Albedo/BaseColor*), kekasaran mikroskopis (*Roughness*), konduktivitas elektrik (*Metallic*), oklusi cahaya sekitar (*Ambient Occlusion*), dan deviasi vektor pantulan cahaya (*Normal Map*).

Baking adalah proses memproyeksikan detail jutaan poligon hasil pahatan sculpt (seperti goresan logam, baut, jahitan kain, dan pori-pori kulit) ke dalam tekstur 2D yang menempel pada model low-poly. Agar hasil baking akurat tanpa artefak bayangan hitam atau robek:
1. **UV Unwrapping Presisi:** Setiap pulau UV (*UV Island*) harus memiliki margin yang cukup dan bebas peregangan (*stretch*).
2. **Aturan Hard Edge = UV Seam:** Setiap rusuk tajam (*sharp edge*) pada model low-poly **WAJIB** menjadi garis potong UV (*UV seam*) guna menghindari artefak gradien normal yang cacat.
3. **Texel Density Terstandarisasi:** Rasio piksel per meter dunia nyata harus seragam di seluruh aset agar ketajaman visual konsisten.
4. **Channel Packing (ORM):** Menggabungkan 3 peta grayscale (AO, Roughness, Metallic) ke dalam 1 file tekstur RGB untuk memangkas pemakaian VRAM hingga 66%.

---

## ## Kapan Menggunakan

- Memindahkan detail model high-poly (sculpt 2–8 juta poligon) ke mesh game-ready (5.000–30.000 poligon).
- Mempersiapkan material untuk engine modern seperti Godot 4 (`StandardMaterial3D` ORM Mode) atau Unreal Engine 5.
- Menghilangkan distorsi UV pada model hard-surface atau organic characters.
- Mengompresi jumlah pembacaan tekstur (*texture sampler calls*) pada GPU shader.

---

## ## Prosedur & Alur Kerja

### 1. Seam Placement & Distortion-Free UV Unwrapping
- Tandai UV Seam (`Ctrl + E` -> `Mark Seam`) pada lekukan tersembunyi (lipatan baju, bagian bawah prop, sambungan mekanikal).
- Pastikan semua rusuk yang ditandai `Mark Sharp` juga ditandai `Mark Seam`.
- Buka UV Editor, lakukan Unwrap (`U` -> `Unwrap` dengan method `Angle Based` atau `Conformal`).
- Luruskan strip poligon hard-surface persegi menggunakan add-on *UV Squares* atau seleksi rusuk dan tekan `Align Auto`.

### 2. Standardisasi Texel Density & Packing Margin
- Tentukan target Texel Density proyek:
  - **First-Person Weapon / Cockpit:** `20.48 px/cm` (2048 px/m).
  - **Third-Person Hero Character:** `10.24 px/cm` (1024 px/m).
  - **Environment / Prop Modular:** `5.12 px/cm` (512 px/m).
- Atur **Island Margin / Padding:**
  - Tekstur 2048x2048: Minimal **16 piksel** margin antar pulau UV untuk mencegah *texture bleed* saat engine membuat rantai Mipmap.

### 3. Konfigurasi Cage Mesh & Ray Distance
- Gandakan mesh low-poly dan namai `LowPoly_Cage`.
- Di Edit Mode, kembangkan mesh cage sepanjang vektor normal permukaan (`Alt + S`) hingga menutupi seluruh siluet high-poly tanpa tembus.
- Aktifkan opsi `Cage` pada panel baking Blender dan arahkan ke objek cage tersebut.

### 4. Format Tangent Space Normal (OpenGL vs DirectX)
- **Blender, Godot 4, Maya:** Menggunakan format **OpenGL (+Y Up)**. Kanal Hijau (*Green Channel*) normal map mengarah ke atas.
- **Unreal Engine, 3ds Max:** Menggunakan format **DirectX (-Y Inverted)**. Jika diekspor ke Unreal, kanal hijau wajib di-invert.

### 5. ORM Channel Packing
- Susun peta tekstur ke dalam satu gambar RGB:
  - **R (Red Channel):** Ambient Occlusion (AO)
  - **G (Green Channel):** Roughness (Kekasaran)
  - **B (Blue Channel):** Metallic (Kelogaman)
- Simpan dalam format PNG 8-bit sRGB (atau TGA) dengan kompresi lossless.

---

## ## Implementasi Kode Nyata (bpy / Python)

Skrip Python Blender berikut mengotomasi konfigurasi mesin render Cycles untuk baking Normal Map dan AO Map beresolusi 2048x2048 secara presisi:

```python
import bpy

def setup_and_bake_pbr_maps(lowpoly_obj, highpoly_obj, bake_res=2048):
    """Mengonfigurasi material baking dan mengeksekusi baking Normal & AO via Cycles."""
    if not lowpoly_obj or not highpoly_obj:
        print("[ERROR] Objek lowpoly atau highpoly tidak ditemukan.")
        return
    
    # 1. Konfigurasi Cycles Render Engine
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.bake_type = 'NORMAL'
    scene.render.bake.use_selected_to_active = True
    scene.render.bake.margin = 16  # Padding piksel untuk mencegah bleed mipmap
    
    # Gunakan CPU multithreading Ryzen untuk stabilitas memori baking
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 64
    
    # 2. Siapkan Node Material & Target Image di LowPoly
    mat = lowpoly_obj.active_material
    if not mat:
        mat = bpy.data.materials.new(name="M_BakeTarget")
        mat.use_nodes = True
        lowpoly_obj.data.materials.append(mat)
        
    nodes = mat.node_tree.nodes
    
    # Buat Image Texture untuk Normal Map
    norm_img_name = f"{lowpoly_obj.name}_Normal"
    norm_img = bpy.data.images.new(norm_img_name, width=bake_res, height=bake_res, float_buffer=False)
    norm_img.colorspace_settings.name = 'Non-Color'  # Wajib Non-Color untuk data vektor normal
    
    node_norm = nodes.new(type='ShaderNodeTexImage')
    node_norm.image = norm_img
    node_norm.select = True
    nodes.active = node_norm  # Baking akan menulis ke node yang aktif
    
    # 3. Seleksi Objek: High-Poly (Selected), Low-Poly (Active)
    bpy.ops.object.select_all(action='DESELECT')
    highpoly_obj.select_set(True)
    lowpoly_obj.select_set(True)
    bpy.context.view_layer.objects.active = lowpoly_obj
    
    print(f"[BAKE] Memulai baking Tangent Normal Map ({bake_res}x{bake_res})...")
    scene.cycles.bake_type = 'NORMAL'
    bpy.ops.object.bake(type='NORMAL')
    print(f"[OK] Normal Map berhasil di-bake ke '{norm_img_name}'.")
    
    # 4. Buat Image Texture untuk AO Map
    ao_img_name = f"{lowpoly_obj.name}_AO"
    ao_img = bpy.data.images.new(ao_img_name, width=bake_res, height=bake_res, float_buffer=False)
    ao_img.colorspace_settings.name = 'Non-Color'
    
    node_ao = nodes.new(type='ShaderNodeTexImage')
    node_ao.image = ao_img
    nodes.active = node_ao
    
    print(f"[BAKE] Memulai baking Ambient Occlusion Map...")
    scene.cycles.bake_type = 'AO'
    bpy.ops.object.bake(type='AO')
    print(f"[OK] AO Map berhasil di-bake ke '{ao_img_name}'.")

# Eksekusi (Pastikan nama objek sesuai dengan scene):
# setup_and_bake_pbr_maps(bpy.data.objects.get("Ship_LowPoly"), bpy.data.objects.get("Ship_HighPoly"))
```

---

## ## Panduan Optimasi untuk Komandan DAFFA (Hardware: Ryzen 5 5600 + RX 580 4GB)

Spesifikasi CPU **Ryzen 5 5600 (12 Threads)** dan GPU **Radeon RX 580 4GB** membutuhkan perhatian khusus pada parameter memori baking:

1. **Cycles Bake Device: CPU Lebih Aman dari VRAM Crash:**
   - Baking ray-tracing beresolusi 4096x4096 (4K) yang melibatkan jutaan poligon high-poly akan melahap lebih dari 4GB VRAM. Pada RX 580 4GB, ini sering memicu error `CUDA/HIP out of memory` atau Windows TDR crash (driver AMD restart).
   - **Rekomendasi:** Alihkan `Render Device` ke **CPU** saat proses baking. Arsitektur 6 Core / 12 Thread Zen 3 pada Ryzen 5 5600 mampu menyelesaikan baking 2K/4K dengan sangat cepat dan stabil karena didukung RAM sistem (16GB/32GB).
2. **Batas Resolusi Ideal 2048x2048 (2K):**
   - Tekstur 2K mengonsumsi hanya 16 MB memori VRAM per channel, sedangkan 4K mengonsumsi 64 MB. Untuk game real-time pada kartu grafis kelas 4GB, gunakan resolusi **2K (2048x2048)**. Kualitas ketajaman visual tetap impresif jika Texel Density dikalibrasi dengan rapi.
3. **Optimasi Tile Size jika Menggunakan GPU:**
   - Jika tetap ingin membake dengan GPU RX 580, set `Performance -> Memory -> Tile Size` ke **256 piksel** (jangan gunakan ukuran satu layar penuh/2048). Tile kecil menjaga footprint alokasi VRAM tetap di bawah 2.5 GB.

---

## ## Best Practices & Quality Checklist

- [ ] **Hard Edges Must Have UV Seams:** Jangan pernah membiarkan rusuk tajam (*Sharp Edge*) berada di tengah pulau UV tanpa seam; hal ini memicu garis hitam pembiasan cahaya pada normal map.
- [ ] **Linear / Non-Color Data:** Pastikan data Normal, Roughness, Metallic, dan AO diatur ke `Non-Color` (Linear), bukan `sRGB`. Hanya peta Albedo/BaseColor yang boleh menggunakan sRGB.
- [ ] **UV Space 0–1 Bound:** Seluruh pulau UV unik wajib berada di dalam petak koordinat kuadran pertama [0.0 ke 1.0].
- [ ] **Overlap Mirroring:** Jika menggunakan simetri (setengah mesh dicerminkan), geser UV sisi cermin keluar tepat 1 unit ke samping (U + 1.0) agar tidak terjadi artefak baking tumpang tindih (*baking overlap error*).

---

## ## Referensi Tools & Standard Engine

- **Baking Engines:** Blender Cycles Baker, Marmoset Toolbag 4, Substance 3D Painter, xNormal.
- **UV Packing Tools:** UVPackmaster 3, Blender Smart UV Project, RizomUV.
- **Shader Compatibility:** Godot 4 `StandardMaterial3D` (Texture Channel Mode: Red=AO, Green=Roughness, Blue=Metallic), Unreal Engine 5 PBR Master Material.
