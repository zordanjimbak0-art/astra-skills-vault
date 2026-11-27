---
name: ocaml-functional
description: "Pemrograman fungsional OCaml, pattern matching, algebraic data types."
---

# OCaml Functional Programming & Systems Engineering

Panduan komprehensif untuk paradigma pemrograman fungsional murni dan aplikatif menggunakan bahasa OCaml. Skill ini mencakup pemodelan domain menggunakan Algebraic Data Types (ADT), pencocokan pola mendalam (*deep pattern matching*), sistem modul canggih (Functors & Signatures), serta otomatisasi alur kerja proyek dengan sistem build modern `dune` dan manajer paket `opam`.

## Deskripsi
OCaml adalah bahasa fungsional multi-paradigma dari keluarga ML yang terkenal dengan sistem tipe statis Hindley-Milner yang sangat kuat, inferensi tipe otomatis sempurna, dan compiler native berkecepatan tinggi. OCaml banyak digunakan dalam rekayasa sistem biner kritis, analisis statis kode, pembuatan compiler (seperti Coq, Rust awal, Flow, Hack), dan sistem keuangan frekuensi tinggi (HFT).

Skill ini dirancang untuk agen ASTRA AI guna memandu Komandan DAFFA dalam:
- Merancang domain bisnis tanpa kemungkinan keadaan ilegal (*make illegal states unrepresentable*) menggunakan tipe varian dan rekaman.
- Mengurai struktur pohon kompleks (AST, JSON, protokol biner) dengan *pattern matching* yang aman dan ekstensif.
- Membangun arsitektur perangkat lunak modular berskala besar menggunakan *Functors* (modul terparameterisasi).
- Menghasilkan biner native teroptimasi atau target JavaScript via Melange / js_of_ocaml.
- Memanfaatkan ekosistem OCaml modern termasuk Dune, OPAM, dan OCamlFormat.

## Kapan Menggunakan
- Saat merancang compiler, interpreter, transpilator bahasa, atau static analyzer.
- Ketika membangun sistem backend kritis yang menuntut keandalan matematika 100% dan zero runtime type error.
- Saat membuat pemodelan transaksi keuangan atau kalkulasi logika rumit yang memerlukan verifikasi tipe statis ketat.
- Ketika membutuhkan performa eksekusi native setara C++ tanpa komplikasi pointer dangling atau garbage collection pause yang berat.
- Saat membutuhkan arsitektur modul hierarkis yang dapat diuji secara terisolasi via Functors.

## Prosedur

### 1. Inisialisasi Proyek Menggunakan Dune
Dune adalah sistem build resmi standar industri untuk OCaml:
```bash
# Inisialisasi proyek executable baru
dune init project sistem_fungsional

# Membangun dan menjalankan executable
dune exec ./bin/main.exe

# Menjalankan test suite bawaan
dune runtest
```

### 2. Pemodelan Domain dengan Algebraic Data Types (ADT)
Mencegah bug logika dengan mendefinisikan seluruh kemungkinan status:
```ocaml
(* Definisi tipe data aljabar untuk sistem evaluasi misi *)
type status_perangkat =
  | Online of string
  | Degradasi of int (* persentase efisiensi *)
  | Offline of string

type perintah =
  | Ping
  | Restart of { paksa : bool }
  | LaporMetrik of { sensor_id : int; nilai : float }

(* Fungsi evaluasi dengan pattern matching komprehensif *)
let evaluasi_status = function
  | Online ip -> Printf.sprintf "Perangkat aktif pada alamat %s" ip
  | Degradasi persen when persen < 20 -> "PERINGATAN: Efisiensi kritis!"
  | Degradasi persen -> Printf.sprintf "Berjalan sub-optimal: %d%%" persen
  | Offline alasan -> Printf.sprintf "Perangkat mati. Alasan: %s" alasan
```

### 3. Arsitektur Modular Menggunakan Module Types & Functors
Functors adalah fungsi yang menerima modul sebagai argumen dan menghasilkan modul baru:
```ocaml
(* Signature / Interface Modul *)
module type COMPARABLE = sig
  type t
  val compare : t -> t -> int
end

(* Functor untuk antrean prioritas atau struktur pohon *)
module BuatPriorityQueue (Item : COMPARABLE) = struct
  type element = Item.t
  type queue = element list

  let empty = []
  let push (x : element) (q : queue) =
    List.sort Item.compare (x :: q)
end

(* Penggunaan functor untuk tipe integer *)
module IntQueue = BuatPriorityQueue (struct
  type t = int
  let compare a b = compare b a (* descending *)
end)
```

### 4. Penanganan Rekursi Ekor (Tail Recursion)
Menghindari stack overflow pada dataset besar dengan akumulator tail-recursive:
```ocaml
let hitung_total_rekursif daftar =
  let rec bantu acc = function
    | [] -> acc
    | kepala :: ekor -> bantu (acc + kepala) ekor
  in
  bantu 0 daftar
```

## Best Practices
1. **Buat Status Ilegal Mustahil:** Gunakan ADT (Variants) daripada sekumpulan boolean flags untuk merepresentasikan status sistem.
2. **Hindari Exception untuk Alur Normal:** Gunakan tipe standar `option` (`Some 'a | None`) atau `result` (`Ok 'a | Error 'e`) untuk penanganan error fungsional.
3. **Pastikan Rekursi Bersifat Tail-Recursive:** Bila mengiterasi daftar besar, pastikan panggilan rekursif berada pada posisi ekor (*tail call*) atau manfaatkan pustaka `List.rev_map`.
4. **Gunakan Signatures Eksplisit (`.mli`):** Selalu buat file interface `.mli` untuk menyembunyikan detail implementasi internal dan mengekspos API publik saja.
5. **Format Kode Otomatis:** Pasang konfigurasi `.ocamlformat` dan jalankan `dune build @fmt --auto-promote` secara otomatis di pipeline CI/CD.

## Referensi Tools
- **Build System:** `dune` (`dune build`, `dune exec`, `dune test`)
- **Package Manager:** `opam` (`opam install`, `opam switch`)
- **Language Server:** `ocaml-lsp-server`
- **Interactive REPL:** `utop`
- **Formatter & Linter:** `ocamlformat`, `merlin`
