---
name: azure-devops-pipeline
description: "Pembuatan pipeline CI/CD Azure DevOps, container registry."
---

# Azure DevOps CI/CD Pipeline & AKS Deployment

Modul keahlian khusus untuk mengotomatisasi siklus hidup rekayasa perangkat lunak melalui Azure Pipelines (YAML), Azure Container Registry (ACR), dan orkestrasi klaster Azure Kubernetes Service (AKS).

## Deskripsi
Keahlian ini mencakup perancangan alur integrasi berkelanjutan (CI) dan pengiriman berkelanjutan (CD) berbasis deklarasi YAML di Azure DevOps. Meliputi tahapan otomatisasi pengujian unit, pemindaian kerentanan kontainer, build & push image Docker ke ACR, manajemen Service Connection & Managed Identity, serta deployment manifest Kubernetes / Helm chart secara aman ke lingkungan AKS produksi.

## Kapan Menggunakan
- Membangun pipeline CI/CD multi-stage (Build, Test, Staging, Production Approval) pada Azure DevOps.
- Mengonfigurasi integrasi aman antara Azure DevOps dengan Azure Container Registry (ACR) dan AKS.
- Mengotomatisasi deployment aplikasi kontainer menggunakan Helm, Kustomize, atau manifest Kubernetes standar.
- Menerapkan strategi rilis zero-downtime seperti Rolling Updates, Blue/Green Deployment, atau Canary Releases di AKS.
- Mengelola konfigurasi rahasia melalui integrasi Azure Key Vault ke dalam Azure DevOps Variable Groups dan CSI Secret Provider di AKS.

## Prosedur
1. **Penyusunan Definisi Pipeline YAML (`azure-pipelines.yml`):**
   - Tentukan pemicu cabang (`trigger: - main`), pool VM agent (`vmImage: 'ubuntu-latest'`), dan variable groups.
   - Buat stage CI: linting kode, testing otomatis, kompilasi binary/artefak.
2. **Build & Push Image ke Azure Container Registry (ACR):**
   - Gunakan task `Docker@2` untuk login, build container image dengan tag berbasis semantic version dan Commit SHA (`$(Build.SourceVersion)`).
   - Lakukan scanning keamanan kontainer menggunakan Trivy / Aqua Security sebelum push ke ACR.
3. **Konfigurasi Akses dan Service Connection:**
   - Gunakan Workload Identity Federation atau Service Principal berprinsip Least Privilege untuk menghubungkan Azure Pipelines ke Azure Resource Manager (ARM).
   - Pastikan AKS terintegrasi dengan ACR melalui attachment role `AcrPull` pada Managed Identity kubelet AKS.
4. **Tahap CD & Deployment ke AKS:**
   - Siapkan stage Deployment dengan environment Azure DevOps yang memiliki approval checks.
   - Gunakan task `KubernetesManifest@0` atau `HelmDeploy@0` untuk merilis workload ke namespace target.
   - Jalankan rollout status check: `kubectl rollout status deployment/<app-name> -n <namespace>`.
5. **Verifikasi dan Monitoring:**
   - Validasi ketersediaan pod, readiness probe, dan liveness probe.
   - Monitor log pipeline serta metrik ketersediaan layanan melalui Azure Monitor Container Insights.

## Best Practices
- **Immutable Tags:** Jangan gunakan tag `latest` untuk deployment produksi; selalu gunakan Git SHA unik atau SemVer.
- **YAML Pipeline over Classic UI:** Selalu pertahankan pipeline sebagai kode (Pipeline-as-Code) yang tersimpan di repositori git untuk version control yang jelas.
- **Environtment & Approvals:** Wajibkan manual approval gate dan automated health checks sebelum deployment meluncur ke target production.
- **Secrets Management:** Jangan simpan kredensial atau connection string di dalam repositori atau plain text YAML; gunakan Azure Key Vault yang ditautkan ke Variable Groups.
- **Network Isolation:** Konfigurasikan AKS private cluster dan self-hosted Azure DevOps agent pool jika bekerja dalam perimeter jaringan tertutup (VNet).

## Referensi Tools
- **Azure CLI (`az`):** Utilitas manajemen resource Azure (`az aks`, `az acr`).
- **kubectl & Helm:** CLI standar untuk orkestrasi resource dan package management Kubernetes.
- **Azure DevOps CLI Extension (`az devops`):** Utilitas otomasi pipeline dan pull request dari terminal.
- **Trivy / Snyk:** Alat scanning vulnerability pada Dockerfile dan dependensi container.
- **Prometheus & Grafana / Azure Container Insights:** Monitoring real-time metrik klaster AKS.
