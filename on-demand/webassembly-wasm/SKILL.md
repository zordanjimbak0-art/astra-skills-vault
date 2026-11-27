---
name: webassembly-wasm
description: "Kompilasi dan eksekusi modul WebAssembly (WASM) untuk performa native."
---

# WebAssembly (WASM) Native Performance Engineering

Modul keahlian khusus untuk mengompilasi, mengintegrasikan, dan mengoptimalkan modul biner WebAssembly (WASM) berkecepatan mendekati native di peramban web (browser) dan lingkungan server runtime (Node.js, Wasmer, Wasmtime).

## Deskripsi
Keahlian ini mencakup alur kerja kompilasi bahasa berkinerja tinggi seperti Rust (via `wasm-pack`, `wasm-bindgen`) dan C/C++ (via Emscripten SDK `emcc`) menjadi modul biner `.wasm`. Meliputi pengelolaan alokasi memori linear bersama (`WebAssembly.Memory`), pertukaran data kompleks (string, array buffer, struct), threading via SharedArrayBuffer & Web Workers, optimasi ukuran biner (`wasm-opt`), serta pemanfaatan WebAssembly System Interface (WASI) untuk komputasi edge dan serverless.

## Kapan Menggunakan
- Membutuhkan performa komputasi intensif di browser: pengolahan video/audio real-time, manipulasi gambar, kriptografi, rendering 3D/physics simulation.
- Melakukan porting library lawas atau game engine berbasis C/C++ / Rust ke platform web.
- Menjalankan algoritma machine learning (ML inference) langsung di sisi klien tanpa latensi panggilan server API.
- Membangun aplikasi desktop hybrid (Electron, Tauri) dengan komputasi aman berkecepatan native.
- Menerapkan arsitektur plugin modular berkotak pasir (sandboxed isolation) menggunakan WASM / WASI.

## Prosedur
1. **Penyusunan Kode Sumber (Contoh Rust):**
   - Tambahkan target arsitektur WASM: `rustup target add wasm32-unknown-unknown`.
   - Gunakan anotasi `#[wasm_bindgen]` pada fungsi Rust yang ingin diekspor ke JavaScript:
     ```rust
     use wasm_bindgen::prelude::*;

     #[wasm_bindgen]
     pub fn compute_heavy_task(input: &[u8]) -> Vec<u8> {
         // Algoritma komputasi performa tinggi
     }
     ```
2. **Kompilasi & Pembuatan Binding JS:**
   - Gunakan `wasm-pack` untuk memproduksi biner WASM sekaligus file glue code TypeScript/JS:
     ```bash
     wasm-pack build --target web --release
     ```
   - Untuk C/C++, gunakan Emscripten:
     ```bash
     emcc -O3 my_code.cpp -s WASM=1 -s EXPORTED_FUNCTIONS="['_my_func']" -o my_code.js
     ```
3. **Pemuatan Modul WASM di Browser (Streaming Compilation):**
   - Muat dan instansiasi secara asynchronous dan hemat memori menggunakan WebAssembly Streaming API:
     ```javascript
     import init, { compute_heavy_task } from './pkg/my_wasm_module.js';

     async function run() {
         await init();
         const result = compute_heavy_task(data);
     }
     run();
     ```
4. **Optimasi Ukuran Biner (Binary Size Optimization):**
   - Jalankan tool `wasm-opt` dari Binaryen dengan flag agresif:
     ```bash
     wasm-opt -Oz -o output.wasm input.wasm
     ```
   - Aktifkan LTO (Link Time Optimization) dan stripping debug symbols (`strip = "symbols"` pada `Cargo.toml`).
5. **Manajemen Memori & Zero-Copy:**
   - Gunakan pointer dan panjang buffer untuk mentransfer data besar antara JavaScript TypedArray (`Uint8Array`) dan memori linear WASM tanpa melakukan duplikasi data (zero-copy memory sharing).

## Best Practices
- **Streaming Compilation:** Selalu gunakan `WebAssembly.instantiateStreaming` daripada mengambil binary utuh dengan `fetch()` kemudian di-instantiate, agar kompilasi JIT browser berjalan paralel saat file biner sedang diunduh melalui jaringan.
- **Offload ke Web Workers:** Komputasi WASM yang memakan waktu lebih dari 16 milidetik wajib dijalankan di Web Worker terpisah agar UI thread utama browser tidak mengalami frame drop atau macet (freeze).
- **Minimalkan Boundary Crossing:** Memanggil fungsi melintasi batas JS dan WASM memiliki biaya overhead. Gabungkan data dalam satu batch panggilan daripada memanggil fungsi WASM ribuan kali dalam loop kecil.
- **Memory Leak Vigilance:** Untuk objek yang dialokasikan di dalam memori WebAssembly dari Rust/C++, pastikan ada fungsi pembebasan memori eksplisit (`free` atau `drop`) saat objek tidak lagi dibutuhkan oleh JavaScript.
- **Content-Type Header:** Pastikan web server menyajikan file `.wasm` dengan MIME type resmi: `application/wasm`.

## Referensi Tools
- **wasm-pack & wasm-bindgen:** Toolchain modern untuk kompilasi dan interop Rust ke WASM.
- **Emscripten SDK (`emcc`):** Compiler suite lengkap untuk mengonversi kode C/C++ ke WASM.
- **Binaryen (`wasm-opt`):** Optimizer biner WebAssembly untuk reduksi ukuran file drastis.
- **Wasmtime / Wasmer:** Standalone WASM runtime untuk server dan edge computing.
- **Twiggy:** Tool code size profiler khusus untuk menganalisis isi biner WebAssembly.
