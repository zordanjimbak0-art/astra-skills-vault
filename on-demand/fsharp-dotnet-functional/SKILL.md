---
name: fsharp-dotnet-functional
description: "Pemrograman fungsional F# pada .NET, computation expressions."
---

# F# Functional .NET & Metaprogramming Mastery

Panduan komprehensif untuk rekayasa fungsional tingkat lanjut pada platform .NET menggunakan bahasa pemrograman F#. Skill ini mencakup pemanfaatan ekspresi komputasi (*computation expressions* seperti `async`, `task`, dan builder monadic kustom), integrasi data statis menggunakan *Type Providers*, pemodelan domain berbasis aljabar tipe, serta integrasi mulus dengan ekosistem C# dan pustaka .NET Enterprise.

## Deskripsi
F# adalah bahasa pemrograman fungsional utama di ekosistem Microsoft .NET yang menggabungkan kesederhanaan sintaks, sistem tipe statis tingkat tinggi, dan kemampuan interop 100% dengan C# dan pustaka NuGet. Fitur unik F# seperti Type Providers memungkinkan compiler menghasilkan skema tipe secara instan dari sumber eksternal (JSON, XML, SQL, CSV) saat mengetik kode.

Skill ini dirancang untuk agen ASTRA AI guna memandu Komandan DAFFA dalam:
- Mengembangkan backend mikroservis yang tangguh dengan arsitektur Railway-Oriented Programming (ROP).
- Memanfaatkan *Type Providers* untuk validasi skema data eksternal secara statis pada saat kompilasi.
- Merancang DSL monadic kustom melalui *Computation Expressions*.
- Berkolaborasi mulus antara proyek F# dan basis kode C#/.NET yang sudah ada.
- Menulis kode asinkronus performa tinggi menggunakan builder `task { ... }` bawaan .NET modern.

## Kapan Menggunakan
- Saat merancang sistem backend yang memproses logika bisnis kompleks tanpa null reference exceptions.
- Ketika mengonsumsi format data semi-terstruktur (API JSON, basis data SQL, sheet CSV) dengan jaminan *type-safe* tanpa kode DTO manual.
- Saat membuat pipeline ETL atau komputasi paralel data science pada platform .NET.
- Ketika ingin mengimplementasikan Railway-Oriented Programming untuk alur kerja yang terdiri dari banyak langkah validasi.
- Saat memperkaya ekosistem solusi .NET/C# yang ada dengan modul analitik berbasis F#.

## Prosedur

### 1. Inisialisasi Proyek .NET Menggunakan CLI
Buat dan jalankan proyek F# menggunakan perkakas standar .NET SDK:
```bash
# Membuat aplikasi web minimal atau console F#
dotnet new console -lang "F#" -n FSharpCoreService

# Menambahkan paket Type Provider resmi
dotnet add package FSharp.Data

# Menjalankan proyek
dotnet run --project FSharpCoreService
```

### 2. Railway-Oriented Programming (ROP) Menggunakan Result & Pattern Matching
Mengatur alur data dengan mengalirkan fungsi melalui operator pipa (`|>`) dan binding Result:
```fsharp
module LayananPengguna

type User = { Id: int; Nama: string; Email: string }
type ValidationError = 
    | NamaKosong 
    | EmailTidakValid of string

let validasiNama user =
    if System.String.IsNullOrWhiteSpace(user.Nama) 
    then Error NamaKosong 
    else Ok user

let validasiEmail user =
    if user.Email.Contains("@") 
    then Ok user 
    else Error (EmailTidakValid user.Email)

let simpanKeDatabase user =
    printfn "Menyimpan pengguna %s (%s) ke database." user.Nama user.Email
    Ok user

// Pipeline terpadu
let daftarkanPengguna rawUser =
    rawUser
    |> validasiNama
    |> Result.bind validasiEmail
    |> Result.bind simpanKeDatabase
```

### 3. Pemanfaatan Type Providers (FSharp.Data)
Type Provider mengekstrak skema tipe langsung dari contoh data sampel:
```fsharp
open FSharp.Data

// Type Provider membaca struktur JSON secara statis
type LaporanCuaca = JsonProvider<""" {"lokasi": "Jakarta", "suhu": 31.5, "kondisi": "Cerah"} """>

let prosesDataCuaca (jsonString: string) =
    let data = LaporanCuaca.Parse(jsonString)
    printfn "Kota: %s, Suhu: %.1f C" data.Lokasi data.Suhu
```

### 4. Computation Expressions Kustom
Membangun builder kustom untuk menyederhanakan alur kerja bersyarat (Option/Maybe builder):
```fsharp
type MaybeBuilder() =
    member _.Bind(m, f) = Option.bind f m
    member _.Return(x) = Some x

let maybe = MaybeBuilder()

let hitungNilai (aOpt: int option) (bOpt: int option) =
    maybe {
        let! a = aOpt
        let! b = bOpt
        return a + b
    }
```

### 5. Interoperabilitas Dua Arah dengan C#
F# dapat memanggil pustaka C# dan mengekspor kelas yang ramah untuk dikonsumsi C#:
```fsharp
namespace LayananInterop

open System.Threading.Tasks

// Class ramah C# dengan attribut CLIMutable
[<CLIMutable>]
type DtoHasil = { Pesan: string; Sukses: bool }

type LayananAstra() =
    member _.JalankanAsync() : Task<DtoHasil> =
        task {
            do! Task.Delay(100)
            return { Pesan = "Misi Berhasil"; Sukses = true }
        }
```

## Best Practices
1. **Prioritaskan Immutability:** Gunakan rekaman (`record`) dan `let` binding biasa; hindari kata kunci `mutable` kecuali dalam loop mikro-benchmark kritis.
2. **Gunakan Discriminated Unions untuk Error:** Hindari melempar `System.Exception`; gunakan tipe data diskriminan bersama `Result<'T, 'TError>`.
3. **Manfaatkan `task { ... }` daripada `async { ... }`:** Pada .NET 6/7/8+, gunakan builder `task` bawaan untuk interop langsung dengan `System.Threading.Tasks.Task` tanpa alokasi wrapper `Async<'T>`.
4. **Hindari Primitive Obsession:** Bungkus tipe primitif dalam Single-Case Discriminated Unions (contoh: `type OrderId = OrderId of string`) agar tidak tertukar saat kompilasi.
5. **Gunakan Fantomas untuk Format Otomatis:** Pasang tool `fantomas` untuk standarisasi gaya penulisan kode F# di seluruh repositori.

## Referensi Tools
- **SDK CLI:** `dotnet` (`dotnet build`, `dotnet fsi`, `dotnet run`)
- **Package Manager:** NuGet / Paket
- **Code Formatter:** `fantomas`
- **Interactive REPL:** F# Interactive (`dotnet fsi`)
- **Language Server:** Ionide-FSharp (OmniSharp/LSP)
