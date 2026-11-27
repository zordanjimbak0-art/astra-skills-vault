---
name: cheat-engine-memory-pro
description: "Rekayasa memori runtime game, pointer scan, AOB signature, dan Win32 memory hooking."
---

# 🧬 Cheat Engine & Memory Scanning Pro Skill

Skill ini mengatur metodologi analisis memori runtime game Windows 64-bit dan 32-bit untuk membuat cheat instan yang stabil dan tidak menyebabkan game crash.

## 1. Prinsip Analisis Memori Windows
- **Handle Akses:** Buka proses game menggunakan API Windows `OpenProcess` dengan hak akses `PROCESS_VM_READ | PROCESS_VM_WRITE | PROCESS_VM_OPERATION`.
- **Arsitektur Binary:**
  - Game 64-bit menggunakan pointer 8-byte (`<Q` di Python `struct`).
  - Game 32-bit menggunakan pointer 4-byte (`<I` di Python `struct`).
- **Base Address Resolution:** Cari `ModuleBaseAddress` dari modul `.exe` utama menggunakan `CreateToolhelp32Snapshot`.

## 2. Struktur Cheat Engine Table (*.ct)
- File `.ct` adalah format XML terstruktur yang berisi catatan:
  - `<CheatEntry>`: Nama entri cheat (contoh: Unlimited Health, Infinite Gold).
  - `<Address>`: Formula pointer dinamis (contoh: `"Game.exe"+01234ABC -> +18 -> +24 -> +40`).
  - `<VariableType>`: 4 Bytes, Float, Double, atau Byte Array.
  - `<CheatCodes>`: Skrip perakitan Assembly (x86/x64 ASM) untuk injeksi opcode (seperti NOP-ing instruksi pengurangan nyawa).

## 3. Integrasi Trainer Python Mandiri
Untuk membuat trainer mandiri tanpa harus membuka Cheat Engine:
- Gunakan library `ctypes` bawaan Python untuk memanggil `kernel32.dll`.
- Hubungkan hotkey toggle menggunakan pustaka keyboard Windows standar dengan penanganan khusus keyboard 60% (`CTRL + 1-9`).
