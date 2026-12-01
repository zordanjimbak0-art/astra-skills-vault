---
name: rust-windows-game-hacking-dll
description: Pembuatan trainer eksternal Win32 (RPM/WPM), AOB signature scanner native, dan internal DLL injection (cdylib) ramah keyboard 60%.
tags: [rust, game-hacking, trainer, dll-injection, windows-sys, aob, memory]
tier: on-demand
version: 1.0.0
---

# Rust Windows Game Hacking, Trainer & DLL Injection

## 1. Aturan Wajib Hardware Komandan
- **Hanya Offline / Single-Player:** Dilarang menyentuh game online ber-anticheat.
- **Keyboard 60% Safe:** DILARANG memakai hotkey `F1-F12`, `~`, atau `Numpad`. Gunakan `GetAsyncKeyState(VK_CONTROL)` + `'1'..'9'` (`0x31..0x39`).

## 2. External Memory Trainer (`windows-sys`)
```toml
[dependencies]
windows-sys = { version = "0.61", features = [
    "Win32_Foundation",
    "Win32_System_Threading",
    "Win32_System_Memory",
    "Win32_System_Diagnostics_Debug",
    "Win32_UI_Input_KeyboardAndMouse"
] }
```

```rust
use windows_sys::Win32::System::Diagnostics::Debug::{ReadProcessMemory, WriteProcessMemory};
use windows_sys::Win32::System::Threading::{OpenProcess, PROCESS_ALL_ACCESS};

pub unsafe fn write_u32(pid: u32, addr: usize, val: u32) -> bool {
    let h = OpenProcess(PROCESS_ALL_ACCESS, 0, pid);
    if h.is_null() { return false; }
    let mut written = 0usize;
    let ok = WriteProcessMemory(h, addr as *const _, &val as *const u32 as *const _, 4, &mut written);
    windows_sys::Win32::Foundation::CloseHandle(h);
    ok != 0
}
```

## 3. Fast AOB Pattern Scanner (`??` Wildcard)
```rust
pub fn aob_scan(haystack: &[u8], pattern: &[Option<u8>]) -> Option<usize> {
    haystack.windows(pattern.len()).position(|win| {
        win.iter().zip(pattern).all(|(b, p)| p.map_or(true, |x| *b == x))
    })
}
```

## 4. Internal Proxy / Injected DLL (`cdylib`)
```toml
[lib]
crate-type = ["cdylib"]
```
```rust
use std::ffi::c_void;

#[no_mangle]
pub unsafe extern "system" fn DllMain(_hinst: *mut c_void, reason: u32, _reserved: *mut c_void) -> i32 {
    if reason == 1 { // DLL_PROCESS_ATTACH
        std::thread::spawn(|| {
            // Loop hotkey CTRL+1 (0x11 + 0x31) di thread terpisah agar tidak deadlock Loader Lock
        });
    }
    1
}
```
Build DLL: `cargo build --release` -> menghasilkan `target/release/<nama>.dll`.
