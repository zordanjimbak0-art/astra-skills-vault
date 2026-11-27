---
name: laravel-php-framework
description: "Full-stack development PHP Laravel, Eloquent ORM, Blade templating."
---

# 🐘 Laravel Modern Full-Stack & Ecosystem Architecture

Modul keahlian khusus ini membekali agen AI Antigravity dengan kapabilitas rekayasa web modern menggunakan framework PHP Laravel, mencakup pemodelan data Eloquent ORM efisien, sistem antrean pemrosesan asinkron, templating Blade / Inertia, dan event broadcasting realtime.

## ## Deskripsi
Laravel adalah framework web PHP dengan sintaks ekspresif dan elegan yang dirancang untuk mempercepat alur kerja pengembang tanpa mengorbankan fungsionalitas aplikasi. Keahlian ini mencakup pemanfaatan Artisan CLI, perancangan skema dan migrasi basis data, optimasi relasi Eloquent (eager loading), antrean pekerjaan background (Queue Workers & Redis), penjadwalan cron jobs terpadu, serta penyiaran event realtime menggunakan Laravel Reverb / WebSockets.

## ## Kapan Menggunakan
- Membangun aplikasi web full-stack modern dengan rendering SSR Blade atau Single Page Application (SPA) monolitik via Inertia.js (Vue/React).
- Mengembangkan RESTful API yang aman dengan Laravel Sanctum atau Passport untuk autentikasi token/SPA session.
- Mengelola proses komputasi berat, pengiriman notifikasi massal, atau pembuatan laporan berlatar belakang via antrean worker.
- Menghadirkan fitur realtime kolaboratif (chat, live notifications, live status tracker) melalui Event Broadcasting.
- Menerapkan arsitektur enterprise MVC berbasis Service-Repository dengan standar testing PHPUnit / Pest.

## ## Prosedur

### 1. Inisialisasi Proyek & Konfigurasi Lingkungan
- Inisialisasi proyek via Composer:
  ```bash
  composer create-project laravel/laravel nama-aplikasi
  cd nama-aplikasi
  php artisan key:generate
  ```
- Konfigurasikan file `.env` untuk koneksi database (PostgreSQL/MySQL), cache driver (Redis), dan queue connection (`QUEUE_CONNECTION=redis`).

### 2. Pemodelan Data & Optimasi Eloquent ORM
- Buat Model, Migration, Factory, dan Controller sekaligus:
  ```bash
  php artisan make:model Invoice -mfc --resource
  ```
- Terapkan relasi dan eager loading untuk menghindari problem N+1:
  ```php
  // Controller
  $invoices = Invoice::with(['customer:id,name,email', 'items'])
      ->where('status', 'paid')
      ->latest()
      ->paginate(20);
  ```
- Aktifkan pencegahan N+1 secara otomatis di `AppServiceProvider`:
  ```php
  public function boot(): void {
      Model::preventLazyLoading(! app()->isProduction());
  }
  ```

### 3. Antrean Pekerjaan Asinkron (Queue Jobs)
- Generate class job:
  ```bash
  php artisan make:job ProcessTransactionJob
  ```
- Implementasikan interface `ShouldQueue`:
  ```php
  class ProcessTransactionJob implements ShouldQueue {
      use Dispatchable, InteractsWithQueue, Queueable, SerializesModels;

      public int $tries = 3;
      public int $backoff = 60;

      public function __construct(public Transaction $transaction) {}

      public function handle(PaymentGatewayService $gateway): void {
          $gateway->settle($this->transaction);
      }
  }
  ```
- Dispatch job: `ProcessTransactionJob::dispatch($transaction)->onQueue('high-priority');`
- Jalankan queue worker: `php artisan queue:work redis --tries=3 --timeout=90`.

### 4. Event Broadcasting & Realtime WebSockets
- Buat event dengan interface `ShouldBroadcast`:
  ```php
  class OrderStatusUpdated implements ShouldBroadcast {
      use Dispatchable, InteractsWithSockets, SerializesModels;

      public function __construct(public Order $order) {}

      public function broadcastOn(): array {
          return [new PrivateChannel('orders.' . $this->order->id)];
      }
  }
  ```
- Konfigurasikan Laravel Reverb atau Pusher, lalu pasang listener di frontend menggunakan Laravel Echo.

### 5. Frontend Templating: Blade & Inertia.js
- **Blade:** Manfaatkan Blade Components (`<x-layout>`, `<x-button>`), directive custom, dan Alpine.js untuk reaktivitas ringan.
- **Inertia.js:** Hubungkan controller Laravel langsung ke komponen Vue/React tanpa perlu membangun API REST manual terpisah.

## ## Best Practices
1. **Gunakan Form Requests untuk Validasi:** Jangan menaruh aturan validasi langsung di dalam Controller; selalu gunakan `php artisan make:request StoreInvoiceRequest`.
2. **Database Transactions:** Bungkus mutasi data multi-tabel dalam `DB::transaction(function () { ... });` untuk menjaga integritas data.
3. **Optimasi Cache di Produksi:** Selalu jalankan `php artisan config:cache`, `php artisan route:cache`, dan `php artisan view:cache` saat deployment server produksi.
4. **Keamanan Mass Assignment:** Hindari `$guarded = []` tanpa filter; selalu gunakan array `$fillable` eksplisit pada setiap model Eloquent.
5. **Manajemen Task Scheduler:** Cukup daftarkan satu cron job di sistem operasi (`* * * * * cd /path-to-project && php artisan schedule:run >> /dev/null 2>&1`) dan kelola jadwal tugas di file `routes/console.php`.

## ## Referensi Tools
- **Artisan Commands:** `php artisan migrate`, `php artisan tinker`, `php artisan optimize`, `php artisan queue:work`.
- **Ecosystem Packages:** Laravel Horizon (Redis queue dashboard), Laravel Telescope (local debugging), Laravel Sanctum, Laravel Pint (linter/formatter).
- **Testing:** Pest PHP, PHPUnit, Mockery, DatabaseTransactions traits.
