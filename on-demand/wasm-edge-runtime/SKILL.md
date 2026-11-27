---
name: wasm-edge-runtime
description: "Runtime WASM di edge computing (WasmEdge, Wasmer)."
---

# WebAssembly Edge Runtimes & Universal Plugin Systems

Panduan komprehensif untuk implementasi runtime WebAssembly (WASM) pada infrastruktur edge computing dan arsitektur plugin universal. Skill ini mencakup pemanfaatan mesin runtime non-browser seperti WasmEdge, Wasmer, dan Wasmtime, implementasi standar WebAssembly System Interface (WASI), komputasi nirserver (*serverless functions*) dengan latensi cold-start sub-milidetik, serta perancangan sistem plugin yang terisolasi aman (*sandboxed execution*).

## Deskripsi
WebAssembly kini telah berevolusi melampaui peramban web menjadi format biner universal yang aman, cepat, dan portabel untuk lingkungan cloud edge, container ringan, dan arsitektur plugin tersemat. Dibandingkan container Linux konvensional (Docker), WASM edge runtimes menawarkan startup time dalam hitungan mikrodetik, konsumsi memori hanya beberapa kilobyte, dan batas isolasi memori linier (*sandboxing*) yang ketat secara default.

Skill ini dirancang untuk agen ASTRA AI guna memandu Komandan DAFFA dalam:
- Mengonfigurasi dan mengoperasikan runtime WASM edge mutakhir seperti WasmEdge dan Wasmer.
- Mengompilasi modul dari berbagai bahasa (Rust, C/C++, Go/TinyGo, Zig) ke target `wasm32-wasi` atau `wasm32-unknown-unknown`.
- Membangun arsitektur plugin universal yang aman di mana kode pihak ketiga dapat dijalankan tanpa risiko akses file sistem ilegal.
- Mengintegrasikan fungsi serverless pada CDN edge (Cloudflare Workers, Fastly Compute, Vercel Edge).
- Menghubungkan fungsi host native dengan modul guest WASM melalui WASI dan modul import/export kustom.

## Kapan Menggunakan
- Saat membangun aplikasi yang membutuhkan eksekusi kode untrusted / ekstensi pengguna (modding, filter data, smart bot logic) secara terisolasi tanpa merusak host.
- Ketika menyebarkan fungsi serverless ke server edge terdistribusi yang menuntut cold-start sub-milidetik dan densitas tinggi.
- Saat membutuhkan format modul biner tunggal yang dapat berjalan identik di Windows, Linux, macOS, dan embedded ARM.
- Ketika menggantikan container OCI berat dengan container WASM berbasis WasmEdge untuk efisiensi server hingga 10x lipat.
- Saat mengimplementasikan pipeline data transformasi (seperti Envoy WASM filter pada API Gateway).

## Prosedur

### 1. Mempersiapkan Alat Kompilasi Target WASI
Gunakan toolchain Rust atau Zig untuk menghasilkan biner target `wasm32-wasi`:
```bash
# Menambahkan target WASI pada Rust
rustup target add wasm32-wasi

# Membangun biner rilis teroptimasi
cargo build --target wasm32-wasi --release

# Optimasi ukuran biner dengan wasm-opt
wasm-opt -Oz target/wasm32-wasi/release/plugin.wasm -o plugin_min.wasm
```

### 2. Menjalankan Modul Menggunakan Runtime WasmEdge & Wasmer
Menjalankan biner WASI langsung dari command line:
```bash
# Menjalankan modul menggunakan Wasmer
wasmer run plugin_min.wasm -- argumen1 argumen2

# Menjalankan dengan batas akses direktori eksplisit pada WasmEdge
wasmedge --dir /data:./folder_lokal plugin_min.wasm
```

### 3. Membangun Plugin Guest Berkinerja Tinggi (Rust WASI)
Contoh implementasi guest yang mengekspor fungsi pemrosesan payload data:
```rust
// Modul Plugin Guest WASI
#[no_mangle]
pub extern "C" fn alokasikan(panjang: usize) -> *mut u8 {
    let mut buffer = Vec::with_capacity(panjang);
    let ptr = buffer.as_mut_ptr();
    std::mem::forget(buffer);
    ptr
}

#[no_mangle]
pub extern "C" fn proses_data(ptr: *mut u8, len: usize) -> i32 {
    let slice = unsafe { std::slice::from_raw_parts_mut(ptr, len) };
    
    // Transformasi data: enkripsi xor sederhana atau sanitasi
    for byte in slice.iter_mut() {
        *byte ^= 0x5A;
    }
    
    len as i32 // Mengembalikan status atau panjang hasil
}
```

### 4. Mengintegrasikan Modul WASM ke Dalam Host Native (Wasmer / Wasmtime)
Menjalankan plugin terisolasi dari aplikasi host (contoh pseudo-arsitektur):
```rust
use wasmtime::*;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let engine = Engine::default();
    let module = Module::from_file(&engine, "plugin_min.wasm")?;
    let mut store = Store::new(&engine, ());
    
    // Inisialisasi instance dalam sandbox
    let instance = Instance::new(&mut store, &module, &[])?;
    let proses = instance.get_typed_func::<(i32, i32), i32>(&mut store, "proses_data")?;
    
    println!("Plugin berhasil diinisialisasi dalam lingkungan sandbox aman!");
    Ok(())
}
```

## Best Practices
1. **Prinsip Hak Akses Minimal (Least Privilege):** Jangan pernah memberikan flag `--dir /` (akses root) pada runtime WASI; hanya mount direktori kerja spesifik yang dibutuhkan modul.
2. **Kecilkan Ukuran Biner:** Selalu gunakan `wasm-opt -Oz` dan strip debug symbols untuk menjaga ukuran file di bawah 1-2 MB agar transmisi jaringan edge instan.
3. **Validasi Modul Sebelum Eksekusi:** Selalu validasi biner WASM menggunakan parser engine (`wasmparser`) sebelum menyimpan atau mengeksekusinya di lingkungan host.
4. **Batasi Konsumsi Sumber Daya (Fuel / Gas Metering):** Pada hosting plugin pihak ketiga, aktifkan mekanisme `set_fuel` atau *epoch interruption* di Wasmtime/Wasmer untuk mencegah loop tanpa akhir (*infinite loops*).
5. **Gunakan Tipe Standar Component Model:** Adopsi standar WebAssembly Component Model (`wit-bindgen`) untuk interoperabilitas tipe data kaya (string, struct, array) antar bahasa tanpa marshal manual.

## Referensi Tools
- **Runtimes:** `wasmedge`, `wasmer`, `wasmtime`
- **Binary Optimizers:** `wasm-opt` (Binaryen), `wasm-strip`
- **Interface Definition:** `wit-bindgen`, Component Model tooling
- **Language Compilers:** `rustc` (`--target wasm32-wasi`), `zig` (`-target wasm32-wasi`), `tinygo`
