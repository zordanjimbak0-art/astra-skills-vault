---
name: aws-cloud-architect
description: "Cloud AWS."
---

# AWS Cloud Architect

Modul keahlian komprehensif untuk merancang, mengimplementasikan, dan mengamankan infrastruktur enterprise di Amazon Web Services (AWS) dengan pendekatan Well-Architected Framework.

## Deskripsi
Keahlian ini mencakup arsitektur cloud terdistribusi, provisioning Infrastructure as Code (IaC) via CloudFormation / CDK / Terraform, segmentasi jaringan Virtual Private Cloud (VPC), komputasi elastis (EC2, ECS, EKS), komputasi serverless (AWS Lambda, API Gateway, EventBridge), penyimpanan objek & blok (S3, EBS, EFS), serta tata kelola keamanan ketat melalui AWS Identity and Access Management (IAM).

## Kapan Menggunakan
- Mendesain topologi arsitektur sistem baru atau migrasi arsitektur on-premises ke AWS Cloud.
- Merancang VPC multi-AZ (Availability Zone) dengan subnet publik, privat, dan isolasi database.
- Menyusun template IaC untuk automasi provisioning environment staging dan production.
- Melakukan audit keamanan, hak akses IAM (Least Privilege), dan enkripsi data (KMS at-rest dan TLS in-transit).
- Optimasi biaya arsitektur AWS (Cost Optimization via Savings Plans, Spot Instances, S3 Lifecycle Rules).
- Mengimplementasikan solusi High Availability (HA) dan Disaster Recovery (RPO/RTO rendah).

## Prosedur
1. **Analisis Kebutuhan & Desain Topologi Jaringan (VPC):**
   - Rancang CIDR block VPC utama (misal `10.0.0.0/16`).
   - Buat minimal dua subnet publik (dengan Internet Gateway) dan subnet privat (dengan NAT Gateway) lintas Multi-AZ.
   - Konfigurasikan Route Tables, Network ACLs, dan Security Groups dengan aturan ingress/egress seminimal mungkin.
2. **Implementasi Komputasi & Serverless:**
   - Untuk beban kerja VM/container: Siapkan Auto Scaling Group (ASG) dan Application Load Balancer (ALB) dengan target group health checks.
   - Untuk serverless: Konfigurasi AWS Lambda execution role, trigger EventBridge/SQS/SNS, dan API Gateway REST/HTTP API.
3. **Pengelolaan Data & Penyimpanan:**
   - Siapkan bucket Amazon S3 dengan Block Public Access aktif, versioning, default encryption (SSE-KMS), dan lifecycle policy untuk transisi ke Glacier.
   - Atur Amazon RDS Multi-AZ atau Aurora Serverless dengan subnet group privat dan automated backup snapshot.
4. **Hardening Keamanan IAM & Governance:**
   - Buat IAM Policy granular tanpa wildcard `*` pada resource produksi.
   - Aktifkan AWS CloudTrail, AWS Config, dan Amazon GuardDuty untuk continuous compliance.
5. **Deployment & Verifikasi:**
   - Jalankan linting template CloudFormation (`cfn-lint`) atau `cdk synth / diff`.
   - Deploy stack dan lakukan verifikasi health checks, CloudWatch Alarms, serta latency metric.

## Best Practices
- **Well-Architected Framework:** Terapkan 6 pilar AWS: Operational Excellence, Security, Reliability, Performance Efficiency, Cost Optimization, dan Sustainability.
- **Least Privilege Access:** Selalu gunakan IAM Roles untuk instans EC2 dan fungsi Lambda, hindari penyimpanan hardcoded AWS Access Keys.
- **Multi-AZ Resiliency:** Jangan pernah meletakkan resource produksi pada single AZ; selalu distribusikan traffic menggunakan ALB/NLB.
- **Observabilitas Menyeluruh:** Konfigurasikan AWS CloudWatch Logs, CloudWatch Metrics, dan AWS X-Ray tracing untuk penanganan anomali real-time.
- **Zero Trust Security:** Aktifkan VPC Flow Logs, KMS encryption untuk semua data storage, dan WAF (Web Application Firewall) di depan CloudFront/ALB.

## Referensi Tools
- **AWS CLI v2:** Utilitas command-line utama untuk administrasi resource AWS.
- **AWS CDK (Cloud Development Kit):** Framework IaC menggunakan TypeScript/Python.
- **AWS SAM (Serverless Application Model):** Framework khusus build dan deployment serverless.
- **AWS CloudFormation & cfn-lint:** Mesin deklaratif native dan linter validasi template.
- **Prowler & ScoutSuite:** Tool open-source security assessment dan auditing standar AWS.
