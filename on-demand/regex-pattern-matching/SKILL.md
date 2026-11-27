---
name: regex-pattern-matching
description: "Penguasaan Regular Expression lintas bahasa."
---

# 🔍 Regular Expression Pattern Matching & Parsing

Skill ini memberikan instruksi komprehensif kepada agen AI dalam merancang, mengoptimalkan, dan mengaudit pola Regular Expression (Regex) tingkat lanjut di berbagai bahasa pemrograman dan lingkungan sistem.

## ## Deskripsi
Regular Expression adalah standar formal untuk pencarian, validasi, dan manipulasi teks terstruktur maupun tidak terstruktur. Pemahaman mendalam mengenai arsitektur regex engine (NFA - Non-deterministic Finite Automaton vs DFA), boundary assertions, non-capturing groups, lookaround zero-width assertions, serta pencegahan catastrophic backtracking (ReDoS) sangat krusial dalam menjamin keakuratan ekstraksi dan performa sistem.

Modul ini mencakup dialek:
- **PCRE / PCRE2:** Mesin regex canggih yang umum digunakan di PHP, Apache, Perl, dan utilitas Unix (`grep -P`, `ripgrep`).
- **Python `re` & `regex` module:** Sintaks modern dengan dukungan named groups, unicode properties, dan timeout limit.
- **JavaScript / ECMAScript:** Dukungan flag modern (`d`, `v`, `s`, `u`), lookahead, lookbehind, dan named capture groups.

## ## Kapan Menggunakan
- Validasi input string ketat: format email RFC 5322, alamat IPv4/IPv6, semantic versioning (SemVer), token JWT, dan UUIDv4.
- Ekstraksi informasi dari log terstruktur (Nginx access log, kernel syslog, crash dump, stack trace).
- Refactoring kode massal menggunakan tools berbasis regex seperti `ripgrep`, `sed`, atau multi-file search-and-replace di IDE.
- Lexical analysis dan tokenisasi awal untuk DSL (Domain-Specific Languages) atau parser kustom.
- Sanitasi data dan masking informasi sensitif (PII: nomor KTP, kartu kredit, API keys).

## ## Prosedur

### 1. Perancangan Token & Boundary Assertions
- Tentukan batas pencarian eksplisit untuk mencegah over-matching:
  - Gunakan `^` dan `$` untuk mencocokkan string utuh (aktifkan flag multiline `m` bila mencari per baris).
  - Gunakan word boundary `\b` untuk mencocokkan kata utuh tanpa bagian dari kata lain (misal: `\bcat\b` tidak akan mencocokkan `catalog`).

### 2. Pemanfaatan Lookaround (Zero-Width Assertions)
Gunakan lookaround untuk memvalidasi kondisi tanpa memasukkan karakter tersebut ke dalam hasil match:
- **Positive Lookahead (`(?=...)`):** Mencocokkan teks jika diikuti pola tertentu.
  ```regex
  \d+(?=\s*USD) # Mencocokkan nominal angka yang diikuti kata USD
  ```
- **Negative Lookahead (`(?!...)`):** Mencocokkan teks jika TIDAK diikuti pola tertentu.
  ```regex
  ^(?!.*(?:admin|root))[a-z0-9_]{4,16}$ # Username valid tanpa mengandung kata admin/root
  ```
- **Positive Lookbehind (`(?<=...)`):** Mencocokkan teks yang didahului pola tertentu.
  ```regex
  (?<=Bearer\s+)[A-Za-z0-9\-_.]+# Ekstraksi token otentikasi Bearer
  ```
- **Negative Lookbehind (`(?<!...)`):** Mencocokkan teks yang TIDAK didahului pola tertentu.
  ```regex
  (?<!\\)\$ # Mencocokkan simbol dollar yang tidak di-escape backslash
  ```

### 3. Named Capture Groups & Non-Capturing Groups
- Optimalkan konsumsi memori dengan non-capturing group `(?:...)` ketika pengelompokan hanya dibutuhkan untuk quantifiers:
  ```regex
  (?:https?|ftp)://[^\s/$.?#].[^\s]*
  ```
- Gunakan named groups untuk kode yang mudah dibaca dan dimaintain:
  - **Python / PCRE:** `(?P<year>\d{4})-(?P<month>\d{2})-(?P<day>\d{2})`
  - **JavaScript:** `(?<year>\d{4})-(?<month>\d{2})-(?<day>\d{2})`

### 4. Pencegahan ReDoS (Catastrophic Backtracking)
- Hindari nested quantifiers seperti `(a+)+$` atau `([a-zA-Z]+)*` yang menyebabkan kompleksitas waktu eksponensial $O(2^n)$ pada input yang tidak cocok.
- Terapkan atomic grouping `(?>...)` atau possessive quantifiers `a++` bila engine mendukung untuk memangkas backtracking stack.

## ## Best Practices
1. **Gunakan Raw Strings di Python:** Selalu gunakan prefiks `r"..."` agar karakter escape backslash tidak diinterpretasikan oleh parser Python sebelum diteruskan ke regex engine.
2. **Kompilasi Pola Berulang:** Pada bahasa seperti Python (`re.compile`) atau C# (`new Regex(..., RegexOptions.Compiled)`), kompilasi pattern sekali di luar loop untuk throughput optimal.
3. **Pilih Karakter Terbatas daripada Wildcard:** Hindari `.*?` rakus tanpa batas. Gantikan dengan kelas karakter negated, contoh: `"[^"]*"` jauh lebih cepat dan aman dibandingkan `".*?"`.
4. **Validasi Encoding & Unicode:** Gunakan flag unicode (`u` di JS, default di Python 3) saat memproses karakter non-ASCII, aksen, atau emoji.

## ## Referensi Tools
- **Regex101 / RegExr:** Evaluasi visual, visualisasi debugger step-by-step regex, dan deteksi backtracking.
- **Ripgrep (`rg`):** Utilitas pencarian teks berbasis regex tercepat dengan dukungan engine PCRE2 (`rg --pcre2`).
- **Python `re` / `regex`:** Modul standar dan alternatif third-party berkinerja tinggi untuk Python.
- **CyberChef:** Ekstraksi pola regex otomatis dari payload atau data terenkode.
