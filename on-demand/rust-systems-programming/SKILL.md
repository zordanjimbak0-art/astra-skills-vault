---
name: rust-systems-programming
description: Rust toolchain Windows GNU (D:\Rust + MinGW64), ownership, Rayon multi-threading, Tokio async, dan profil LTO release.
tags: [rust, systems, cargo, tokio, rayon, mingw64, lto]
tier: on-demand
version: 2.0.0
---

# Rust Systems Programming (ASTRA Windows GNU Edition)

## 1. Environment & Zero-C-Drive Bloat Setup
- `RUSTUP_HOME` = `D:\Rust\.rustup`
- `CARGO_HOME`  = `D:\Rust\.cargo`
- Target Host  = `x86_64-pc-windows-gnu` (Linker: `C:\msys64\mingw64\bin\gcc.exe`, tanpa 6 GB Visual Studio Build Tools).
- Saklar ON/OFF = `python D:\Game\DAFFA_PROJECTS\astra_rust_switch.py --on` / `--off`.

## 2. Optimized Release Profile (`Cargo.toml`)
```toml
[profile.release]
opt-level = 3
lto = "thin"
codegen-units = 1
strip = true
```

## 3. Multi-Core Parallelism (Ryzen 5 5600 - 12 Threads via `rayon`)
```rust
use rayon::prelude::*;

fn hash_chunks(chunks: &[Vec<u8>]) -> Vec<u32> {
    chunks.par_iter().map(|c| crc32fast::hash(c)).collect()
}
```

## 4. Pure-Rust TLS HTTP Client (`reqwest` + `rustls-tls`)
Hindari OpenSSL C-header error di Windows GNU dengan `default-features = false` dan `rustls-tls`:
```toml
[dependencies]
reqwest = { version = "0.12", default-features = false, features = ["json", "rustls-tls", "blocking"] }
serde = { version = "1.0", features = ["derive"] }
serde_json = "1.0"
```

## 5. Thread-Safe State (`Arc<Mutex<T>>`) & High-Speed Buffered I/O
- Selalu bungkus `File` besar dengan `BufReader::with_capacity(4 * 1024 * 1024, f)` dan `BufWriter::with_capacity(8 * 1024 * 1024, out)`.
- Gunakan `Arc<Mutex<State>>` untuk berbagi telemetri antar thread worker dan local HTTP server.
