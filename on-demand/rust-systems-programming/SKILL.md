---
name: rust-systems-programming
description: Rust ownership, lifetimes, traits, async Tokio, error handling, reqwest HTTP
tags: [rust, systems, ownership, async, tokio, traits, error-handling, cargo]
tier: on-demand
version: 1.0.0
---

# Rust Systems Programming

## Ownership
```rust
let s1 = String::from("hello");
let s2 = s1;             // s1 moved -- no longer valid
let s3 = s2.clone();     // deep copy
let len = calc_len(&s2); // borrow (read-only)

fn calc_len(s: &String) -> usize { s.len() }
```

## Traits
```rust
trait Drawable {
    fn draw(&self);
    fn area(&self) -> f64;
}

struct Circle { radius: f64 }
impl Drawable for Circle {
    fn draw(&self) { println!("Circle r={}", self.radius); }
    fn area(&self) -> f64 { std::f64::consts::PI * self.radius.powi(2) }
}

fn print_shapes(shapes: &[Box<dyn Drawable>]) {
    for s in shapes { s.draw(); }
}
```

## Error Handling
```rust
use thiserror::Error;

#[derive(Error, Debug)]
enum AppError {
    #[error("Parse: {0}")] Parse(#[from] std::num::ParseIntError),
    #[error("IO: {0}")] Io(#[from] std::io::Error),
    #[error("Not found: {0}")] NotFound(String),
}

fn parse(input: &str) -> Result<u32, AppError> {
    let v: u32 = input.trim().parse()?;
    if v == 0 { Err(AppError::NotFound("zero".into())) } else { Ok(v) }
}
```

## Async Tokio
```rust
use tokio::net::TcpListener;
use tokio::io::{AsyncReadExt, AsyncWriteExt};

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    let listener = TcpListener::bind("0.0.0.0:8080").await?;
    loop {
        let (mut socket, _) = listener.accept().await?;
        tokio::spawn(async move {
            let mut buf = vec![0u8; 1024];
            if let Ok(n) = socket.read(&mut buf).await {
                let _ = socket.write_all(&buf[..n]).await;
            }
        });
    }
}
```

## reqwest HTTP
```rust
use reqwest::Client;
use serde::Deserialize;
#[derive(Deserialize)] struct User { id: u32, name: String }

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    let users: Vec<User> = Client::new()
        .get("https://jsonplaceholder.typicode.com/users")
        .send().await?.json().await?;
    for u in &users { println!("{}: {}", u.id, u.name); }
    Ok(())
}
```

## Cargo.toml
```toml
[dependencies]
tokio = { version = "1", features = ["full"] }
reqwest = { version = "0.12", features = ["json"] }
serde = { version = "1", features = ["derive"] }
serde_json = "1"
anyhow = "1"
thiserror = "1"
```

## Tips
- anyhow for apps (easy), thiserror for libraries (typed)
- cargo clippy for linting, cargo flamegraph for profiling
- Arc<Mutex<T>> for shared mutable state across threads
- Prefer Arc<RwLock<T>> when reads outnumber writes