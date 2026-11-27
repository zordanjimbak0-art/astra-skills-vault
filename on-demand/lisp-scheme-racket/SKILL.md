---
name: lisp-scheme-racket
description: "Pemrograman Lisp/Scheme/Racket, homoiconic macro system."
---

# Lisp, Scheme, & Racket DSL Construction

Panduan operasional dan teoretis untuk keluarga bahasa Lisp (termasuk Common Lisp, Scheme, dan Racket). Skill ini mencakup pemanfaatan sifat homoikonisitas (*code-as-data*), perancangan sistem makro higienis berbasis AST menggunakan `syntax-parse`, pembuatan evaluator meta-sirkular (*meta-circular interpreter*), serta pembangunan Domain-Specific Language (DSL) mandiri melalui arsitektur `#lang` pada Racket.

## Deskripsi
Keluarga bahasa Lisp adalah pelopor utama komputasi simbolik dan metaprogramming berbasis ekspresi S (S-expressions). Dengan konsep homoikonisitas, struktur representasi kode identik dengan struktur data yang dimanipulasinya (berupa daftar berantai atau *list*). Racket memperluas fondasi ini menjadi ekosistem berorientasi rekayasa bahasa (*language-oriented programming*), memungkinkan pengembang menciptakan dialek dan bahasa pemrograman domain spesifik secara modular.

Skill ini dirancang untuk agen ASTRA AI guna memandu Komandan DAFFA dalam:
- Merancang dan mengimplementasikan interpreter DSL kustom menggunakan evaluator meta-sirkular.
- Membangun makro sintaksis canggih dengan perlindungan higiene leksikal (`syntax-parse` dan `syntax-case`).
- Membuat bahasa pemrograman baru yang dapat dieksekusi langsung menggunakan sistem `#lang` Racket.
- Memanipulasi AST tingkat lanjut untuk optimasi komputasi simbolik dan transformasi kode otomatis.
- Menerapkan fungsi tingkat tinggi (*higher-order functions*), closure, dan kontinuitas (`call/cc`).

## Kapan Menggunakan
- Saat merancang sistem aturan bisnis, parser ekspresi matematika, atau engine konfigurasi deklaratif berbasis DSL.
- Ketika membangun prototipe sistem tipe baru atau model komputasi interpreter buatan sendiri.
- Saat membutuhkan sistem makro berdaya penuh yang mampu merombak sintaks bahasa secara total pada tahap kompilasi.
- Dalam studi teoretis ilmu komputer, pembuktian formula logika, atau simulasi otomata berbasis pohon sintaksis.
- Saat membuat lingkungan scripting internal yang dapat disematkan ke dalam aplikasi yang lebih besar.

## Prosedur

### 1. Memulai Lingkungan Racket & Common Lisp
Gunakan alat `raco` untuk Racket atau `sbcl` untuk Common Lisp:
```bash
# Menjalankan skrip Racket
racket script.rkt

# Memasang modul via raco
raco pkg install syntax-classes-lib

# Mengompilasi skrip Racket menjadi biner executable mandiri
raco exe --gui main.rkt
raco distribute dist-bin main.exe
```

### 2. Membangun Makro Higienis dengan `syntax-parse` (Racket)
Makro higienis melindungi dari tabrakan variabel leksikal secara otomatis:
```racket
#lang racket
(require (for-syntax syntax/parse))

;; Makro 'ketika' (when bersyarat kustom)
(define-syntax (ketika stx)
  (syntax-parse stx
    [(_ kondisi body ...)
     #'(if kondisi
           (begin body ...)
           (void))]))

;; Penggunaan makro
(define baterai 85)
(ketika (> baterai 50)
  (displayln "Status Daya: Normal")
  (displayln "Menjalankan sistem subrutin..."))
```

### 3. Implementasi Evaluator Meta-Sirkular Sederhana
Interpreter mini yang mengevaluasi ekspresi Lisp langsung dari struktur data S-expression:
```racket
#lang racket

(define (evaluasi expr env)
  (cond
    ;; Angka atau nilai literal
    [(number? expr) expr]
    ;; Variabel dalam environment
    [(symbol? expr) (hash-ref env expr)]
    ;; Struktur ekspresi bertingkat (operator arg1 arg2)
    [(list? expr)
     (let ([op (first expr)]
           [args (map (lambda (e) (evaluasi e env)) (rest expr))])
       (case op
         [(+) (apply + args)]
         [(-) (apply - args)]
         [(*) (apply * args)]
         [else (error "Operator tidak dikenal:" op)]))]
    [else (error "Ekspresi tidak valid:" expr)]))

;; Menjalankan evaluasi
(define lingkungan (hash 'x 10 'y 25))
(define program '(+ x (* y 2)))
(printf "Hasil Evaluasi: ~a\n" (evaluasi program lingkungan))
```

### 4. Membangun Bahasa Kustom Menggunakan Format `#lang`
Membuat module reader dan expander kustom:
```racket
;; modul: bahasa-misi.rkt
#lang racket
(provide (except-out (all-from-out racket) #%module-begin)
         (rename-out [modul-misi-begin #%module-begin]))

(define-syntax-rule (modul-misi-begin form ...)
  (#%module-begin
   (displayln "=== MEMULAI EKSEKUSI MISI ASTRA ===")
   form ...
   (displayln "=== MISI SELESAI DENGAN SUKSES ===")))
```

## Best Practices
1. **Pilih `syntax-parse` daripada `defmacro` Warisan:** Selalu gunakan `syntax-parse` di Racket untuk mendapatkan pesan error kompilasi yang presisi dan menjaga higiene identifier.
2. **Kendalikan Fase Evaluasi (`for-syntax`):** Pahami perbedaan waktu kompilasi (*phase 1*) dan waktu runtime (*phase 0*) untuk menghindari *phase crossing errors*.
3. **Gunakan Homoikonisitas Secara Terukur:** Jangan menulis makro jika sebuah fungsi tingkat tinggi (*higher-order function*) sudah mencukupi kebutuhan logika.
4. **Optimalkan Rekursi Ekor:** Selalu pastikan rekursi list processing menggunakan struktur *tail-recursive* dengan akumulator agar memanfaatkan *tail-call optimization* (TCO).
5. **Gunakan Kontrak Modul (`racket/contract`):** Terapkan kontrak input/output pada API yang diekspor untuk memudahkan debugging dinamis.

## Referensi Tools
- **Compiler/Runner:** `racket`, `raco` (Racket core suite), `sbcl` (Steel Bank Common Lisp)
- **GUI IDE / Debugger:** DrRacket
- **Interactive REPL:** Racket REPL bawaan atau GNU Guile
- **Libraries:** `syntax/parse`, `racket/contract`, `rackunit` (Unit testing)
