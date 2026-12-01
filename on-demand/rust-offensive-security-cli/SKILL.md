---
name: rust-offensive-security-cli
description: Pembangunan security scanner async kecepatan tinggi, fuzzer HTTP, audit JWT/hash paralel, dan CLI pentest otorisasi penuh.
tags: [rust, security, pentest, scanner, tokio, fuzzer, cli]
tier: on-demand
version: 1.0.0
---

# Rust Offensive Security & High-Speed Recon CLI

## 1. Concurrent Async Port / Endpoint Prober (`tokio` + `Semaphore`)
Batasi konkurensi dengan `Semaphore` agar tidak memicu exhaustion socket Windows:
```rust
use std::sync::Arc;
use tokio::net::TcpStream;
use tokio::sync::Semaphore;
use tokio::time::{timeout, Duration};

pub async fn scan_ports(host: &str, ports: &[u16]) -> Vec<u16> {
    let sem = Arc::new(Semaphore::new(256));
    let mut handles = Vec::new();
    for &port in ports {
        let permit = sem.clone().acquire_owned().await.unwrap();
        let target = format!("{}:{}", host, port);
        handles.push(tokio::spawn(async move {
            let _p = permit;
            timeout(Duration::from_millis(600), TcpStream::connect(&target))
                .await
                .ok()
                .and_then(|r| r.ok())
                .map(|_| port)
        }));
    }
    let mut open = Vec::new();
    for h in handles {
        if let Ok(Some(p)) = h.await { open.push(p); }
    }
    open
}
```

## 2. Parallel Hash / HMAC JWT Auditor (`rayon`)
```rust
use rayon::prelude::*;
use sha2::{Sha256, Digest};

pub fn crack_sha256(target_hex: &str, wordlist: &[String]) -> Option<String> {
    let target = hex::decode(target_hex).ok()?;
    wordlist.par_iter().find_any(|w| {
        let mut hasher = Sha256::new();
        hasher.update(w.as_bytes());
        hasher.finalize().as_slice() == target.as_slice()
    }).cloned()
}
```
