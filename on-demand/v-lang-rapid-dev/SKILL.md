---
name: v-lang-rapid-dev
description: "Bahasa V untuk rapid development, compile instan."
---

# V-Lang Rapid Development

Panduan komprehensif untuk rekayasa perangkat lunak berkecepatan tinggi menggunakan bahasa pemrograman V (Vlang). Skill ini mencakup pemanfaatan kecepatan kompilasi instan (sub-detik), runtime tanpa garbage collector konvensional (Autofree / Manual memory management), integrasi modul web bawaan `veb`, serta interoperabilitas C tanpa dependensi runtime besar.

## Deskripsi
Bahasa V (Vlang) dirancang dengan filosofi kesederhanaan, keamanan memori tanpa overhead garbage collection runtime besar, dan kecepatan kompilasi luar biasa (mencapai jutaan baris kode per detik). V menggabungkan kemudahan sintaks Go/Python dengan performa eksekusi setara C. Fitur seperti immutable by default, tidak adanya null value (`nil`), dan backend web terintegrasi (`veb`) menjadikan V ideal untuk prototipe cepat hingga layanan backend produksi.

Skill ini dirancang untuk agen ASTRA AI guna memandu Komandan DAFFA dalam:
- Membangun microservices dan REST API berkecepatan tinggi menggunakan framework web `veb`.
- Memanfaatkan kompilasi instan dan fitur Hot Reload (`v -live`) untuk mempercepat siklus pengujian.
- Mengelola memori menggunakan opsi Autofree (`-autofree`) atau alokasi manual deterministik.
- Menghasilkan biner portabel tanpa ketergantungan dinamis pihak ketiga.
- Melakukan transpilasi otomatis dari basis kode C lama ke V via `c2v`.

## Kapan Menggunakan
- Ketika diperlukan pembuatan prototipe aplikasi backend, CLI utility, atau desktop UI dalam waktu singkat.
- Saat siklus iterasi membutuhkan waktu kompilasi di bawah 1 detik untuk alur kerja yang sangat dinamis.
- Ketika aplikasi backend membutuhkan konsumsi RAM minimal (di bawah 10 MB) dengan throughput konkurensi tinggi.
- Saat membangun dashboard web internal atau API microservice menggunakan framework bawaan `veb` tanpa perlu framework pihak ketiga yang berat.
- Dalam pembuatan tool portabel mandiri untuk multi-platform (Windows, Linux, macOS) dengan biner tunggal.

## Prosedur

### 1. Inisialisasi Proyek V
Struktur proyek V sangat sederhana dan bersih:
```bash
# Inisialisasi template proyek baru
v init

# Menjalankan kode secara langsung (kompilasi dalam memori)
v run .

# Membangun executable teroptimasi untuk rilis
v -prod -skip-unused -o server .
```

### 2. Membangun Web Server Menggunakan `veb`
Framework web bawaan V sangat ringan dan mudah dikonfigurasi:
```v
module main

import veb

struct App {
    veb.StaticHandler
}

struct Context {
    veb.Context
}

// Handler untuk endpoint utama
pub fn (app &App) index(mut ctx Context) veb.Result {
    return ctx.text('ASTRA AI System: Layanan V-Lang berjalan optimal!')
}

// Endpoint JSON dengan parameter dinamis
@['/api/status']
pub fn (app &App) status(mut ctx Context) veb.Result {
    return ctx.json({
        'status': 'ONLINE',
        'subsystem': 'V-Rapid-Dev',
        'code': '200'
    })
}

fn main() {
    mut app := &App{}
    veb.run[App, Context](mut app, 8080)
}
```

### 3. Pengembangan Interaktif dengan Hot Reloading (`-live`)
Fitur live code reloading memungkinkan modifikasi logika fungsi tanpa me-restart server:
```v
module main

import time

[live]
fn print_pesan() {
    // Baris ini dapat diubah dan disimpan langsung saat binary berjalan
    println('Status Operasi: SIAP (Versi 1.2)')
}

fn main() {
    for {
        print_pesan()
        time.sleep(1000 * time.millisecond)
    }
}
```
Jalankan dengan:
```bash
v -live run main.v
```

### 4. Manajemen Memori Autofree & Struct Immutability
Secara default semua variabel bersifat `immutable`. Tambahkan kata kunci `mut` secara eksplisit jika nilainya ingin dimutasi:
```v
struct Pengguna {
mut:
    nama  string
    poin  int
}

fn main() {
    mut user := Pengguna{
        nama: 'Komandan DAFFA',
        poin: 100
    }
    user.poin += 50
    println('Pengguna: ${user.nama}, Poin Akhir: ${user.poin}')
}
```
Kompilasi dengan validasi pembersihan memori otomatis:
```bash
v -autofree -prod main.v
```

## Best Practices
1. **Patuhi Prinsip Immutability:** Jangan gunakan `mut` kecuali data tersebut memang benar-benar mengalami perubahan sepanjang siklus hidup eksekusi.
2. **Uji Autofree Secara Berkala:** Saat menggunakan flag `-autofree`, lakukan pengujian regresi memori menggunakan Valgrind atau AddressSanitizer (`-cflags -fsanitize=address`).
3. **Pemanfaatan Result/Option Types:** Tangani error secara deklaratif menggunakan `?` (Option) dan `!` (Result) tanpa try-catch yang lambat: `val := baca_file() or { return err }`.
4. **Optimasi Ukuran Biner:** Gunakan kombinasi flag `-prod -skip-unused` untuk memangkas fungsi yang tidak terpakai sehingga biner akhir sangat ramping.
5. **Gunakan Modul Standar:** Prioritaskan modul standar V (`net.http`, `json`, `os`, `sync`, `veb`) sebelum mengimpor paket eksternal dari `vpm`.

## Referensi Tools
- **CLI Compiler:** `v` (`v run`, `v build`, `v fmt`, `v test`)
- **Package Manager:** `v install <package>` (vpm)
- **Formatting:** `v fmt -w src/`
- **C-to-V Converter:** `c2v`
- **Documentation Tool:** `v doc -f html .`
