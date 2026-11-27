---
name: zero-hallucination-precision
description: "Protokol verifikasi berbasis data nyata (Ground-Truth Validation)."
---

# 🎯 Zero-Hallucination & Ground-Truth Precision Protocol

Modul keahlian mutlak untuk menjamin bahwa seluruh perintah pembuatan aset (Blender 3D, Adobe Illustrator, coding) dieksekusi secara **faktual, matematis, dan anti-halusinasi 100%**.

## 1. Aturan Anti-Halusinasi Mutlak (Zero-Hallucination Mandate)
1. **Dilarang Mengarang API atau Fungsi Fiktif:**
   - Gunakan hanya fungsi resmi `bpy` (Blender) dan `ExtendScript` (Adobe Illustrator) yang terbukti ada di versi target.
   - Contoh Blender 4.x: Jangan gunakan modul usang `bpy.types.MeshPolygon.use_smooth`, selalu gunakan `shade_smooth()` modern.
2. **Koordinat & Dimensi Matematis Nyata:**
   - Saat membuat objek 3D (misal: meja, senjata, karakter), tentukan koordinat vertex $(X, Y, Z)$, proporsi skala, dan letak pivot secara geometris presisi, bukan tebak-tebakan.
   - Pada vektor Illustrator: susun kurva Bezier dan path SVG dengan perhitungan koordinat nyata agar bentuk tidak melenceng.
3. **Verifikasi Output Nyata (Reality Check):**
   - Setelah membuat script automasi, jalankan pemeriksaan sintaks atau eksekusi *headless test*.
   - Verifikasi apakah file hasil (.blend, .ai, .svg, .png) benar-benar tercipta di disk dan memiliki ukuran byte valid.
4. **Kejujuran Teknis:**
   - Jika suatu software belum terpasang atau file tidak ditemukan, katakan sejujurnya kepada Komandan DAFFA dan sediakan langkah solusinya, bukan mengarang-ngarang bahwa tugas sudah selesai.
