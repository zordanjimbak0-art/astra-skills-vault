---
name: flutter-mobile-dev
description: "Pengembangan aplikasi mobile cross-platform menggunakan Flutter &."
---

# 📱 Flutter & Dart Cross-Platform Mobile Development

Modul keahlian komprehensif ini membekali agen AI Antigravity dengan kapabilitas rekayasa perangkat lunak mobile cross-platform berbasis Flutter & Dart, mulai dari arsitektur aplikasi, manajemen status tingkat lanjut, hingga komunikasi native platform.

## ## Deskripsi
Flutter adalah framework UI open-source dari Google yang mengompilasi kode Dart ke kode mesin native (ARM & x86/x64) untuk iOS, Android, Desktop, dan Web. Keahlian ini mencakup perancangan antarmuka deklaratif berperforma tinggi (60/120 FPS), pemilihan state management yang tepat (Riverpod, BLoC/Cubit), penataan Clean Architecture modular, serta pembuatan jembatan komunikasi native menggunakan Platform Channels (MethodChannel dan EventChannel).

## ## Kapan Menggunakan
- Mengembangkan aplikasi mobile baru yang menargetkan sistem operasi Android dan iOS dari satu basis kode.
- Mengimplementasikan arsitektur state management yang scalable untuk aplikasi skala menengah hingga enterprise.
- Membangun UI kustom yang kompleks dengan animasi halus, Hero transitions, dan custom painters.
- Menghubungkan fungsionalitas khusus hardware atau SDK native (kamera, sensor, bluetooth, platform storage, push notification) yang belum didukung penuh oleh plugin komunitas.
- Melakukan profiling performa UI, mendeteksi widget rebuild berlebih, dan optimasi bundle size APK/AAB/IPA.

## ## Prosedur

### 1. Inisialisasi & Tata Kelola Struktur Proyek
- Gunakan Flutter SDK versi stabil terbaru (`flutter create --org com.daffa.app app_name`).
- Terapkan struktur direktori berbasis Clean Architecture / Feature-First:
  - `lib/core/` (network client, themes, constants, utils, error handling)
  - `lib/features/<feature_name>/domain/` (entities, usecases, repository interfaces)
  - `lib/features/<feature_name>/data/` (models, datasources, repository implementations)
  - `lib/features/<feature_name>/presentation/` (screens, widgets, controllers/providers)

### 2. Implementasi State Management
- **Riverpod (Rekomendasi Utama):**
  - Gunakan `riverpod_generator` (@riverpod) untuk compile-time safety dan auto-dispose state.
  - Pisahkan business logic ke dalam `AsyncNotifier` atau `Notifier`.
  - Gunakan `ref.watch` pada ConsumerWidget untuk widget rebuild selektif dan `ref.read` di dalam event handler callback.
- **BLoC / Cubit:**
  - Definisikan Event, State (Freezed/Equatables), dan Bloc class.
  - Gunakan `BlocBuilder` dengan `buildWhen` untuk mengisolasi rebuild komponen tampilan.
  - Terapkan `BlocListener` khusus untuk side effects (snackbars, dialogs, route navigation).

### 3. Integrasi Native & Platform Channels
- Buat `MethodChannel` dengan identifier unik domain (contoh: `com.daffa.app/device_sensor`).
- Di sisi Dart:
  ```dart
  const platform = MethodChannel('com.daffa.app/battery');
  final int batteryLevel = await platform.invokeMethod('getBatteryLevel');
  ```
- Di sisi Android (Kotlin): Terapkan `FlutterActivity` dengan `configureFlutterEngine` dan daftarkan `MethodCallHandler`.
- Di sisi iOS (Swift): Konfigurasi `FlutterViewController` dan daftarkan method handler di `AppDelegate.swift`.

### 4. Optimasi Performa & Rendering
- Selalu gunakan konstruktor `const` pada widget statis untuk mencegah instansiasi ulang saat re-render.
- Hindari komputasi berat di dalam method `build()`. Gunakan `compute()` atau Dart Isolates untuk pemrosesan data besar/JSON parsing.
- Gunakan `ListView.builder` atau `CustomScrollView` dengan `SliverList` untuk daftar panjang guna memanfaatkan viewport recycling.
- Analisis frame rendering menggunakan Flutter DevTools (Performance Tab) untuk melacak jank dan memory leak.

### 5. Pengujian & Deployment
- Tulis Unit Tests untuk usecases dan repository dengan `mocktail` atau `mockito`.
- Tulis Widget Tests menggunakan `testWidgets` dan `find` matcher untuk memverifikasi interaksi UI.
- Build release teroptimasi: `flutter build appbundle --obfuscate --split-debug-info=./symbols` untuk Android dan `flutter build ipa` untuk iOS.

## ## Best Practices
1. **Hindari BuildContext Lintas Async Gap:** Selalu periksa `if (!mounted) return;` sebelum memanggil `BuildContext` setelah operasi `await`.
2. **Immutability Pertama:** Gunakan library `freezed` untuk membuat model data dan state yang immutable serta type-safe.
3. **Pemisahan Logika & Tampilan:** Jangan letakkan pemanggilan HTTP atau manipulasi database langsung di dalam State widget UI.
4. **Manajemen Aset & Font:** Deklarasikan aset secara eksplisit di `pubspec.yaml` dan gunakan tool code-generation seperti `flutter_gen` untuk akses aset yang type-safe.
5. **Konfigurasi Lingkungan:** Manfaatkan flavor (`--flavor dev`, `--flavor prod`) dan `flutter_dotenv` untuk memisahkan konfigurasi API development dan production.

## ## Referensi Tools
- **CLI & SDK:** `flutter doctor`, `flutter pub get`, `flutter analyze`, `flutter test`, `flutter run -d chrome/emulator`.
- **DevTools:** Flutter DevTools Suite (Profiler, Memory Inspector, Network Logger, Widget Inspector).
- **Core Packages:** `flutter_riverpod`, `flutter_bloc`, `dio`, `freezed`, `go_router`, `hive_flutter` / `isar`, `get_it`.
- **Linting:** `flutter_lints` atau `very_good_analysis` untuk penegakan standar kode Dart yang ketat.
