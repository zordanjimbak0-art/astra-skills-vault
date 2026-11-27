---
name: container-escape-defense
description: "Audit isolasi container Docker & Kubernetes: deteksi miskonfigurasi."
---

# 🐳 Container Escape & Docker Isolation Audit

Modul keahlian audit keamanan containerization untuk mencegah lolosnya akses container ke host OS.

## 1. Fokus Keahlian
- Audit flag berisiko tinggi pada Docker: `--privileged`, `--net=host`, dan `CAP_SYS_ADMIN`.
- Analisis risiko mounting `/var/run/docker.sock` ke dalam container aplikasi.
- Audit profil AppArmor, Seccomp, dan SELinux untuk penahanan kontainer.

## 2. Praktik Terbaik
1. Selalu jalankan container sebagai non-root user (`USER nonroot`).
2. Terapkan filesystem read-only (`--read-only`) pada container produksi.
