---
name: podman-container-rootless
description: "Container runtime tanpa root daemon menggunakan Podman."
---

# Podman Rootless Containers & Pods

Skill ini menyajikan panduan operasional mendalam mengenai manajemen container dan pod menggunakan Podman (Pod Manager) dalam mode rootless tanpa daemon. Membahas konfigurasi namespace pengguna, isolasi keamanan, orkestrasi pod ala Kubernetes, dan transisi mulus dari arsitektur Docker.

## Deskripsi
Podman adalah container engine standar OCI (Open Container Initiative) yang bersifat daemonless. Tidak seperti Docker yang bergantung pada background daemon berizin root (`dockerd`), Podman berjalan langsung sebagai proses turunan pengguna biasa memanfaatkan Linux User Namespaces (`subuid`/`subgid`). Hal ini meminimalkan risiko privilege escalation dan memungkinkan pembuatan grup container (Pods) yang berbagi IP, network namespace, serta storage volume seperti di Kubernetes.

## Kapan Menggunakan
- Menjalankan container mikroservis pada server enterprise di mana pengguna tidak memiliki hak akses `sudo`/root.
- Mengamankan infrastruktur CI/CD pipeline agar job build container tidak dapat membahayakan host kernel.
- Mendesain dan menguji pod multi-container sebelum di-deploy ke cluster Kubernetes lokal atau cloud.
- Menggantikan Docker CLI (`alias docker=podman`) tanpa memerlukan perubahan kode Dockerfile.
- Mengelola container service sebagai user-level systemd service yang tahan restart sistem.

## Prosedur

### 1. Konfigurasi Prasyarat Rootless pada Linux Host
Pastikan alokasi subordinate UID dan GID tersedia untuk pengguna lokal:
```bash
# Periksa alokasi subuid dan subgid pengguna aktif
grep $USER /etc/subuid
grep $USER /etc/subgid

# Jika belum ada, tambahkan rentang UID sekunder (65536 sub-UID)
sudo usermod --add-subuids 100000-165535 --add-subgids 100000-165535 $USER

# Inisialisasi migrasi storage rootless
podman system migrate
```

### 2. Mengizinkan Port Rendah (Privileged Ports < 1024) Jika Dibutuhkan
Secara default rootless hanya bisa mengikat port >= 1024. Untuk mengizinkan bind port 80/443:
```bash
# Izinkan non-root bind mulai dari port 80 ke atas
sudo sysctl -w net.ipv4.ip_unprivileged_port_start=80
# Buat konfigurasi permanen
echo "net.ipv4.ip_unprivileged_port_start=80" | sudo tee /etc/sysctl.d/99-podman-ports.conf
```

### 3. Pembuatan dan Manajemen Pod Multi-Container
Pod mengelompokkan beberapa container ke dalam satu network namespace bersama:
```bash
# 1. Buat Pod baru dengan port forwarding terpusat
podman pod create --name web-stack-pod -p 8080:80 -p 6379:6379

# 2. Tambahkan container Redis cache ke dalam Pod
podman run -d --pod web-stack-pod --name redis-cache docker.io/library/redis:alpine

# 3. Tambahkan aplikasi backend ke dalam Pod yang sama (berkomunikasi via 127.0.0.1)
podman run -d --pod web-stack-pod --name api-backend -e REDIS_HOST=127.0.0.1 myapp:v1

# 4. Inspeksi status seluruh kontainer di dalam Pod
podman pod ps
podman pod inspect web-stack-pod
```

### 4. Ekspor dan Impor Spesifikasi Kubernetes YAML
Podman memiliki kompatibilitas native dengan format manifes Kubernetes:
```bash
# Ekspor konfigurasi Pod aktif menjadi file YAML Kubernetes
podman generate kube web-stack-pod > web-stack.yaml

# Menjalankan Pod secara deklaratif langsung dari file YAML Kubernetes
podman play kube web-stack.yaml

# Menghapus Pod berdasarkan file YAML
podman play kube --down web-stack.yaml
```

### 5. Integrasi Systemd Menggunakan Podman Quadlets (Modern Systemd)
Buat file unit deklaratif di `~/.config/containers/systemd/myapp.container`:
```ini
[Unit]
Description=My Rootless Microservice
After=network-online.target

[Container]
Image=docker.io/library/nginx:alpine
PublishPort=8080:80
Volume=%h/app-data:/usr/share/nginx/html:Z

[Install]
WantedBy=default.target
```
Reload daemon pengguna dan aktifkan service:
```bash
systemctl --user daemon-reload
systemctl --user enable --now myapp.service
# Izinkan service pengguna tetap aktif saat logout (lingering)
loginctl enable-linger $USER
```

## Best Practices
1. **Gunakan Label SELinux `:Z`:** Selalu pasangkan flag `:Z` atau `:z` pada volume mapping (`-v ~/data:/data:Z`) agar SELinux memberikan izin konteks yang sesuai ke rootless container.
2. **Gunakan Pasta atau Slirp4netns untuk Network:** Pada kernel modern, manfaatkan backend networking `pasta` (default di Podman v5+) untuk throughput performa tinggi dibanding `slirp4netns`.
3. **Penyimpanan Image Berbasis Fuse-Overlayfs:** Pastikan modul kernel `overlay` atau paket `fuse-overlayfs` terpasang untuk kinerja I/O disk maksimal pada rootless home directory.
4. **Hindari Menjalankan Script dengan Flag `--privileged`:** Menggunakan privilege rootless yang berlebihan merusak isolasi keamanan container. Gunakan granular capabilities seperti `--cap-add=NET_BIND_SERVICE`.
5. **Jaga Linger Aktif:** Selalu jalankan `loginctl enable-linger` jika meng-host production microservice dengan rootless Podman agar proses tidak mati saat sesi SSH terputus.

## Referensi Tools
- **CLI Suite:** `podman`, `podman-compose`, `buildah` (pembangun image OCI tanpa daemon), `skopeo` (inspeksi registry remote)
- **Container Network Providers:** `pasta`, `slirp4netns`
- **Storage Driver:** `fuse-overlayfs`, `vfs`
- **Service Generator:** Quadlets (`*.container`, `*.pod`, `*.network` systemd units).
