---
name: gcp-firebase-backend
description: "Pengembangan backend serverless Google Cloud Platform & Firebase."
---

# GCP & Firebase Serverless Backend Architecture

Modul keahlian khusus untuk merancang, membangun, dan mengamankan backend serverless skala tinggi menggunakan Google Cloud Platform (GCP) dan Firebase Suite.

## Deskripsi
Keahlian ini mencakup implementasi sistem berbasis Cloud Firestore (NoSQL document database), Cloud Functions for Firebase (Node.js/Python), Firebase Authentication (OAuth, multi-factor, custom claims), Cloud Storage for Firebase, Firebase Hosting, serta integrasi komponen Google Cloud Platform tingkat lanjut seperti Google Cloud Run, Cloud Pub/Sub, Cloud Tasks, dan IAM.

## Kapan Menggunakan
- Membangun backend modern berbasis serverless dengan latensi rendah dan auto-scaling otomatis.
- Merancang struktur data NoSQL pada Cloud Firestore dengan pola indexing komposit, sharding, dan real-time listener.
- Mengimplementasikan alur otentikasi pengguna, manajemen token JWT Firebase, dan Role-Based Access Control (RBAC) via Custom User Claims.
- Membuat API REST / GraphQL serverless atau event-driven microservices yang merespons event database, storage, atau HTTP trigger.
- Menyusun aturan keamanan granular menggunakan Firestore Security Rules dan Storage Security Rules untuk mencegah eksfiltrasi data.

## Prosedur
1. **Inisialisasi Proyek & Konfigurasi CLI:**
   - Setup project via Google Cloud Console atau Firebase CLI: `firebase init`.
   - Konfigurasi environment variables dan Firebase emulator suite untuk pengembangan lokal yang aman.
2. **Desain Skema Database Firestore & Indexing:**
   - Rancang koleksi dan subkoleksi dengan mempertimbangkan batasan 1 write/detik per dokumen.
   - Deklarasikan index komposit pada `firestore.indexes.json` untuk query multi-field filtering dan sorting.
3. **Penyusunan Cloud Functions (v2):**
   - Gunakan Firebase Functions SDK v2 berbasis Google Cloud Run untuk konkurensi request yang lebih tinggi dan cold-start minimal.
   - Pisahkan logic bisnis menjadi fungsi modular: HTTP Triggers (`onRequest`), Callable Functions (`onCall`), dan Event Triggers (`onDocumentWritten`, `onObjectFinalized`).
4. **Implementasi Keamanan & Aturan Akses:**
   - Tulis `firestore.rules` deklaratif yang memvalidasi otentikasi pengguna (`request.auth != null`) serta validitas payload input data.
   - Lindungi admin backend dengan Firebase Admin SDK yang berjalan pada service account berizin terbatas.
5. **Deployment & CI/CD:**
   - Uji logika aturan keamanan secara otomatis dengan Firebase Rules Unit Testing SDK (`@firebase/rules-unit-testing`).
   - Lakukan deployment produksi: `firebase deploy --only functions,firestore:rules,hosting`.

## Best Practices
- **Security Rules First:** Jangan pernah mengizinkan open rules (`allow read, write: if true;`) bahkan dalam tahap staging; selalu terapkan validasi skema di security rules.
- **Optimasi Biaya & Query:** Hindari deep-nested subcollection polling; gunakan query pagination (`startAfter`) dan aggregations queries (`count()`, `sum()`) native daripada fetch dokumen penuh.
- **Idempotency pada Event Functions:** Pastikan Cloud Functions yang dipicu event database atau pub/sub bersifat idempoten untuk mengantisipasi retry otomatis dari GCP.
- **Koneksi Database & Cold-Start:** Inisialisasi koneksi SDK atau heavy client di luar scope handler function agar dapat digunakan kembali (instance reuse).
- **Environment Parity:** Gunakan Firebase Local Emulator Suite (`firebase emulators:start`) untuk menguji functions, firestore, dan auth secara offline tanpa membebani kuota cloud.

## Referensi Tools
- **Firebase CLI (`firebase-tools`):** Alat utama manajemen project, emulator, dan deployment.
- **gcloud CLI:** Google Cloud SDK untuk manajemen resource GCP, Secret Manager, dan Cloud Run.
- **Firebase Local Emulator Suite:** Simulator lokal Firestore, Auth, Storage, dan Functions.
- **Google Cloud Logging & Error Reporting:** Pemantauan log serverless dan deteksi bug real-time.
- **Postman / Thunder Client:** Pengujian endpoint HTTP Cloud Functions.
