---
name: emulator-debugging
description: "Debugging game melalui emulator (RetroArch, PCSX2, Dolphin)."
---

# Emulator Debugging

## Deskripsi
Skill ini mencakup teknik debugging game yang berjalan di dalam emulator konsol (PS1, PS2, GBA, N64, GameCube, Wii, DS). Memanfaatkan fitur debugging bawaan emulator seperti memory viewer, breakpoint, trace log, dan register inspection.

## Kapan Menggunakan
- Ketika perlu men-debug logika game retro yang berjalan di emulator
- Ketika mencari alamat memori untuk cheat code atau game mod
- Ketika menganalisis algoritma game melalui trace CPU emulasi
- Ketika membuat cheat table atau GameShark/Action Replay code

## Prosedur

### 1. Emulator dengan Fitur Debug Terbaik
| Platform | Emulator | Fitur Debug |
|----------|----------|-------------|
| PS1 | DuckStation, no$psx | Memory viewer, breakpoint, VRAM viewer |
| PS2 | PCSX2 | Debugger panel, memory dump, EE/IOP regs |
| GBA | mGBA, no$gba | Memory viewer, I/O registers, tile viewer |
| N64 | Project64 (debug) | Memory viewer, breakpoint, RSP debug |
| GameCube/Wii | Dolphin | Code view, memory, breakpoint, registers |
| NDS | DeSmuME, melonDS | Memory viewer, ARM7/ARM9 debug |
| SNES | bsnes/higan | CPU trace, memory viewer, VRAM |

### 2. Dolphin Debugger (GameCube/Wii)
```
1. Buka Dolphin > Options > Configuration > Interface > Enable Debugging UI
2. View > Code / Memory / Register / Breakpoints
3. Code View: Disassembly PowerPC, set breakpoint di instruksi
4. Memory View: Browse RAM real-time, search hex pattern
5. Register View: Monitor r0-r31, floating point, condition register
```

### 3. PCSX2 Debugger (PS2)
```
1. Debug > Open Debugger (atau Ctrl+D di versi lama)
2. Tab Disassembly: MIPS R5900 instructions
3. Tab Memory: Search, hex view, ASCII view
4. Tab Breakpoints: Execution, memory read/write
5. Tab Threads: EE, IOP, VU0, VU1 thread status
```

### 4. Teknik Memory Search
```
Langkah pencarian nilai HP = 100:
1. Search exact value: 100 (32-bit)
2. Dalam game, terima damage sehingga HP = 85
3. Search: decreased value atau exact 85
4. Ulangi sampai tersisa 1-3 alamat
5. Freeze/modify alamat tersebut untuk verifikasi
```

### 5. Membuat Cheat Code
```
# Format Action Replay / GameShark
# PS1: 8-digit address, 4-digit value
800A1234 03E7    # Set [0x800A1234] = 999

# GBA GameShark v3
# 32-bit write
82345678 0000FFFF

# GameCube Action Replay
# 32-bit write: 04XXXXXX YYYYYYYY
04003A00 000003E7  # Write 999 to address 003A00
```

## Best Practices
- Gunakan save state sebelum debugging untuk quick restore
- Catat semua alamat yang ditemukan dalam dokumen referensi
- Pahami arsitektur CPU target (MIPS, ARM, PowerPC) sebelum trace
- Gunakan frame advance untuk debugging frame-by-frame
- Ekspor memory dump untuk analisis offline dengan hex editor

## Referensi Tools
- **Dolphin Emulator**: Debugger GameCube/Wii terbaik
- **PCSX2**: PS2 emulator dengan debugger EE/IOP
- **mGBA**: GBA emulator dengan tools debug lengkap
- **no$gba / no$psx**: Emulator berorientasi debugging
- **Cheat Engine**: Bisa attach ke proses emulator untuk scan memori
- **BizHawk**: Multi-emulator dengan Lua scripting untuk TAS/debug
