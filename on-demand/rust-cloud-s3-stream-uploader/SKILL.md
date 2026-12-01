---
name: rust-cloud-s3-stream-uploader
description: Arsitektur streaming uploader S3/Archive.org skala puluhan GB dengan Body::sized, Smart Adaptive ZIP, dan HUD telemetri lokal.
tags: [rust, s3, archive-org, streaming, zip, cloud, uploader]
tier: on-demand
version: 1.0.0
---

# Rust Multi-GB Cloud S3 Stream Uploader

## 1. Prinsip Anti-OOM & Anti-Timeout untuk File >20 GB
1. **Staging di Drive D:** Jangan pernah menaruh file `.zip` sementara >5 GB di `%TEMP%` (Drive C), arahkan ke `D:\...\.tmp_staging`.
2. **Exact `Content-Length` tanpa Chunked Encoding:** Server S3 seperti `s3.us.archive.org` menolak `Transfer-Encoding: chunked`. Gunakan `reqwest::blocking::Body::sized(reader, exact_len)` dengan `.http1_only()` dan `.timeout(None)`.
3. **Smart Adaptive ZIP:** Simpan file ber-entropi tinggi (`.pak`, `.ucas`, `.mp4`, `.bik`, `.ogg`, `.wem`, `.bank`) dengan `CompressionMethod::Stored` (0 beban CPU), dan kompresi `Deflated` level 6 untuk aset lainnya.

## 2. Pola `ProgressReader` Streaming (<15 MB RAM untuk File 30 GB)
```rust
use reqwest::blocking::{Body, Client};
use std::fs::File;
use std::io::Read;

pub fn put_fixed_stream<R: Read + Send + 'static>(
    client: &Client,
    url: &str,
    auth: &str,
    reader: R,
    file_size: u64,
) -> reqwest::Result<reqwest::blocking::Response> {
    client
        .put(url)
        .header("Authorization", auth)
        .header("Content-Length", file_size.to_string())
        .body(Body::sized(reader, file_size))
        .send()
}
```
