---
name: mcp-protocol-server-dev
description: "Pembuatan server kustom Model Context Protocol (MCP) Python &."
---

# Model Context Protocol (MCP) Custom Server Engineering

Keahlian tingkat arsitek untuk merancang, mengembangkan, dan menerapkan server kustom berbasis standar terbuka Model Context Protocol (MCP), mengintegrasikan *tools*, *resources*, dan *prompts* dinamis melalui transport JSON-RPC (stdio dan Server-Sent Events / SSE) baik dalam ekosistem Python (FastMCP) maupun TypeScript.

## Deskripsi
Model Context Protocol (MCP) adalah protokol standar terbuka yang diperkenalkan oleh Anthropic untuk menghubungkan asisten kecerdasan buatan (seperti Claude Desktop, ASTRA AI, Cursor) secara aman dengan sumber data eksternal, lingkungan lokal, dan sistem backend enterprise. MCP menstandarisasi pertukaran informasi menggunakan JSON-RPC 2.0 melalui tiga pilar kapabilitas utama:
1. **Tools:** Fungsi yang dapat dieksekusi oleh LLM untuk mengambil tindakan (*action execution*).
2. **Resources:** Konteks statis atau dinamis yang dapat dibaca oleh LLM (file lokal, rekaman database, log sistem).
3. **Prompts:** Templat instruksi interaktif yang telah dipaketkan untuk alur kerja terstruktur.

## Kapan Menggunakan
- Membangun jembatan komunikasi antara agen AI dengan software desktop lokal (seperti Adobe Illustrator, Blender 3D, Godot, Unreal Engine).
- Memberikan akses terkontrol ke database internal perusahaan (PostgreSQL, ClickHouse, Redis) tanpa mengekspos kredensial langsung ke LLM.
- Membuat plugin kustom untuk Claude Desktop, ASTRA Engine, atau Cursor IDE.
- Menyediakan mikroservis agen terdistribusi melalui transport jaringan SSE (*Server-Sent Events*).

## Prosedur & Implementasi Kode

### 1. Pengembangan Server MCP Cepat dengan FastMCP (Python)
FastMCP adalah abstraksi tingkat tinggi Python yang menyederhanakan deklarasi tool menjadi dekorator fungsi:
```bash
pip install "mcp[cli]" fastmcp pydantic
```

Buat file server Python (`mcp_astra_server.py`):
```python
from fastmcp import FastMCP
from pydantic import BaseModel, Field
import sys
import psutil

# Inisialisasi Server MCP
mcp = FastMCP("ASTRA-System-Inspector")

class ProcessInfo(BaseModel):
    pid: int
    name: str
    cpu_percent: float
    memory_mb: float

@mcp.tool()
def get_system_diagnostics() -> dict:
    """Mengambil status performa CPU, RAM, dan Disk saat ini."""
    # PENTING: Jangan gunakan print() langsung ke stdout karena akan merusak framing JSON-RPC!
    # Gunakan sys.stderr untuk log debug internal.
    sys.stderr.write("[DEBUG] Menjalankan diagnostics hardware...\n")
    
    cpu_usage = psutil.cpu_percent(interval=0.5)
    ram = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    return {
        "cpu_usage_percent": cpu_usage,
        "ram_total_gb": round(ram.total / (1024**3), 2),
        "ram_used_percent": ram.percent,
        "disk_free_gb": round(disk.free / (1024**3), 2)
    }

@mcp.tool()
def terminate_process_by_name(process_name: str) -> str:
    """Menghentikan proses aplikasi berdasarkan nama executable (misal: 'notepad.exe')."""
    terminated_count = 0
    for proc in psutil.process_iter(['name']):
        if proc.info['name'] and proc.info['name'].lower() == process_name.lower():
            try:
                proc.kill()
                terminated_count += 1
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
    return f"Berhasil menghentikan {terminated_count} instance proses '{process_name}'."

@mcp.resource("system://os-info")
def get_os_info() -> str:
    """Resource statis yang menyediakan ringkasan identitas OS host."""
    import platform
    return f"OS: {platform.system()} {platform.release()} (Architecture: {platform.machine()})"

if __name__ == "__main__":
    # Menjalankan server via transport standar stdio
    mcp.run(transport="stdio")
```

### 2. Implementasi MCP Server Menggunakan TypeScript SDK
Untuk layanan berbasis Node.js / TypeScript:
```typescript
import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from "@modelcontextprotocol/sdk/types.js";

const server = new Server(
  { name: "ts-custom-mcp", version: "1.0.0" },
  { capabilities: { tools: {} } }
);

// Daftarkan daftar tool
server.setRequestHandler(ListToolsRequestSchema, async () => {
  return {
    tools: [
      {
        name: "calculate_checksum",
        description: "Menghitung hash SHA256 dari string teks masukan.",
        inputSchema: {
          type: "object",
          properties: {
            text: { type: "string", description: "Teks yang akan di-hash" },
          },
          required: ["text"],
        },
      },
    ],
  };
});

// Tangani eksekusi tool
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  if (request.params.name === "calculate_checksum") {
    const crypto = await import("crypto");
    const input = String(request.params.arguments?.text || "");
    const hash = crypto.createHash("sha256").update(input).digest("hex");
    return {
      content: [{ type: "text", text: `SHA256 Hash: ${hash}` }],
    };
  }
  throw new Error(`Tool tidak ditemukan: ${request.params.name}`);
});

// Jalankan transport stdio
const transport = new StdioServerTransport();
await server.connect(transport);
```

### 3. Konfigurasi Client (Claude Desktop / ASTRA Integration)
Tambahkan konfigurasi server ke file konfigurasi client (`claude_desktop_config.json`):
```json
{
  "mcpServers": {
    "astra-inspector": {
      "command": "python",
      "args": [
        "c:/Users/USER/Documents/Game/scripts/mcp_astra_server.py"
      ],
      "env": {
        "PYTHONUNBUFFERED": "1"
      }
    }
  }
}
```

## Best Practices
- **Integritas Protokol Stdio (Larangan `print()` liar):** Jangan pernah mencetak log atau debug output ke `stdout` (`print(...)` di Python atau `console.log(...)` di JS) karena `stdout` dialokasikan eksklusif untuk paket JSON-RPC. Selalu arahkan logging ke `stderr` (`sys.stderr.write()` atau `console.error()`).
- **Deskripsi Tool Presisi (Self-Documenting):** LLM menggunakan docstring dan schema parameter untuk memutuskan kapan dan bagaimana sebuah tool dipanggil. Tuliskan penjelasan maksud, batasan argumen, dan format input yang sangat jelas pada setiap fungsi.
- **Defensive Error Handling:** Tangkap exception di dalam implementasi fungsi tool dan kembalikan pesan error deskriptif dalam format teks respon MCP. Jangan biarkan proses server crash (*exit code non-zero*) yang akan memutus koneksi client secara mendadak.
- **Validasi Skema dengan Pydantic/Zod:** Selalu manfaatkan validasi tipe ketat untuk mencegah injeksi argumen berbahaya ke perintah shell atau query database.

## Referensi Tools/Repo GitHub
- Repository: [modelcontextprotocol/python-sdk](https://github.com/modelcontextprotocol/python-sdk) - Official Python SDK for MCP
- Repository: [modelcontextprotocol/typescript-sdk](https://github.com/modelcontextprotocol/typescript-sdk) - Official TypeScript SDK for MCP
- Repository: [jlowin/fastmcp](https://github.com/jlowin/fastmcp) - Ergonomic and ultra-fast MCP framework for Python
