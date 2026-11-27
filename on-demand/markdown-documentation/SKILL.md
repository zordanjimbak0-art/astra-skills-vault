---
name: markdown-documentation
description: "Penulisan dokumentasi teknis Markdown, MkDocs, Docusaurus."
---

# 📚 Technical Documentation & Markdown Architecture

Skill ini memandu agen AI dalam merancang, menulis, menyusun struktur, dan mempublikasikan dokumentasi teknis berstandar industri menggunakan Markdown (CommonMark/GFM), static site generator modern (MkDocs Material, Docusaurus), diagram arsitektur Mermaid, dan hosting GitHub Pages.

## ## Deskripsi
Dokumentasi teknis yang unggul mengadopsi metodologi *Docs-as-Code*: dokumen dikelola berdampingan dengan kode sumber, diverifikasi melalui linting otomatis, dan dibuild melalui pipeline CI/CD.

Keahlian ini mencakup:
- **GitHub Flavored Markdown (GFM):** Tabel, checklists, syntax highlight, footnote, math formula, dan GitHub-style callouts (`[!NOTE]`, `[!TIP]`, `[!WARNING]`).
- **Static Site Generators (SSG):** MkDocs dengan Material theme (Python ekosistem) dan Docusaurus (React/Node.js ekosistem).
- **Mermaid JS Diagramming:** Pembuatan diagram alur (flowchart), sekuens (sequence diagram), kelas (class diagram), ERD (entity relationship), dan git graph langsung di dalam markdown.
- **Automated Deployment:** Pipeline GitHub Actions untuk deployment otomatis ke GitHub Pages.

## ## Kapan Menggunakan
- Menulis file README.md, CONTRIBUTING.md, dan CHANGELOG.md profesional untuk repositori proyek.
- Membangun situs portal dokumentasi API, library SDK, arsitektur microservices, atau panduan pengguna.
- Memvisualisasikan arsitektur sistem, alur otentikasi, atau data flow diagram secara deklaratif.
- Menstandarkan dokumentasi tim engineering dengan navigasi multi-halaman dan fitur pencarian client-side cepat.
- Mengintegrasikan pemeriksaan validitas tautan (link checking) dan format linting pada pre-commit hook.

## ## Prosedur

### 1. Struktur Hirarki Dokumen (Docs-as-Code)
- Susun direktori dokumentasi yang rapi dan terorganisir:
  ```text
  repo/
  ├── docs/
  │   ├── index.md
  │   ├── getting-started/
  │   │   ├── installation.md
  │   │   └── quickstart.md
  │   ├── architecture/
  │   │   └── system-overview.md
  │   └── api-reference/
  │       └── endpoints.md
  ├── mkdocs.yml (atau docusaurus.config.js)
  └── .github/workflows/docs-deploy.yml
  ```

### 2. Integrasi Diagram Visual Mermaid
- Tulis diagram deklaratif yang dapat di-version control menggunakan code fence `mermaid`:
  ```markdown
  ```mermaid
  sequenceDiagram
      autonumber
      actor User
      participant Gateway as API Gateway
      participant Auth as Auth Service
      participant DB as Database

      User->>Gateway: POST /api/v1/login (Credentials)
      Gateway->>Auth: Validate Credentials
      Auth->>DB: Query User & Salt
      DB-->>Auth: User Record
      Auth-->>Gateway: Return JWT + Refresh Token
      Gateway-->>User: 200 OK (Bearer Token)
  ```
  ```

### 3. Konfigurasi MkDocs Material (`mkdocs.yml`)
- Konfigurasi tema kaya fitur dengan pencarian instan dan mode gelap/terang:
  ```yaml
  site_name: Astra System Docs
  theme:
    name: material
    palette:
      - scheme: default
        primary: indigo
        toggle:
          icon: material/brightness-7
          name: Switch to dark mode
      - scheme: slate
        primary: indigo
        toggle:
          icon: material/brightness-4
          name: Switch to light mode
    features:
      - navigation.instant
      - navigation.tabs
      - search.highlight
      - content.code.copy
  markdown_extensions:
    - pymdownx.highlight:
        anchor_linenums: true
    - pymdownx.superfences:
        custom_fences:
          - name: mermaid
            class: mermaid
            format: !!python/name:pymdownx.superfences.fence_code_format
    - admonition
  ```

### 4. Setup Pipeline GitHub Pages Deployment
- Buat workflow otomatis `.github/workflows/docs-deploy.yml`:
  ```yaml
  name: Deploy Documentation
  on:
    push:
      branches: [main]
  jobs:
    deploy:
      runs-on: ubuntu-latest
      steps:
        - uses: actions/checkout@v4
        - uses: actions/setup-python@v5
          with:
            python-version: 3.x
        - run: pip install mkdocs-material
        - run: mkdocs gh-deploy --force
  ```

## ## Best Practices
1. **Hirarki Heading Konsisten:** Mulai dengan tepat satu H1 (`#`) sebagai judul dokumen, lalu ikuti urutan hierarki semantik H2 (`##`), H3 (`###`) tanpa pernah melompati level heading (misal dari H2 langsung H4).
2. **Docs as Single Source of Truth:** Gunakan transclusion atau include plugin bila ingin menampilkan cuplikan kode langsung dari file sumber agar dokumentasi tidak pernah usang.
3. **Cegah Broken Links:** Jalankan linter `markdown-link-check` di CI untuk memverifikasi URL internal maupun eksternal.
4. **Admonition Proporsional:** Gunakan callouts/admonitions untuk informasi kritikal, catatan penting, atau peringatan, tetapi jangan berlebihan agar tidak mendistraksi pembaca.

## ## Referensi Tools
- **MkDocs & Material for MkDocs:** SSG dokumentasi berbasis Python dengan performa kilat dan ekosistem plugin luas.
- **Docusaurus:** SSG berbasis React dari Meta, ideal untuk dokumentasi modular berfitur blog dan interaktivitas komponen UI.
- **Mermaid Live Editor & `mermaid-cli` (`mmdc`):** Utilitas pembuatan dan render diagram Mermaid ke PNG/SVG.
- **Markdownlint:** Linter otomatis untuk konsistensi penulisan dan standar CommonMark.
