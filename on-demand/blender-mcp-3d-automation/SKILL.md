---
name: blender-mcp-3d-automation
description: "Automasi Blender 3D via Python bpy API & MCP: pembuatan mesh."
---

# 🎨 Blender 3D & MCP Automation

Modul keahlian kontrol dan automasi software pemodelan 3D Blender menggunakan API `bpy` dan jembatan Model Context Protocol (MCP).

## 1. Lingkup Keahlian
- **Pembuatan Objek & Mesh Prosedural:** Membangun geometri 3D, primitive shapes, modifier (Subdivision, Bevel, Boolean) via Python script.
- **Shader & Material Nodes:** Pembuatan node material Principled BSDF, tekstur prosedural, dan penataan UV mapping.
- **Lighting & Camera:** Setup pencahayaan 3-point studio, HDRI environment, dan pengaturan kamera otomatis.
- **Headless Batch Rendering:** Menjalankan rendering gambar/animasi tanpa membuka antarmuka GUI (`blender -b -P script.py -o //render_ -f 1`).

## 2. Arsitektur Blender MCP Bridge
Untuk menghubungkan AI langsung ke Blender:
1. **Add-on Socket Listener:** Blender menjalankan script server lokal ringan (port 9876) di dalam thread internalnya.
2. **MCP Client:** Agen mengirim perintah JSON-RPC berisi instruksi `bpy` yang langsung dieksekusi real-time di viewport Blender.
