---
name: nim-metaprogramming
description: "Bahasa Nim untuk metaprogramming, macro hygenic."
---

# Nim Metaprogramming & FFI Engineering

Panduan praktis dan terperinci untuk pemrograman bahasa Nim, difokuskan pada kekuatan sistem makro higienis, abstraksi AST (Abstract Syntax Tree), eksekusi kode saat kompilasi, serta interoperabilitas native tanpa hambatan dengan ekosistem C dan C++.

## Deskripsi
Nim menggabungkan ekspresivitas sintaks tingkat tinggi seperti Python dengan efisiensi eksekusi biner sekelas C/C++. Keunggulan utama Nim terletak pada sistem metaprogramming-nya yang berlapis—mulai dari generic types, template sederhana, hingga full macro engine yang dapat memanipulasi pohon sintaks secara langsung saat compile-time tanpa dampak performa di runtime.

Skill ini dirancang untuk agen ASTRA AI guna memandu Komandan DAFFA dalam:
- Membangun Domain-Specific Languages (DSL) ekspresif dan ringkas di Nim.
- Mengotomatisasi boilerplate melalui template dan makro higienis (`macros` module).
- Menghasilkan kode dan perhitungan kompleks pada waktu kompilasi menggunakan blok `static:`.
- Mengintegrasikan library C/C++ secara langsung dengan pragma `{.emit.}`, `{.header.}`, dan `{.importc.}`.
- Mengatur manajemen memori modern melalui runtime ARC/ORC.

## Kapan Menggunakan
- Ketika membutuhkan biner native yang sangat cepat namun ingin mempertahankan sintaksis yang bersih dan ekspresif.
- Saat membuat framework atau ORM yang membutuhkan pemetaan skema deklaratif otomatis melalui manipulasi AST.
- Ketika menghubungkan proyek dengan API C/C++ (misalnya DirectX, Win32 API, OpenGL, atau native driver).
- Saat melakukan komputasi tabel statis (lookup table), enkripsi string statis, atau validasi struktur data langsung pada saat kompilasi.
- Dalam pembuatan tooling backend dan scripting berkecepatan tinggi tanpa dependensi runtime besar.

## Prosedur

### 1. Inisialisasi dan Konfigurasi Nimble
Gunakan paket manajer Nimble untuk mengelola proyek dan dependensi:
```bash
# Inisialisasi paket proyek baru
nimble init

# Mengompilasi file dengan optimasi rilis dan manajemen memori ORC
nim c -d:release --mm:orc -r src/main.nim
```

### 2. Metaprogramming dengan Template (Code Rewriting)
Template menyisipkan kode secara langsung tanpa memanipulasi AST manual:
```nim
template benchmark(benchName: string, code: untyped): untyped =
  block:
    import std/times
    let t0 = cpuTime()
    code
    let elapsed = cpuTime() - t0
    echo "[BENCHMARK] ", benchName, " selesai dalam: ", elapsed, " detik"

# Penggunaan:
benchmark("Loop Pengujian"):
  var total = 0
  for i in 1..1000000:
    total += i
```

### 3. Makro Higienis Menggunakan Manipulasi AST
Manipulasi AST langsung pada waktu kompilasi menggunakan modul `std/macros`:
```nim
import std/macros

macro printVariables(vars: varargs[typed]): untyped =
  result = newStmtList()
  for v in vars:
    let varName = v.toStrLit()
    result.add quote do:
      echo `varName`, " = ", `v`

var kecepatan = 120
var status = "OPTIMAL"
printVariables(kecepatan, status)
# Output: kecepatan = 120; status = OPTIMAL
```

### 4. Eksekusi Compile-Time (`static:`)
Mengeksekusi kode langsung di lingkungan compiler:
```nim
import std/strutils

const lookupTable = static:
  var arr: array[256, int]
  for i in 0..255:
    arr[i] = i * i
  arr

echo "Nilai kuadrat 16: ", lookupTable[16]
```

### 5. Interoperabilitas Native C/C++ (FFI)
Hubungkan langsung fungsi C tanpa overhead glue-code:
```nim
# Memanggil fungsi C standar puts dan Win32 MessageBoxA
proc c_puts(str: cstring): cint {.importc: "puts", header: "<stdio.h>".}
discard c_puts("Pesan langsung dari runtime C!")

# Integrasi header C++ kustom
proc cplusplusAdd(a, b: cint): cint {.importcpp: "Add(@, @)", header: "mymath.hpp".}
```

## Best Practices
1. **Pilih Tingkat Abstraksi yang Tepat:** Gunakan `template` untuk substitusi kode repetitif sederhana, dan gunakan `macro` hanya bila diperlukan inspeksi atau transformasi AST yang mendalam.
2. **Gunakan Memory Manager Modern:** Selalu kompilasi dengan flag `--mm:orc` (atau `--mm:arc`) untuk determinisme memori tanpa siklus jeda Garbage Collector (GC pauses).
3. **Dump AST Saat Debugging Makro:** Gunakan `echo repr(result)` atau `treeRepr(astNode)` di dalam blok makro untuk melihat struktur pohon sintaksis yang dihasilkan.
4. **Jaga Kebersihan Lingkup (Hygiene):** Manfaatkan sifat higienis makro bawaan Nim untuk mencegah tabrakan nama variabel lokal dengan identifier luar.
5. **Kompilasi C++ Backend jika Perlu:** Tambahkan flag `nim cpp` untuk mengompilasi Nim menjadi biner berbasis backend C++ jika membutuhkan integrasi template C++ yang kompleks.

## Referensi Tools
- **Compiler CLI:** `nim` (`nim c`, `nim cpp`, `nim js`)
- **Package Manager:** `nimble` (`nimble build`, `nimble test`, `nimble install`)
- **Language Server:** `nimlsp` / `nimlangserver`
- **Linter & Formatter:** `nimsuggest`, `nimpretty`
- **Standard Modules:** `std/macros`, `std/genasts`, `std/times`
