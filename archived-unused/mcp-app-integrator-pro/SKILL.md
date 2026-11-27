---
name: mcp-app-integrator-pro
description: "Arsitektur integrasi server Model Context Protocol (MCP) ke aplikasi."
---

# 🔌 MCP (Model Context Protocol) Desktop App Integrator

Modul keahlian perancangan dan penghubung protokol MCP universal untuk mengendalikan software desktop pihak ketiga melalui AI.

## 1. Lingkup Keahlian
- **Arsitektur MCP Stdio & SSE:** Konfigurasi pertukaran pesan JSON-RPC 2.0 standar antar agen AI dan aplikasi eksternal.
- **Penyusunan Tools & Resources:** Mendaftarkan fungsi aplikasi (seperti `create_object`, `export_scene`, `query_database`) agar dapat dipanggil secara otonom oleh AI.
- **Konfigurasi `mcp_config.json`:** Mengelola registrasi server MCP lokal di `C:\Users\%USERNAME%\.gemini\config\mcp_config.json`.

## 2. Praktik Integrasi Desktop
1. Buat jembatan Python ringan yang membaca `stdin` dan mencetak `stdout` berformat JSON-RPC.
2. Tangani exception dan timeout agar crash pada aplikasi target tidak memutuskan sesi obrolan agen.
