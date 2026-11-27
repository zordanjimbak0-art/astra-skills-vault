---
name: json-yaml-toml-config
description: "Parsing dan validasi file konfigurasi JSON, YAML, TOML."
---

# ⚙️ Multi-Format Configuration Parsing & Validation

Skill ini membekali agen AI dengan kapabilitas pengelolaan, validasi skema, konversi, dan serialisasi file konfigurasi dalam format JSON, YAML, TOML, dan INI secara aman dan terstruktur.

## ## Deskripsi
Konfigurasi aplikasi dan infrastruktur modern menggunakan berbagai format data terstruktur dengan karakteristik berbeda:
- **JSON (JavaScript Object Notation):** Standar de-facto pertukaran data API dan konfigurasi mesin yang строго terstruktur tanpa komentar.
- **YAML (YAML Ain't Markup Language):** Populer pada ekosistem DevOps/Cloud (Kubernetes, GitHub Actions, Docker Compose) dengan hierarki indentasi dan anchor inheritance.
- **TOML (Tom's Obvious Minimal Language):** Format yang dirancang ramah manusia untuk package configuration (Cargo, Poetry, PyProject) dengan tabel dan tipe data eksplisit.
- **INI:** Format warisan berbasis key-value dan section yang sederhana, umum pada konfigurasi desktop dan sistem Windows.

Keahlian ini mencakup schema validation, secure deserialization (menghindari arbitrary code execution pada YAML parser), penanganan tipe data, dan round-trip serialisasi dengan mempertahankan komentar.

## ## Kapan Menggunakan
- Parsing konfigurasi environment pada runtime aplikasi Python, Node.js, Go, atau Rust.
- Validasi sintaks dan tipe data file CI/CD workflow (`.github/workflows/*.yml`) atau manifes Kubernetes.
- Migrasi konfigurasi antar-format (misal: konversi `settings.json` ke `pyproject.toml` atau `config.yaml`).
- Otomasi modifikasi file konfigurasi dinamis pada pipeline build atau server provisioning.
- Mencegah kerentanan deserialisasi tidak aman (contoh: PyYAML CVE-2020-14343) melalui safe loader.

## ## Prosedur

### 1. Pemilihan Parser dan Safe Deserialization
- **YAML di Python:** Selalu gunakan `yaml.safe_load()` daripada `yaml.load()` untuk mencegah eksekusi objek arbitrer:
  ```python
  import yaml
  with open("config.yaml", "r", encoding="utf-8") as f:
      data = yaml.safe_load(f)
  ```
- **TOML di Python 3.11+:** Gunakan modul bawaan `tomllib` untuk parsing read-only:
  ```python
  import tomllib
  with open("config.toml", "rb") as f:
      config = tomllib.load(f)
  ```
- **JSON dengan Komentar (JSONC):** Gunakan parser toleran komentar seperti `json5` atau strip komentar regex sebelum parse `json.loads()`.

### 2. Validasi Skema Kuat (Schema Validation & Type Safety)
- Definisikan model skema menggunakan pustaka tipe kuat seperti **Pydantic** (Python) atau **Zod** (TypeScript):
  ```python
  from pydantic import BaseModel, Field, HttpUrl
  from typing import List

  class ServerConfig(BaseModel):
      host: str
      port: int = Field(gt=0, le=65535)
      endpoints: List[HttpUrl]
      debug: bool = False
  ```
- Lakukan parsing langsung ke model untuk memastikan tipe data, rentang nilai, dan keberadaan field wajib tervalidasi secara otomatis.

### 3. Preserving Comments & Formatting (Round-Trip Editing)
- Jika memodifikasi konfigurasi YAML tanpa ingin menghilangkan komentar atau indentasi dokumen asli, gunakan pustaka round-trip:
  - Gunakan `ruamel.yaml` untuk YAML.
  - Gunakan `tomlkit` untuk TOML.

### 4. Konversi dan Normalisasi Antar Format
- Muat data mentah ke representasi dictionary/map memori internal.
- Lakukan sanitasi tipe (contoh: timestamp datetime ke string ISO-8601 untuk JSON).
- Dump ke format target dengan opsi formatting konsisten (indentasi 2 spasi, urutan key alfabetis jika diperlukan).

## ## Best Practices
1. **Aturan Boolean YAML:** Waspadai jebakan YAML 1.1 di mana string `no`, `yes`, `on`, `off` otomatis dikonversi menjadi boolean `false`/`true`. Gunakan tanda kutip `"no"` untuk string.
2. **Strict Key Checking:** Tolak konfigurasi yang memiliki duplikasi kunci (duplicate keys) untuk mencegah behavior tak terduga.
3. **Environment Variable Injection:** Terapkan substitusi variabel lingkungan (`${ENV_VAR}`) secara aman sebelum skema divalidasi.
4. **Encoding UTF-8 Eksplisit:** Selalu tentukan parameter `encoding="utf-8"` saat membaca atau menulis file konfigurasi untuk menghindari masalah karakter non-ASCII di Windows.

## ## Referensi Tools
- **`jq` & `yq`:** Utilitas command-line tangguh untuk query, transformasi, dan mutasi file JSON dan YAML.
- **Pydantic (Python) / Zod (TypeScript):** Engine validasi skema data berbasis tipe.
- **`ruamel.yaml`:** Pustaka YAML Python yang mempertahankan komentar dan struktur formatting.
- **`tomlkit`:** Pustaka TOML Python dengan kapabilitas round-trip style preservation.
- **JSON Schema Validator:** Spesifikasi formal IETF untuk validasi dokumen JSON.
