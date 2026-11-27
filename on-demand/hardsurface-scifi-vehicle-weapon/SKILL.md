---
name: hardsurface-scifi-vehicle-weapon
description: "Pemodelan 3D kendaraan tempur luar angkasa (starfighter, mech) dan senjata futuristik dengan boolean workflow, weighted normals, dan greebles."
---

# 🚀 Hard-Surface Sci-Fi Vehicle & Weapon Modeling

Skill ini memandu perancangan dan pemodelan 3D aset hard-surface berteknologi tinggi (*sci-fi*) seperti pesawat tempur luar angkasa (*starfighter*), robot mecha, modul kokpit, dan senjata futuristik menggunakan alur kerja Boolean non-destruktif, stabilisasi shading Weighted Normals, pemanfaatan Trim Sheets, serta sebaran detail mikro (*greebles*).

---

## ## Deskripsi

Pemodelan hard-surface sci-fi menuntut perpaduan antara siluet aerodinamis/militer yang agresif dengan presisi shading mekanikal yang tajam. Tantangan terbesar dalam pemodelan game-ready adalah menghindari distorsi shading (*normal pinching*) pada permukaan datar yang memiliki lubang atau lekukan boolean tanpa harus memboroskan jutaan poligon untuk *support loops*.

Alur kerja modern memanfaatkan:
1. **Hierarki Desain 70-20-10:** 70% siluet bentuk primer, 20% panel pelindung sekunder, dan 10% greeble fungsional tersier.
2. **Non-Destructive Booleans:** Operasi potongan (`Difference`, `Union`, `Slice`) yang tetap aktif pada modifier stack hingga tahap finalisasi aset.
3. **Revolusi Weighted Normals:** Mengalihkan bobot vektor normal permukaan ke bidang poligon datar terbesar, sehingga permukaan datar tetap 100% rata tanpa gradien bayangan cacat meskipun terdapat N-gon atau lubang boolean.
4. **Trim Sheets & Floating Decals:** Menggantikan pemodelan baut, rivet, dan celah ventilasi fisik dengan geometri tipis mengambang (*floating geometry*) bertekstur, memangkas polycount hingga 80%.

---

## ## Kapan Menggunakan

- Membangun pesawat tempur luar angkasa, dropship militer, drone tempur, dan tank sci-fi.
- Merancang senjata api futuristik (railgun, senapan plasma, peluncur roket artileri).
- Merancang modul koridor stasiun luar angkasa, pintu kedap udara (*blast doors*), dan panel interior kokpit.
- Memproduksi aset mekanikal dengan pantulan spekular tajam (*crisp chamfer highlights*) langsung di game engine.

---

## ## Prosedur & Alur Kerja

### 1. Blockout & Skala Fungsional (Aturan 70-20-10)
- Bangun siluet primer (70%) menggunakan bentuk primitif dasar (wedge, trapesium, silinder).
- Pastikan proporsi fungsional masuk akal: posisi ruang mesin (*thrusters*), intake udara/energi, kanopi pilot, dan hardpoint senjata.
- Letakkan figur skala manusia 1.8 meter sebagai referensi ukuran dunia nyata.

### 2. Alur Kerja Boolean Non-Destruktif
- Buat koleksi khusus bernama `Cutters` untuk menyimpan seluruh objek pemotong.
- Tambahkan modifier **Boolean** pada lambung utama dengan metode `Difference`.
- Atur solver ke **Fast** selama eksplorasi bentuk cepat, dan beralih ke **Exact** jika terjadi perpotongan rumit bertumpuk (*nested cuts*).
- Terapkan slice untuk memisahkan pelat baja (*armor plates*) menjadi beberapa panel bodi terpisah.

### 3. Bevel Modifier & Chamfer Highlight
- Berikan bevel sudut pada rusuk luar untuk menangkap pantulan cahaya (*specular rim highlight*).
- Gunakan `Limit Method: Angle` (sudut 30°–40°) atau gunakan `Bevel Weight`.
- Atur segmen ke **2** atau **3** (cukup untuk game-ready) dan centang opsi **Harden Normals** di dalam tab `Shading` pada modifier Bevel.

### 4. Stabilisasi Shading dengan Weighted Normal
- Tambahkan modifier **Weighted Normal** di urutan **PALING BAWAH** pada tumpukan modifier.
- Centang opsi `Keep Sharp` dan atur `Weight` ke 50–100.
- Pastikan objek menggunakan `Shade Smooth` dan fitur `Auto Smooth` aktif di tab Data Mesh. Seketika seluruh gradien gelap yang rusak pada permukaan datar akan hilang sempurna.

### 5. Sebaran Detail Fungsional (Greebles & Floating Decals)
- Tambahkan pipa hidrolik, radiator pendingin (*heatsinks*), kabel daya, dan sensor optik pada area cekung (*recessed areas*).
- Berikan area lapang (*resting areas*) pada pelat pelindung luar agar mata pemain tidak lelah melihat visual yang terlalu padat (*visual noise*).
- Buat bidang floating datar tipis (berjarak 0.5–1 mm dari lambung kapal) untuk menempelkan baut, nomor seri stensil, dan garis panel via alpha trim sheet.

---

## ## Implementasi Kode Nyata (bpy / Python)

Skrip Python Blender berikut mengotomasi pembuatan pelat lambung sci-fi dengan sistem Boolean cutter non-destruktif, modifier Bevel ber-Harden Normals, dan modifier Weighted Normal:

```python
import bpy

def build_scifi_hull_panel(panel_name="SciFi_Hull_Base"):
    """Membuat modul plat lambung sci-fi dengan alur kerja Boolean + Weighted Normal."""
    # 1. Buat Geometri Lambung Utama
    bpy.ops.mesh.primitive_cube_add(size=2.0, location=(0, 0, 0))
    hull = bpy.context.active_object
    hull.name = panel_name
    hull.scale = (2.0, 1.2, 0.3)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    
    # 2. Buat Objek Pemotong (Cutter)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.6, depth=1.0, location=(0.8, 0, 0))
    cutter = bpy.context.active_object
    cutter.name = f"{panel_name}_Cutter_Vent"
    cutter.display_type = 'WIRE'
    
    # Kelompokkan cutter ke koleksi 'Cutters'
    cutter_col = bpy.data.collections.get("Cutters")
    if not cutter_col:
        cutter_col = bpy.data.collections.new("Cutters")
        bpy.context.scene.collection.children.link(cutter_col)
    
    # Pindahkan cutter ke koleksi Cutters
    for col in cutter.users_collection:
        col.objects.unlink(cutter)
    cutter_col.objects.link(cutter)
    
    # 3. Terapkan Modifier Boolean pada Hull
    bool_mod = hull.modifiers.new(name="SciFi_Bool_Cut", type='BOOLEAN')
    bool_mod.operation = 'DIFFERENCE'
    bool_mod.object = cutter
    bool_mod.solver = 'FAST'
    
    # 4. Terapkan Bevel Modifier (Game-Ready Chamfer)
    bevel_mod = hull.modifiers.new(name="SciFi_Bevel", type='BEVEL')
    bevel_mod.limit_method = 'ANGLE'
    bevel_mod.angle_limit = 0.523599  # 30 derajat
    bevel_mod.width = 0.02
    bevel_mod.segments = 2
    bevel_mod.harden_normals = True  # Kunci ketajaman normal
    
    # 5. Terapkan Weighted Normal Modifier (Penyelaras Normal Sempurna)
    wn_mod = hull.modifiers.new(name="SciFi_WeightedNormal", type='WEIGHTED_NORMAL')
    wn_mod.keep_sharp = True
    wn_mod.weight = 100
    
    # 6. Aktifkan Shade Smooth dan Auto Smooth
    bpy.context.view_layer.objects.active = hull
    bpy.ops.object.shade_smooth()
    hull.data.use_auto_smooth = True
    hull.data.auto_smooth_angle = 1.0472  # 60 derajat
    
    print(f"[SUCCESS] Modul Sci-Fi '{panel_name}' berhasil dibuat dengan Boolean & Weighted Normals.")

# Eksekusi fungsi
build_scifi_hull_panel()
```

---

## ## Panduan Optimasi untuk Komandan DAFFA (Hardware: Ryzen 5 5600 + RX 580 4GB)

Spesifikasi CPU **Ryzen 5 5600** dan GPU **Radeon RX 580 4GB** sangat diuntungkan oleh teknik Weighted Normal dibandingkan pipeline tradisional:

1. **Bypass High-Poly Baking Menghemat VRAM RX 580:**
   - Pada alur kerja lama, membuat kendaraan sci-fi membutuhkan model High-Poly subdivisi 10–20 juta poligon untuk di-bake ke Low-Poly. Proses ini sering membuat VRAM 4GB RX 580 kewalahan.
   - **Solusi Weighted Normal:** Alur kerja Weighted Normal + Bevel Modifier menghasilkan bevel sudut tajam mulus secara *langsung* pada geometri low/mid-poly tanpa butuh baking normal map dari high-poly. Hal ini menghemat waktu, menghemat ratusan megabyte tekstur VRAM, dan menjaga framerate rendering tetap stabil di atas 100 FPS.
2. **Kalkulasi Boolean Cepat pada Core Zen 3:**
   - Proses boolean bergantung pada performa single-core dan IPC CPU. Ryzen 5 5600 memiliki arsitektur Zen 3 ber-clockspeed tinggi yang sangat responsif menangani puluhan modifier boolean aktif secara instan.
   - Gunakan solver `Fast` saat sesi pemahatan aktif, dan sembunyikan koleksi `Cutters` dari viewport render agar GPU RX 580 tidak memproses drawing geometri kawat pemotong.
3. **Viewport Bevel Toggle Saat Navigasi Berat:**
   - Jika memindahkan objek cutter terasa tersendat karena tumpukan modifier yang banyak, nonaktifkan visibilitas viewport modifier Bevel sementara waktu (`show_viewport = False`), lalu aktifkan kembali saat memeriksa siluet akhir.

---

## ## Best Practices & Quality Checklist

- [ ] **Urutan Modifier Stack yang Benar:** Urutan mutlak: `Mirror` -> `Boolean` -> `Bevel` -> `Weighted Normal` (Weighted Normal **WAJIB** berada di paling bawah).
- [ ] **Hindari Coplanar Boolean:** Jangan memposisikan bidang permukaan cutter tepat sejajar menempel pada bidang permukaan hull; beri sedikit offset (0.01 mm) agar algoritma boolean tidak menghasilkan lubang compang-camping (*manifold tears*).
- [ ] **Bersihkan Custom Split Normals:** Jika permukaan model tampak belang atau aneh setelah boolean diterapkan, bersihkan data dengan menu: `Object Data Properties -> Geometry Data -> Clear Custom Split Normals Data`.
- [ ] **Clear Silhouette Hierarchy:** Pastikan dari jarak 100 meter di game engine, siluet pesawat tempur atau mecha tetap mudah dikenali identitas dan faksi tempurnya.

---

## ## Referensi Tools & Standard Engine

- **Blender Built-in:** Boolean Modifier, Bevel Modifier, Weighted Normal Modifier, Knife Project Tool.
- **Workflow Industri Eksternal:** Hard Ops, BoxCutter, Decal Machine, MeshMachine.
- **Engine Shading:** Godot 4 ORM Material dengan normal shading smoothing, Unreal Engine 5 Nanite Hardsurface, Unity HDRP Lit Shader.
