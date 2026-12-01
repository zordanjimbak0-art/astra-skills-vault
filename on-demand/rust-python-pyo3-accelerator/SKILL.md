---
name: rust-python-pyo3-accelerator
description: Akselerasi skrip Python 50x-100x bebas GIL menggunakan ekstensi native Rust (PyO3/maturin atau ctypes cdylib DLL).
tags: [rust, python, pyo3, ffi, ctypes, performance, dll]
tier: on-demand
version: 1.0.0
---

# Rust-Python Accelerator (FFI `ctypes` & `PyO3`)

## Metode 1: Zero-Dependency FFI via `cdylib` + Python `ctypes` (Paling Cepat & Tanpa Setup)
Tidak memerlukan `maturin` atau build wheel—cukup kompilasi `.dll` murni lalu panggil dari Python!

### `src/lib.rs`
```rust
#[no_mangle]
pub unsafe extern "C" fn xor_buffer_fast(ptr: *mut u8, len: usize, key: u8) {
    let slice = std::slice::from_raw_parts_mut(ptr, len);
    for b in slice.iter_mut() {
        *b ^= key;
    }
}
```
Kompilasi: `rustc --crate-type cdylib -C opt-level=3 src/lib.rs -o fast_core.dll`

### Pemanggilan dari Python
```python
import ctypes

lib = ctypes.CDLL("./fast_core.dll")
lib.xor_buffer_fast.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_uint8]
lib.xor_buffer_fast.restype = None

buf = ctypes.create_string_buffer(b"ASTRA_PAYLOAD", 13)
lib.xor_buffer_fast(buf, 13, 0x5A)
```

## Metode 2: Modul Native `PyO3` (`maturin develop --release`)
Gunakan `py.allow_threads(|| ...)` di dalam fungsi `#[pyfunction]` untuk melepas Python GIL sepenuhnya dan menjalankan 12-thread Ryzen 5 5600 secara paralel.
