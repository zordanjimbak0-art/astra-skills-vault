---
name: character-rigging-animation-3d
description: "Rigging karakter dan mekanikal 3D, weight painting presisi, Inverse Kinematics (IK), armature hierarchy, dan animasi siklus tempur."
---

# 🦴 Character & Mechanical 3D Rigging and Animation

Skill ini memandu perancangan sistem rangka (*armature skeletal*), rantai kinematika (Forward & Inverse Kinematics), rigging mekanikal artikulasi kaku (piston, hidrolik, meriam turret), pembobotan simpul presisi (*weight painting*), serta pembuatan siklus animasi tempur game-ready (Godot 4, Unreal Engine 5, Unity).

---

## ## Deskripsi

Rigging adalah proses menanamkan kerangka tulang digital ke dalam mesh 3D agar objek dapat dideformasi secara realistis oleh animator atau sistem ragdoll game engine. Di ranah game real-time, sistem rigging harus mematuhi batasan teknis yang ketat:
1. **Pemisahan Tulang Deform vs Control:** Hanya tulang deformasi (`DEF-`) yang boleh diekspor dan memengaruhi vertex shader. Tulang kontrol (`CTR-`) dan kalkulasi matematis (`MCH-`) harus dimatikan opsi deform-nya.
2. **Batas 4-Bone per Vertex:** Standar format grafis real-time (glTF / GPU vertex shader) membatasi maksimal 4 pengaruh bobot tulang per satu titik vertex demi menjaga efisiensi instruksi GPU.
3. **Bone Roll Alignment:** Orientasi sumbu lokal setiap tulang harus selaras pada sisi kiri dan kanan (simetris) agar tidak terjadi sendi terpuntir (*joint twisting*).
4. **Mechanical Rigging Khusus:** Sambungan robot/senjata membutuhkan skinning kaku (*rigid skinning*, bobot 1.0) tanpa lengkungan karet, dikombinasikan dengan constraint rotasi terbatas.

---

## ## Kapan Menggunakan

- Membuat armature untuk karakter humanoid (prajurit, monster, robot bipedal).
- Membangun rig suspensi kendaraan tempur luar angkasa, engsel pintu palka, dan mekanisme kokpit.
- Merancang animasi senjata api (hentakan mundur slide pistol, penggantian magasin peluru, pelatuk).
- Mengemas klip animasi (Idle, Run, Attack, Hit, Death) ke dalam Non-Linear Animation (NLA) untuk diekspor ke game engine.

---

## ## Prosedur & Alur Kerja

### 1. Standarisasi Konvensi Penamaan Tulang
Gunakan hierarki prefix tiga huruf standar industri:
- `DEF-NamaTulang.L / .R`: Tulang deformasi yang membungkus mesh (*Deform Checkbox = ON*).
- `CTR-NamaTulang.L / .R`: Tulang kontrol interaktif bagi animator (*Deform Checkbox = OFF*).
- `MCH-NamaTulang.L / .R`: Tulang internal penolong kalkulasi IK/FK (*Deform Checkbox = OFF*).

### 2. Kalibrasi Sumbu Tulang (Bone Roll)
- Masuk ke Edit Mode Armature.
- Seleksi seluruh rantai tulang lengan dan kaki.
- Tekan `Shift + N` -> `Recalculate Roll` -> `Global -Z Axis` atau `View Axis`. Pastikan sumbu tekukan engsel lutut dan siku seragam (misal sumbu lokal X menghadap arah rotasi tekuk).

### 3. Konfigurasi Inverse Kinematics (IK) & Pole Target
- Pada tulang kaki bawah (`DEF-Shin.L` atau tulang penengah IK):
  - Pasang constraint **Inverse Kinematics**.
  - Target: Armature aktif, Bone: `CTR-Foot.L`, Chain Length: `2`.
  - Pasang Pole Target ke `CTR-Knee_Pole.L` untuk mengendalikan arah rotasi lutut secara mandiri.
  - Kalibrasi `Pole Angle` (biasanya 0°, 90°, atau -90°) hingga arah lutut mengarah tepat ke depan tanpa terpuntir.

### 4. Rigging Mekanikal Presisi (Piston & Hidrolik)
- Jangan gunakan weight paint gradien untuk plat baja kaku.
- Gunakan constraint **Damped Track** atau **Track To** antara silinder hidrolik atas dan piston bawah agar saling menatap secara presisi saat suspensi bergerak naik-turun.

### 5. Normalisasi Weight Painting & Limit Total
- Di Weight Paint mode, aktifkan opsi **Auto Normalize** di panel Tool.
- Eksekusi menu `Weights -> Limit Total` dengan nilai `4` (membuang pengaruh tulang terkecil ke-5 ke atas).
- Eksekusi menu `Weights -> Normalize All` untuk memastikan total bobot setiap vertex bernilai tepat `1.0`.

### 6. Pengemasan NLA Strips (Action Stashing)
- Buat aksi individual di *Action Editor* (contoh: `Action_CombatIdle`, `Action_Sprint_Fwd`).
- Tekan tombol **Push Down** atau **Stash** untuk memindahkannya ke trek *Non-Linear Animation (NLA)* agar eksportir glTF 2.0 mengenali seluruh daftar animasi.

---

## ## Implementasi Kode Nyata (bpy / Python)

Skrip Python Blender berikut mengotomasi sanitasi bobot vertex (membatasi max 4 bobot per vertex dan normalisasi) serta memasang constraint Inverse Kinematics (IK) pada tulang tungkai:

```python
import bpy

def sanitize_vertex_weights_for_game(mesh_obj, max_influences=4):
    """Membatasi bobot vertex ke maksimal 4 tulang dan menormalisasi seluruh vertex."""
    if not mesh_obj or mesh_obj.type != 'MESH':
        print("[ERROR] Objek harus berupa mesh ber-rig.")
        return
    
    bpy.ops.object.select_all(action='DESELECT')
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_obj
    
    # Masuk ke mode Weight Paint
    bpy.ops.object.mode_set(mode='WEIGHT_PAINT')
    
    # 1. Pangkas pengaruh tulang di atas batas standar game engine (Limit Total)
    bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=max_influences)
    print(f"[OK] Vertex weights dibatasi ke maksimal {max_influences} tulang per vertex.")
    
    # 2. Normalisasi total seluruh grup simpul
    bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
    print("[OK] Seluruh vertex group berhasil dinormalisasi ke 1.0.")
    
    bpy.ops.object.mode_set(mode='OBJECT')

def setup_leg_ik_constraint(armature_name, shin_bone_name, ik_target_name, pole_target_name=None):
    """Memasang constraint Inverse Kinematics (IK) 2-tulang secara terprogram."""
    arm_obj = bpy.data.objects.get(armature_name)
    if not arm_obj or arm_obj.type != 'ARMATURE':
        print(f"[ERROR] Armature '{armature_name}' tidak ditemukan.")
        return
    
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode='POSE')
    
    p_bone = arm_obj.pose.bones.get(shin_bone_name)
    if not p_bone:
        print(f"[ERROR] Pose bone '{shin_bone_name}' tidak ditemukan.")
        bpy.ops.object.mode_set(mode='OBJECT')
        return
        
    # Buat constraint IK
    ik_constraint = p_bone.constraints.new(type='IK')
    ik_constraint.target = arm_obj
    ik_constraint.subtarget = ik_target_name
    ik_constraint.chain_count = 2
    
    if pole_target_name:
        ik_constraint.pole_target = arm_obj
        ik_constraint.pole_subtarget = pole_target_name
        ik_constraint.pole_angle = 1.5708  # 90 derajat dalam radian (sesuaikan jika perlu)
        
    print(f"[SUCCESS] IK Constraint terpasang pada '{shin_bone_name}' -> Target '{ik_target_name}'.")
    bpy.ops.object.mode_set(mode='OBJECT')

# Eksekusi Sanitasi:
# sanitize_vertex_weights_for_game(bpy.context.active_object)
```

---

## ## Panduan Optimasi untuk Komandan DAFFA (Hardware: Ryzen 5 5600 + RX 580 4GB)

Spesifikasi CPU **Ryzen 5 5600** dan GPU **Radeon RX 580 4GB** membutuhkan penyetelan viewport agar animasi berjalan mulus di 60 FPS:

1. **Nonaktifkan Subdivision Surface Saat Animasi:**
   - Evaluasi skeletal deformation berjalan pada core CPU, lalu di-streaming ke GPU. Menyalakan modifier *Subdivision Surface* (Level 1 atau 2) saat playback animasi karakter 30.000 tris akan memaksa CPU menghitung deformasi 500.000 poligon per frame. Ini akan membanting FPS dari 60 ke 12 FPS!
   - **Tindakan:** Matikan ikon monitor (*Disable in Viewports*) pada modifier Subdivision Surface selama sesi pembuatan animasi gerak.
2. **Playback Frame Dropping Mode:**
   - Ubah mode playback di timeline dari `Play Every Frame` menjadi **Sync to Audio** atau **Frame Dropping**. Hal ini memastikan kecepatan gerakan yang dilihat animator merepresentasikan waktu nyata 100% (*real-world cadence*), bukan gerakan lambat akibat limitasi frame render.
3. **Batas Jumlah Tulang (Bone Budget):**
   - Jaga jumlah total tulang deformasi karakter game di kisaran **50–80 tulang**. Terlalu banyak tulang mikro (seperti simulasi kain atau puluhan helai rambut) akan membebani bandwidth uniform matrix buffer pada vertex shader kartu grafis RX 580.
4. **Matikan Motion Blur & Depth of Field di Viewport:**
   - Jangan menyalakan efek post-processing berat di viewport EEVEE saat memutar timeline animasi.

---

## ## Best Practices & Quality Checklist

- [ ] **Rest Pose / T-Pose di Frame 0:** Selalu simpan T-Pose atau A-Pose standar pada Rest Position dan Keyframe frame 0 sebelum rangkaian aksi gerak dimulai.
- [ ] **Deform Flag Sanitization:** Pastikan hanya tulang `DEF-` yang memiliki centang `Deform` aktif. Tulang `CTR-` dan `MCH-` wajib dimatikan deforming-nya agar ukuran file ekspor glTF/FBX hemat.
- [ ] **Clean Root Motion:** Pastikan tulang `root` berada di lantai `(0,0,0)`. Untuk animasi in-place, kunci translasi root. Untuk animasi root-motion, gerakkan hanya tulang root pada sumbu lintasan.
- [ ] **Seamless Combat Loops:** Pastikan keyframe pertama dan keyframe terakhir pada animasi berulang (*Idle, Walk, Run*) bernilai identik untuk mencegah kedipan tersentak (*jump jerk*).

---

## ## Referensi Tools & Standard Engine

- **Blender Built-in:** Rigify (Biped / Quadruped generator), Action Editor, NLA Editor, Pose Library.
- **Add-on Unggulan:** Auto-Rig Pro (Standar industri ekspor game-ready), Wiggle Bones (Inertia physics baking).
- **Target Engine:** Godot 4 `Skeleton3D` + `AnimationPlayer` + `AnimationTree`, Unreal Engine 5 Control Rig / State Machine, Unity Mecanim Humanoid.
