---
name: prolog-logic-programming
description: "Pemrograman logika Prolog, unifikasi, backtracking."
---

# Prolog Logic Programming & Expert Systems

Panduan komprehensif untuk paradigma pemrograman deklaratif dan komputasi logika menggunakan Prolog (SWI-Prolog). Skill ini mencakup pemanfaatan algoritma unifikasi (*first-order unification*), mekanisme pelacakan balik otomatis (*automatic backtracking*), pemrograman kendala domain terhingga (*Constraint Logic Programming over Finite Domains* / CLP(FD)), serta rekayasa sistem pakar (*expert system inference engines*).

## Deskripsi
Prolog adalah bahasa pemrograman deklaratif berbasis logika predikat orde pertama. Berbeda dengan pendekatan imperatif yang mendikte urutan langkah langkah algoritma (*how to solve*), programmer Prolog mendefinisikan fakta-fakta, relasi, dan aturan logika (*what the problem is*). Mesin inferensi Prolog kemudian mencari solusi secara otomatis melalui algoritma resolusi SLD, unifikasi simbolik, dan backtracking mendalam.

Skill ini dirancang untuk agen ASTRA AI guna memandu Komandan DAFFA dalam:
- Mengembangkan mesin inferensi sistem pakar untuk diagnosis, perencanaan, dan klasifikasi otomatis.
- Menyelesaikan masalah pemenuhan kendala (*Constraint Satisfaction Problems* / CSP) seperti penjadwalan, alokasi sumber daya, dan puzzle kombinatorial via `clpfd`.
- Memanfaatkan unifikasi simbolik dua arah untuk menyelesaikan persamaan dan parsing tata bahasa (*Definite Clause Grammars* / DCG).
- Mengontrol kedalaman eksplorasi solusi menggunakan predikat pemotong (*cut operator* `!`) dan negasi sebagai kegagalan (*negation as failure* `\+`).
- Menulis predikat murni yang dapat digunakan bolak-balik tanpa memedulikan arah input atau output.

## Kapan Menggunakan
- Saat membangun sistem basis pengetahuan (*knowledge base*), diagnosa kerusakan teknis, atau bot penalar aturan hukum/bisnis.
- Ketika menghadapi masalah kombinatorial dan penjadwalan kompleks yang tidak efisien jika ditulis dalam loop bersarang imperatif.
- Saat membuat parser bahasa alami atau bahasa formal sederhana menggunakan fitur DCG bawaan Prolog.
- Untuk pembuktian teorema logika formal, analisis graph jaringan, dan pencarian rute terpendek dengan kendala.
- Ketika membutuhkan verifikasi relasi data yang saling bergantung secara deklaratif.

## Prosedur

### 1. Menjalankan Lingkungan SWI-Prolog
Gunakan mesin SWI-Prolog untuk eksekusi skrip atau sesi interaktif:
```bash
# Menjalankan query dari baris perintah secara non-interaktif
swipl -s knowledge_base.pl -g "main, halt."

# Masuk ke terminal query interaktif
swipl
```

### 2. Basis Pengetahuan & Sistem Aturan (Rules & Facts)
Mendefinisikan relasi dunia nyata dan aturan penalaran:
```prolog
% Fakta Relasi Kunci
perangkat(server_alpha, status(aktif), beban(30)).
perangkat(sensor_bravo, status(degradasi), beban(85)).
perangkat(node_charlie, status(offline), beban(0)).

% Aturan Penalaran Sistem Pakar
butuh_intervensi(Nama, Alasan) :-
    perangkat(Nama, status(degradasi), beban(B)),
    B > 80,
    Alasan = "Beban berlebih pada status terdegradasi".

butuh_intervensi(Nama, Alasan) :-
    perangkat(Nama, status(offline), _),
    Alasan = "Node mati dan tidak merespons".

% Query interaktif:
% ?- butuh_intervensi(Node, Masalah).
% Hasil:
% Node = sensor_bravo, Masalah = "Beban berlebih..." ;
% Node = node_charlie, Masalah = "Node mati..."
```

### 3. Pemrograman Kendala dengan CLP(FD)
Menyelesaikan teka-teki alokasi dan aritmatika bilangan bulat tanpa brute-force:
```prolog
:- use_module(library(clpfd)).

% Masalah penjadwalan 3 tugas dengan batasan durasi dan urutan
jadwalkan(T1, T2, T3) :-
    [T1, T2, T3] ins 1..24,    % Setiap tugas dimulai antara jam 1 dan 24
    T1 + 4 #=< T2,             % T1 butuh 4 jam dan harus selesai sebelum T2 mulai
    T2 + 2 #=< T3,             % T2 butuh 2 jam dan harus selesai sebelum T3 mulai
    T3 #=< 18,                 % Seluruh proses harus selesai maksimal pukul 18:00
    label([T1, T2, T3]).       % Cari solusi konkrit pertama
```

### 4. Parsing Deklaratif Menggunakan DCG (Definite Clause Grammars)
Membangun parser teks menjadi struktur data pohon secara langsung:
```prolog
% Grammar untuk perintah sistem
perintah(aksi(K, T)) --> kata_kerja(K), [ ], target(T).

kata_kerja(restart) --> "restart".
kata_kerja(status)  --> "status".
target(db)          --> "database".
target(api)         --> "gateway".

% Query:
% ?- phrase(perintah(P), "restart gateway").
% P = aksi(restart, api).
```

## Best Practices
1. **Tulis Predikat Murni (Pure Predicates):** Hindari efek samping (`write`, `assertz`) di dalam relasi logika inti agar predikat tetap dapat digunakan bolak-balik.
2. **Gunakan Cut (`!`) Secara Bijak:** Pahami perbedaan *green cut* (hanya optimasi performa tanpa mengubah himpunan solusi) dan *red cut* (mengubah semantik logika). Hindari *red cut* sebisa mungkin.
3. **Pilihlah CLP(FD) daripada Operator Aritmatika Imperatif (`is`):** Gunakan `#=`, `#<`, `#>=` dari modul `clpfd` agar ekspresi matematika dapat menyelesaikan variabel yang belum terikat nilainya.
4. **Cegah Rekursi Tanpa Batas:** Tempatkan klausa basis (*base case*) selalu di atas klausa rekursif (*recursive clause*) dalam urutan deklarasi.
5. **Gunakan Tail Recursion dengan Accumulator:** Saat memproses daftar besar, gunakan pola akumulator untuk mencegah pengisian stack Prolog.

## Referensi Tools
- **Engine CLI:** `swipl` (SWI-Prolog), GNU Prolog (`gprolog`), SICStus Prolog
- **Libraries Bawaan:** `library(clpfd)`, `library(dcg/basics)`, `library(lists)`
- **Linter & Analyzer:** Logtalk linter / SWI-Prolog built-in check
- **Package Repository:** SWI-Prolog Packs (`pack_install/1`)
