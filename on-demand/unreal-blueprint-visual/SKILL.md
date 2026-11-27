---
name: unreal-blueprint-visual
description: "Pemrograman visual Unreal Engine Blueprint, event graph."
---

# 🎨 Unreal Engine Blueprint Visual Scripting & Gameplay Logic

Modul keahlian khusus ini membekali agen AI Antigravity dengan kapabilitas perancangan gameplay, sistem interaksi, dan antarmuka pengguna grafis menggunakan sistem visual scripting Unreal Engine (Blueprint) secara mendalam dan terstruktur tanpa memerlukan kompilasi C++.

## ## Deskripsi
Unreal Engine Blueprint Visual Scripting adalah sistem pemrograman visual berbasis node berfitur lengkap yang memungkinkan desainer dan pengembang membangun mekanisme gameplay kompleks, logika kecerdasan buatan (AI), antarmuka grafis (UMG), dan manipulasi dunia secara fleksibel. Keahlian ini mencakup pemahaman hierarki kelas gameplay Unreal (GameMode, GameState, PlayerController, Character, Pawn), perancangan Event Graph yang bersih, komunikasi antar-Blueprint tanpa hard-reference (Interface & Event Dispatcher), pembuatan widget interaktif UMG, serta debugging visual node.

## ## Kapan Menggunakan
- Membangun prototipe cepat atau implementasi gameplay penuh (sistem pergerakan, interaksi objek, inventaris, mekanisme combat) di Unreal Engine.
- Merancang antarmuka grafis (UI/HUD) dinamis menggunakan Unreal Motion Graphics (UMG) dan Slate widgets.
- Mengatur komunikasi antara aktor di level menggunakan Blueprint Interfaces dan Event Dispatchers agar tidak terjadi circular reference atau memori bloat.
- Membuat logika kecerdasan buatan musuh (AI) yang dihubungkan dengan Behavior Tree, Blackboard, dan AI Controller.
- Melakukan debugging eksekusi logika node menggunakan Visual Log, breakpoints Blueprint, dan node execution timing inspection.

## ## Prosedur

### 1. Fondasi Arsitektur Gameplay Framework
- Pahami peran hierarki kelas dasar Unreal:
  - `GameModeBase`: Menentukan aturan main, kelas default Pawn, PlayerController, dan HUD. Berjalan eksklusif di server pada game multiplayer.
  - `PlayerController`: Jembatan antara input pemain manusia dan entitas fisik dalam game. Menyimpan logika input, mouse cursor, dan instansiasi UI.
  - `Character` / `Pawn`: Aktor representasi fisik karakter dengan komponen pergerakan (`CharacterMovementComponent`).
  - `GameState`: Menyimpan status game global yang dapat direplikasi ke seluruh client (skor tim, waktu pertandingan).
  - `PlayerState`: Menyimpan data spesifik pemain (nama, ping, koin, level).

### 2. Event Graph & Struktur Node
- Bedakan jenis fungsi dalam Blueprint:
  - **Pure Functions (Node Hijau):** Tidak memiliki pin alur eksekusi putih. Hanya mengevaluasi data dan tidak mengubah status dunia.
  - **Impure Functions (Node Biru):** Memiliki pin alur eksekusi putih. Mengubah status atau menjalankan aksi berurutan.
  - **Macros:** Potongan alur node reusable dengan multi-exec in/out.
  - **Custom Events:** Titik awal eksekusi asinkron, berguna untuk timers, delay, dan replication multiplayer.
- Hindari penumpukan logika pada `Event Tick`. Ganti pemeriksaan konstan dengan `Set Timer by Event` (dengan interval wajar misal 0.1s - 0.5s) atau event-driven triggers.

### 3. Komunikasi Antar-Blueprint Terstruktur
- **Hindari Direct Casting Berlebihan:** Melakukan `Cast To MySpecificCharacter` menciptakan hard dependency memori terhadap aset tersebut.
- **Blueprint Interface (BPI) - Solusi Decoupled:**
  - Buat Interface (contoh: `BPI_Interactable`).
  - Tambahkan fungsi seperti `Interact(InstigatorActor)`.
  - Implementasikan interface pada aktor target (Pintu, Peti Harta, NPC).
  - Panggil pesan interface langsung tanpa perlu mengetahui kelas spesifik aktor tersebut.
- **Event Dispatchers (Observer Pattern):**
  - Gunakan dispatcher saat satu aktor ingin menyiarkan peristiwa (contoh: `OnHealthDepleted`) ke pendengar mana pun (UI HUD, Sound Manager, Achievement Tracker) tanpa referensi langsung balik.

### 4. UI & Widget Interaction (UMG)
- Buat User Widget (`WBP_MainHUD`, `WBP_Inventory`).
- **Event-Driven UI (Bukan Function Binding):**
  - Hindari mengikat (binding) variabel progress bar darah langsung ke fungsi binding di panel properti, karena binding dipanggil setiap frame (sama seperti Tick).
  - Gunakan pendekatan event-driven: Daftarkan widget ke event dispatch karakter, dan perbarui nilai progress bar hanya saat nilai nyawa benar-benar berubah.
- Kelola input mode: `Set Input Mode Game Only`, `Set Input Mode Game and UI`, atau `Set Input Mode UI Only`.

### 5. Debugging & Optimasi Blueprint
- Gunakan fitur **Blueprint Debugger**: Pasang breakpoint (F9) pada node untuk membekukan game dan menginspeksi nilai pin data pada runtime.
- Gunakan node `Print String` dengan durasi dan warna kategori berbeda saat pengetesan awal.
- Analisis penggunaan memori aktor menggunakan tools **Size Map** dan **Reference Viewer** di Content Browser untuk mendeteksi dependency chains raksasa yang tidak sengaja tertarik ke memori RAM.

## ## Best Practices
1. **Nodal Organization & Readability:** Gunakan shortcut `C` untuk membuat Comment Box berwarna pada blok node logika yang saling berkaitan. Selalu luruskan alur kabel (shortcut `Q` untuk align) dan gunakan Reroute Nodes (Double Click pada kabel).
2. **Kategori Variabel:** Selalu beri kategori (`Category`) pada variabel dan fungsi di panel My Blueprint agar terorganisir dengan rapi.
3. **Pemberian Nama Terstandarisasi:** Gunakan konvensi prefix Unreal: `BP_` untuk Blueprint Actor, `WBP_` untuk Widget Blueprint, `BPI_` untuk Blueprint Interface, `E_` untuk Enumeration, `S_` untuk Struct.
4. **Hindari Node Delay di Dalam Loop:** Jangan meletakkan node `Delay` di dalam `For Each Loop` standar karena loop akan langsung selesai seketika; gunakan custom macro reentrant atau Timer.
5. **Blueprint Nativization / C++ Migration Path:** Jika suatu logika Blueprint terbukti membebani CPU (terdeteksi via Unreal Insights / Profiler), pertimbangkan untuk memindahkan fungsi tersebut ke C++ dan membukanya kembali ke Blueprint dengan `UFUNCTION(BlueprintCallable)`.

## ## Referensi Tools
- **Editor Panels:** Blueprint Editor, UMG Designer, Behavior Tree & Blackboard Editor, My Blueprint Tree, Details Panel.
- **Profiling & Diagnostics:** Unreal Insights, Blueprint Debugger, Visual Logger (`vlog`), Output Log console.
- **Node Kunci:** `Branch`, `Switch on Enum`, `Sequence`, `Gate`, `DoOnce`, `Set Timer by Event`, `Get Actor of Class` (gunakan dengan sangat hati-hati).
