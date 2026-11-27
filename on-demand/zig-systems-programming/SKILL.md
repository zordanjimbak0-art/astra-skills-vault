---
name: zig-systems-programming
description: "Pemrograman sistem Zig, compile-time evaluation, interop C."
---

# Zig Systems Programming

Panduan komprehensif untuk rekayasa perangkat lunak tingkat rendah menggunakan bahasa pemrograman Zig. Skill ini mencakup pengelolaan memori eksplisit, evaluasi waktu kompilasi (`comptime`), integrasi langsung dengan C ABI tanpa overhead, pembuatan custom allocator, dan kompilasi silang tanpa ketergantungan eksternal yang rumit.

## Deskripsi
Zig adalah bahasa pemrograman sistem modern yang dirancang untuk menggantikan C dengan fokus pada kesederhanaan, keterbacaan, dan kendali penuh terhadap alokasi memori. Tidak ada hidden control flow, tidak ada alokasi memori implisit, dan tidak ada preprocessor makro. Evaluasi waktu kompilasi dijalankan melalui fitur `comptime` yang kuat, memungkinkan metaprogramming tanpa DSL tambahan.

Skill ini dirancang untuk agen ASTRA AI guna membantu Komandan DAFFA dalam:
- Mengembangkan pustaka sistem biner berkinerja ultra-tinggi dan footprint kecil.
- Mengontrol alokasi memori secara ketat menggunakan pola `std.mem.Allocator`.
- Melakukan interoperabilitas C secara transparan via `@cImport` dan `@cInclude`.
- Melakukan cross-compilation instan ke berbagai arsitektur CPU dan OS target (`zig build -Dtarget=...`).
- Menulis kode generik yang aman tanpa overhead runtime melalui `comptime`.

## Kapan Menggunakan
- Saat membangun utilitas CLI performa tinggi, engine sistem, game engine core, atau parser biner.
- Ketika proyek membutuhkan integrasi erat dengan pustaka C warisan (legacy C libraries) tanpa wrapper bindings rumit.
- Saat menargetkan platform embedded, WebAssembly freestanding, atau binary mandiri tanpa libc (`-target x86_64-windows-gnu` / `x86_64-linux-musl`).
- Ketika kontrol presisi atas alokasi memori (arena, stack, pool, GPA) diperlukan untuk mencegah kebocoran memori.
- Saat membutuhkan pengganti `make` atau `cmake` menggunakan `build.zig` yang terintegrasi penuh.

## Prosedur

### 1. Inisialisasi Proyek Zig
Gunakan build runner bawaan Zig untuk membuat template proyek:
```bash
# Inisialisasi proyek aplikasi executable
zig init

# Menjalankan build dan test
zig build
zig test src/main.zig
```

### 2. Pola Alokasi Memori Eksplisit (GeneralPurposeAllocator & ArenaAllocator)
Selalu teruskan allocator ke dalam fungsi atau struct yang membutuhkan alokasi memori dinamis:
```zig
const std = @import("std");

pub fn main() !void {
    var gpa = std.heap.GeneralPurposeAllocator(.{}){};
    defer {
        const check = gpa.deinit();
        if (check == .leak) @panic("Memory leak terdeteksi!");
    }
    const allocator = gpa.allocator();

    // Arena allocator untuk alokasi sementara yang dibersihkan sekaligus
    var arena = std.heap.ArenaAllocator.init(allocator);
    defer arena.deinit();
    const arena_allocator = arena.allocator();

    var list = std.ArrayList(u32).init(arena_allocator);
    try list.append(42);
    try list.append(1337);

    std.debug.print("Panjang list: {d}\n", .{list.items.len});
}
```

### 3. Pemanfaatan Metaprogramming `comptime`
Gunakan `comptime` untuk validasi tipe, pengulangan loop statis, dan pembuatan tipe dinamis:
```zig
fn Matrix(comptime T: type, comptime rows: usize, comptime cols: usize) type {
    return struct {
        data: [rows][cols]T,
        pub fn init(val: T) @This() {
            return .{ .data = [_][cols]T{[_]T{val} ** cols} ** rows };
        }
    };
}
```

### 4. Interoperabilitas C Tanpa Bindgen Tambahan
Zig mampu mengompilasi file C secara langsung dan mengimpor header C:
```zig
const c = @cImport({
    @cInclude("stdio.h");
    @cInclude("stdlib.h");
});

pub fn main() void {
    _ = c.printf("Halo dari interoperabilitas C di Zig!\n");
}
```

### 5. Kompilasi Silang (Cross-Compilation) Mandiri
Zig bertindak sebagai compiler C/C++ dan Zig universal:
```bash
# Kompilasi untuk Linux x86_64 dengan Musl
zig build-exe src/main.zig -target x86_64-linux-musl -O ReleaseSmall

# Kompilasi untuk Windows x86_64
zig build-exe src/main.zig -target x86_64-windows-gnu -O ReleaseFast
```

## Best Practices
1. **Pass Allocator Explicitly:** Jangan gunakan alokasi global kecuali mutlak diperlukan. Sertakan parameter `allocator: std.mem.Allocator` di setiap fungsi pembuat objek.
2. **Always Use `defer` for Cleanup:** Pasangkan setiap alokasi atau pembukaan handle file dengan `defer allocator.free(slice)` atau `defer file.close()` tepat di baris berikutnya.
3. **Pilih Mode Rilis yang Tepat:**
   - `Debug`: Safety checks penuh, compile cepat, unoptimized.
   - `ReleaseSafe`: Optimasi tinggi namun mempertahankan pemeriksaan bounds dan safety.
   - `ReleaseFast`: Optimasi maksimal, safety checks dimatikan untuk performa ekstrem.
   - `ReleaseSmall`: Mengutamakan ukuran biner minimal (strip symbols, opt size).
4. **Hindari Undefined Behavior:** Gunakan `std.debug.assert` untuk verifikasi invarian logika program.
5. **Gunakan `build.zig` Idiomatis:** Definisikan dependencies menggunakan package manager `build.zig.zon` bawaan Zig.

## Referensi Tools
- **Compiler CLI:** `zig` (`zig run`, `zig test`, `zig build`, `zig cc`, `zig c++`)
- **LSP / Editor Support:** `zls` (Zig Language Server)
- **Formatting:** `zig fmt <file.zig>`
- **Package Manager:** `build.zig.zon`
- **Documentation Generator:** `zig test -femit-docs`
