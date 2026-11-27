---
name: cicd-github-actions
description: "Automasi pipeline CI/CD menggunakan GitHub Actions, workflow matrix."
---

# GitHub Actions CI/CD Pipeline & Multi-Environment Automation

Modul keahlian khusus untuk merancang, mengoptimalkan, dan mengamankan alur kerja otomatisasi perangkat lunak menggunakan GitHub Actions, build matrix lintas OS/versi, mekanisme caching tingkat lanjut, dan deployment berkelanjutan ke berbagai lingkungan target.

## Deskripsi
Keahlian ini mencakup penulisan file workflow YAML (`.github/workflows/`), pengaturan trigger berbasis event GitHub (pull request, push, release, workflow_dispatch, schedule), optimasi performa pipeline dengan dependency & build caching (`actions/cache`), pengujian paralel dengan matrix builds (multi-OS, multi-runtimes), manajemen secret dan environment protection rules, pembuatan custom composite actions, serta deployment multi-stage (Dev, Staging, Prod) dengan rollback otomatis.

## Kapan Menggunakan
- Membangun alur Continuous Integration (lint, format, test, build, artifact upload) pada setiap Pull Request.
- Mengonfigurasi pengujian lintas sistem operasi (Ubuntu, Windows, macOS) dan beberapa versi runtime (misal: Node 18, 20, 22 atau Python 3.10, 3.11, 3.12).
- Mengurangi waktu eksekusi build dengan caching pintar untuk `node_modules`, `pip`, Maven, Gradle, Rust Cargo, atau Go mod.
- Mengotomatisasi rilis software ke registry (npm, PyPI, Docker Hub, GitHub Packages) saat membuat git tag rilis.
- Menerapkan OpenID Connect (OIDC) untuk autentikasi tanpa password ke AWS, Azure, atau GCP.
- Mengamankan alur CI/CD dari serangan rantai pasokan software (Supply Chain Attacks) dan eksfiltrasi rahasia.

## Prosedur
1. **Perancangan File Workflow YAML:**
   - Buat direktori `.github/workflows/` dan file deklaratif (misal: `ci.yml`, `cd.yml`).
   - Tentukan trigger event secara spesifik:
     ```yaml
     name: CI Pipeline
     on:
       push:
         branches: [ main, develop ]
       pull_request:
         branches: [ main ]
     ```
2. **Implementasi Matrix Build & Concurrency Control:**
   - Gunakan `concurrency` dengan cancel-in-progress untuk membatalkan build sebelumnya yang masih berjalan pada cabang yang sama:
     ```yaml
     concurrency:
       group: ${{ github.workflow }}-${{ github.ref }}
       cancel-in-progress: true
     ```
   - Susun strategi matrix untuk pengujian simultan:
     ```yaml
     strategy:
       matrix:
         os: [ubuntu-latest, windows-latest]
         node-version: [18.x, 20.x]
     ```
3. **Optimasi Caching Dependensi:**
   - Gunakan cache bawaan dari action setup resmi (misal `actions/setup-node` dengan `cache: 'npm'`) atau `actions/cache` kustom dengan hashing lockfile sebagai cache key (`${{ runner.os }}-build-${{ hashFiles('**/package-lock.json') }}`).
4. **Keamanan Kredensial & OIDC (Keyless Auth):**
   - Batasi permission token default ke read-only:
     ```yaml
     permissions:
       contents: read
       id-token: write # Diperlukan untuk OIDC token
     ```
   - Gunakan OIDC role assumption ke AWS (`aws-actions/configure-aws-credentials`) atau GCP Workload Identity Provider alih-alih menyimpan secret kunci statis jangka panjang.
5. **Deployment Multi-Environment & Gates:**
   - Tentukan `environment: production` di CD workflow dengan URL target.
   - Konfigurasikan Environment Protection Rules di GitHub repository settings (Required Reviewers, Wait Timer, Deployment Branches).
   - Simpan artifak rilis menggunakan `actions/upload-artifact` dan unduh di job deployment berikutnya dengan `actions/download-artifact`.

## Best Practices
- **Pin Actions to Full Commit SHA:** Selalu kunci third-party actions menggunakan hash commit penuh (bukan tag semver mengambang) untuk menghindari serangan eksekusi kode berbahaya jika repo action disusupi:
  ```yaml
  uses: actions/checkout@b4ffde65f46336ab88eb53be808477a3936bae11 # v4.1.1
  ```
- **Principle of Least Privilege:** Selalu tetapkan permission eksplisit di tingkat workflow atau job (`permissions: contents: read`) agar `GITHUB_TOKEN` tidak memiliki hak akses berlebih.
- **Fail Fast Tuning:** Set `strategy.fail-fast: false` jika ingin melihat kegagalan pada seluruh kombinasi matrix secara menyeluruh, atau `true` jika ingin menghemat kuota runner segera setelah terjadi satu error.
- **Self-Hosted Runner Security:** Jangan pernah menggunakan self-hosted runners pada public repositories karena berisiko eksekusi kode arbitrer dari pull request sembarang pihak.
- **Composite Actions:** Ekstrak langkah-langkah workflow yang sering diulang ke dalam format Composite Action lokal (`action.yml`) untuk menjaga kebersihan dan keterbacaan file workflow utama.

## Referensi Tools
- **act:** Tool CLI untuk menjalankan GitHub Actions workflow secara lokal menggunakan Docker.
- **actionlint:** Linter statis cepat dan teliti untuk mendeteksi kesalahan sintaks pada file workflow GitHub Actions.
- **GitHub CLI (`gh`):** Mengelola workflow run, logs, secrets, dan status rilis dari terminal.
- **StepSecurity Harden-Runner:** Tool audit dan monitoring keamanan runtime untuk workflow runner GitHub.
- **actions/cache & actions/stale:** Aksi resmi GitHub untuk akselerasi build dan pengelolaan repo otomatis.
