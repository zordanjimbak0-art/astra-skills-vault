---
name: keyboard-60-ergonomic-shortcuts
description: "Pemetaan shortcut cerdas keyboard 60 persen pengganti F1-F12 dan numpad."
---

# ⌨️ 60% Keyboard Ergonomic Power Mapping

Panduan pemetaan hotkey cerdas untuk keyboard fisik 60% Komandan DAFFA (tanpa tombol F1-F12, tilde, dan numpad fisik) agar navigasi coding, debugging, dan gaming tetap secepat keyboard full-size.

---

## 1. Aturan Ergonomi Keyboard 60%
- **DILARANG MENGGUNAKAN**: Tombol fisik F1 s/d F12, Numpad 0-9, Tilde (`~`) mandiri.
- **GUNAKAN KOMBINASI DUA JARI**:
  - `Ctrl + Shift + [Huruf]`
  - `Alt + [Huruf]`
  - Pemanfaatan `CapsLock` sebagai Hyper Key / Fn sekunder.

---

## 2. Pemetaan Standar ASTRA untuk Hotkey Penting

| Fungsi Umum | Tombol Standar Lama | Solusi Ergonomis 60% ASTRA |
|---|---|---|
| **Save / Snapshot** | F5 / Quick Save | `Ctrl + S` atau `Alt + S` |
| **Buka Menu Mod / Trainer** | F1 / Insert | `Alt + M` (Menu) |
| **God Mode Toggle** | Numpad 1 | `Ctrl + Shift + 1` |
| **Unlimited Ammo / Gold** | Numpad 2 | `Ctrl + Shift + 2` |
| **Speed Hack Toggle** | Numpad 3 | `Ctrl + Shift + 3` |
| **Reload Script / Refresh** | F5 / Ctrl+R | `Ctrl + R` |
| **Full Screen Toggle** | F11 | `Alt + Enter` |
| **Close / Exit Emergency** | Alt+F4 | `Ctrl + Q` atau `Alt + Q` |

---

## 3. Implementasi Skrip AutoHotkey v2 (Mapping Cerdas)

```autohotkey
#Requires AutoHotkey v2.0
#SingleInstance Force

; Jadikan CapsLock + Angka sebagai pengganti F1-F10
CapsLock & 1::Send "{F1}"
CapsLock & 2::Send "{F2}"
CapsLock & 3::Send "{F3}"
CapsLock & 4::Send "{F4}"
CapsLock & 5::Send "{F5}"
CapsLock & 6::Send "{F6}"
CapsLock & 7::Send "{F7}"
CapsLock & 8::Send "{F8}"
CapsLock & 9::Send "{F9}"
CapsLock & 0::Send "{F10}"

; CapsLock + Escape sebagai Tilde/Grave Accent
CapsLock & Esc::Send "{Text}~"

; Tetap izinkan CapsLock normal jika ditekan bersama Shift
+CapsLock::SetCapsLockState !GetKeyState("CapsLock", "T")
```

---

## 4. Best Practices
1. **Jangan Taruh Hotkey Berbahaya di Dekat WASD**: Hotkey reload game atau cheat jangan diposisikan di tombol `E`, `R`, `F` tanpa modifier untuk menghindari salah tekan saat bertempur.
2. **Gunakan Visual / Sound Feedback**: Berikan suara beep ringan (`winsound.Beep`) saat hotkey cheat aktif agar Komandan tahu fungsinya sudah menyala tanpa harus melihat layar kedua.
