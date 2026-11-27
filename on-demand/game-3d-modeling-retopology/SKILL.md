---
name: game-3d-modeling-retopology
description: "Pemodelan 3D hard-surface & organik game-ready, alur kerja high-to-low poly, retopologi mesh, edge loop flow, dan kontrol polycount budget."
---

# 📐 Game 3D Modeling & Retopology Pipeline

Skill ini memandu perancangan, pemodelan, dan rekonstruksi topologi mesh 3D game-ready dari model berdensitas tinggi (high-poly sculpts atau CAD solids) menjadi mesh berbobot efisien (low-poly) yang siap dirender secara real-time pada game engine modern (Godot 4, Unreal Engine 5, Unity).

---

## ## Deskripsi

Dalam pipeline grafis 3D real-time, aset digital harus menyeimbangkan fidelity visual dengan performa rendering per frame (target 60–144 FPS). Model hasil pahatan digital (*digital sculpting*) atau CAD sering kali memiliki jutaan poligon yang tidak terstruktur, boros memori grafis (VRAM), dan mustahil dideformasikan untuk animasi skeletal tanpa artefak robek (*pinching/stretching*).

Retopologi adalah seni dan rekayasa menyusun ulang jaring simpul (*vertices*), rusuk (*edges*), dan bidang (*faces/polygons*) agar:
1. **Quad-Dominant & Loop Flow:** Mengikuti alur anatomi otot atau kelengkungan mekanikal hard-surface sehingga deformasi persendian mulus.
2. **Polycount Budgeting:** Memangkas beban poligon hingga 90–98% tanpa kehilangan siluet visual primer.
3. **Bake-Ready Surface:** Mempersiapkan geometri low-poly sebagai wadah penampung detail proyeksi peta normal (*normal map*), AO, dan micro-displacement dari high-poly.

---

## ## Kapan Menggunakan

- Mengonversi karakter organik hasil sculpt ZBrush/Blender Sculpt (jutaan tris) menjadi mesh deformable (15.000 – 35.000 tris).
- Mengonversi model CAD kendaraan/senjata hardsurface ber-triangulasi rapat menjadi mesh low-poly modular ber-normal mulus.
- Menyiapkan varian Level of Detail (LOD0 hingga LOD3) untuk optimasi rendering jarak jauh di open-world game.
- Membuat collision proxy mesh (konveks/low-poly hull) untuk simulasi fisika rigid body.

---

## ## Prosedur & Alur Kerja

### 1. High-Poly Asset Clean-Up
- Pastikan high-poly sculpt bersih dari non-manifold geometry, self-intersecting loose vertices, dan lubang mesh internal.
- Lakukan pre-decimate jika polygon sculpt melebihi batas aman viewport untuk mencegah freeze memori.

### 2. Retopology Setup di Blender
- Aktifkan fitur **Snapping** ke `Face Nearest` dengan opsi `Project Individual Elements` aktif.
- Berikan objek Low-Poly baru modifier `Shrinkwrap` yang menargetkan High-Poly mesh (Offset: `0.001 m`).
- Gunakan tool **Poly Build** atau add-on **Bsurfaces** untuk menggambar strip poligon secara interaktif.

### 3. Edge Loop Distribution & Joint Topology
- **Aturan 3-Loop pada Persendian (Joint Flexion):** Letakkan minimal 3 edge loop paralel pada siku, lutut, dan ruas jari untuk menjaga volume saat ditekuk 90–120 derajat.
- **Pusat Deformasi Otot:** Buat edge ring melingkar mengelilingi mata, mulut, dan bahu.
- **Manajemen Pole:** Jauhkan bintang 5 sisi (*E-Pole*) dan bintang 3 sisi (*N-Pole*) dari area artikulasi gerak dinamis untuk menghindari tearing saat vertex skinning.

### 4. Siluet & Triangulasi
- Uji siluet aset dengan beralih ke viewport mode Flat Black (`MatCap` hitam berlatar putih). Jika siluet patah-patah pada lengkungan utama, tambahkan rusuk penopang.
- Triangulasi planar n-gons secara manual pada zona cekung untuk mencegah ketidaksinkronan algoritma triangulasi game engine.

---

## ## Implementasi Kode Nyata (bpy / Python)

Skrip Python Blender berikut melakukan audit topologi otomatis (menghitung tris, quads, n-gons, non-manifold edges) serta menerapkan setup retopologi instan dengan modifier Shrinkwrap dan material penanda visual tembus pandang (*X-Ray overlay*):

```python
import bpy
import bmesh

def audit_mesh_topology(obj):
    """Menganalisis kualitas topologi mesh aktif dan melaporkan statistik."""
    if obj is None or obj.type != 'MESH':
        print("[ERROR] Objek bukan merupakan mesh valid.")
        return None
    
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.faces.ensure_lookup_table()
    bm.edges.ensure_lookup_table()
    
    total_faces = len(bm.faces)
    tris = sum(1 for f in bm.faces if len(f.verts) == 3)
    quads = sum(1 for f in bm.faces if len(f.verts) == 4)
    ngons = sum(1 for f in bm.faces if len(f.verts) > 4)
    non_manifold_edges = sum(1 for e in bm.edges if not e.is_manifold)
    
    stats = {
        "Name": obj.name,
        "Total Faces": total_faces,
        "Total Triangles": sum(len(f.verts) - 2 for f in bm.faces),
        "Quads (%)": round((quads / total_faces * 100), 2) if total_faces > 0 else 0,
        "N-Gons": ngons,
        "Non-Manifold Edges": non_manifold_edges
    }
    
    bm.free()
    print("=== AUDIT TOPOLOGI MESH ===")
    for k, v in stats.items():
        print(f" - {k}: {v}")
    return stats

def setup_retopo_workmesh(lowpoly_name="LowPoly_Retopo", highpoly_name="HighPoly_Sculpt"):
    """Menginisialisasi objek lowpoly kosong yang siap untuk snapping retopologi."""
    high_obj = bpy.data.objects.get(highpoly_name)
    if not high_obj:
        print(f"[WARN] Target highpoly '{highpoly_name}' tidak ditemukan.")
        return
    
    # Buat mesh dan objek baru
    mesh = bpy.data.meshes.new(lowpoly_name + "_Mesh")
    low_obj = bpy.data.objects.new(lowpoly_name, mesh)
    bpy.context.collection.objects.link(low_obj)
    
    # Pengaturan visibilitas overlay
    low_obj.show_in_front = True
    low_obj.display_type = 'WIRE'
    
    # Tambahkan modifier Shrinkwrap
    shrink_mod = low_obj.modifiers.new(name="Astra_Shrinkwrap", type='SHRINKWRAP')
    shrink_mod.target = high_obj
    shrink_mod.wrap_method = 'NEAREST_SURFACEPOINT'
    shrink_mod.offset = 0.001
    
    # Seleksi dan jadikan objek aktif
    bpy.ops.object.select_all(action='DESELECT')
    low_obj.select_set(True)
    bpy.context.view_layer.objects.active = low_obj
    
    print(f"[OK] Setup Retopologi siap untuk '{lowpoly_name}' menargetkan '{highpoly_name}'.")

# Eksekusi audit pada objek aktif
audit_mesh_topology(bpy.context.active_object)
```

---

## ## Panduan Optimasi untuk Komandan DAFFA (Hardware: Ryzen 5 5600 + RX 580 4GB)

Spesifikasi CPU **AMD Ryzen 5 5600 (6 Core, 12 Threads)** dan GPU **AMD Radeon RX 580 4GB VRAM** menuntut alokasi beban komputasi yang terukur:

1. **VRAM Guard 4GB Polaris:**
   - Model high-poly mentah di atas 5 juta poligon dapat membuat VRAM 4GB habis seketika (*VRAM spill/thrashing* ke RAM sistem), memicu drop FPS drastis atau GPU driver timeout (TDR).
   - **Tindakan:** Sebelum memulai retopologi manual, terapkan `Decimate Modifier` pada High-Poly sculpt untuk memangkas poligon ke kisaran 800.000 – 1.200.000 tris. Visual kurvatur permukaan tetap akurat untuk snapping, namun konsumsi VRAM turun hingga 75%.
2. **Viewport Mode:**
   - Gunakan `Solid View` dengan `Color: Single` atau `MatCap` netral. **DILARANG** melakukan retopologi di viewport `Material Preview` atau `Rendered (Cycles/EEVEE)` karena shader kalkulasi bersamaan dengan snapping face akan membebani core Polaris RX 580.
3. **Utilisasi Ryzen 5 5600 Multi-Threading:**
   - Perhitungan modifier shrinkwrap dan audit bmesh berjalan optimal pada core Zen 3. Sembunyikan (*Hide* `H`) bagian tubuh high-poly yang tidak sedang di-retopologi untuk membebaskan bandwidth bus PCIe 3.0.
4. **Alokasi Budget Poligon Game Engine:**
   - **Hero Character (LOD0):** 25.000 – 40.000 triangles.
   - **Secondary NPC / Enemy:** 12.000 – 18.000 triangles.
   - **Senjata Utama (First-Person):** 8.000 – 15.000 triangles.
   - **Prop Lingkungan Modular:** 500 – 3.500 triangles.

---

## ## Best Practices & Quality Checklist

- [ ] **N-Gon Zero Tolerance:** Pastikan mesh hasil akhir 100% tersusun atas Quads dan Triangles (0 N-Gons).
- [ ] **Non-Manifold Check:** Gunakan menu `Select -> Select All by Trait -> Non Manifold` di Edit Mode untuk memastikan tidak ada simpul melayang (*loose vertices*) atau bidang dobel (*internal faces*).
- [ ] **Symmetry Mirroring:** Kerjakan setengah sisi simetris menggunakan modifier `Mirror` dengan `Clipping` aktif; terapkan (*apply*) hanya sebelum proses unwrapping UV dan baking asimetris.
- [ ] **Silhouette Integrity:** Pastikan kontur eksternal model merepresentasikan bentuk high-poly secara akurat dari sudut pandang 360 derajat.

---

## ## Referensi Tools & Standard Engine

- **Blender Built-in:** Poly Build Tool, Snap to Face Nearest, Shrinkwrap Modifier, Mesh Analysis Overlay.
- **Add-on Pendukung:** RetopoFlow 3.x, Bsurfaces, F2 Add-on, LoopTools.
- **Standar Engine:** Godot 4.x MeshInstance3D, Unreal Engine 5 Nanite (Fallback Mesh) / LOD Group, Unity Mesh Renderer.
