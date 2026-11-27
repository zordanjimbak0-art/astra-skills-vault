---
name: latex-typesetting
description: "Penyusunan dokumen ilmiah LaTeX, formula matematika, tabel kompleks."
---

# 📑 LaTeX Typesetting & Academic Document Engineering

Skill ini memfasilitasi agen AI dalam menyusun, memformat, memelihara, dan mengompilasi dokumen ilmiah profesional, paper konferensi bereputasi (IEEE, ACM, Springer), tesis pascasarjana, dan laporan teknis menggunakan ekosistem typesetting LaTeX.

## ## Deskripsi
LaTeX adalah sistem persiapan dokumen berstandar emas untuk publikasi akademik dan teknis. Berbeda dari pengolah kata WYSIWYG, LaTeX memisahkan penulisan konten dari tata letak visual, memastikan tipografi mikro yang superior, penomoran matematis otomatis, konsistensi bibliografi, serta layout halaman yang presisi.

Keahlian ini mencakup:
- **Engine TeX:** `pdflatex`, `xelatex`, dan `lualatex` (untuk font OpenType/TrueType native dan akselerasi Lua).
- **Formula Matematika:** AMS-LaTeX (`amsmath`, `amssymb`, `mathtools`) untuk penataan persamaan multiline, matriks, teorema, dan simbol khusus.
- **Tabel Kualitas Buku:** Paket `booktabs`, `tabularx`, `multirow`, dan `siunitx` tanpa garis vertikal berantakan.
- **Manajemen Bibliografi:** Integrasi BibTeX dan BibLaTeX/Biber untuk sitasi otomatis beragam format sitasi (APA, IEEE, Harvard).
- **Struktur Dokumen:** Manajemen multi-file modular (`\include`, `\subfile`) dan slide presentasi via Beamer.

## ## Kapan Menggunakan
- Penyusunan naskah paper jurnal ilmiah (IEEE Transactions, ACM SIGCOMM, Nature, Elsevier).
- Penulisan naskah tugas akhir, skripsi, tesis, dan disertasi berformat institusional.
- Dokumentasi formal dengan notasi matematika intensif (teori kalkulus, machine learning proof, kriptografi).
- Pembuatan kurikulum vitae akademik (ModernCV) atau dokumen presentasi teknis tingkat tinggi (Beamer).
- Konversi dokumen Markdown atau Pandoc ke output PDF berstandar percetakan.

## ## Prosedur

### 1. Inisialisasi Struktur Dokumen Modular
- Pecah dokumen besar ke dalam file modular agar mudah dikelola:
  ```latex
  % main.tex
  \documentclass[conference,10pt]{IEEEtran}
  \usepackage[utf8]{inputenc}
  \usepackage{amsmath,amssymb,amsfonts}
  \usepackage{algorithmic}
  \usepackage{graphicx}
  \usepackage{booktabs}
  \usepackage{cite}

  \begin{document}
  \title{Autonomous Multi-Agent Synchronization in Low-Latency Environments}
  \author{\IEEEauthorblockN{Komandan Daffa} \IEEEauthorblockA{ASTRA Autonomous Systems}}
  \maketitle

  \begin{abstract}
  This paper introduces an innovative zero-latency consensus protocol...
  \end{abstract}

  \input{sections/01_introduction.tex}
  \input{sections/02_methodology.tex}
  \input{sections/03_evaluation.tex}

  \bibliographystyle{IEEEtran}
  \bibliography{references}
  \end{document}
  ```

### 2. Notasi Matematika Kompleks Presisi Tinggi
- Gunakan lingkungan `align` dari `amsmath` untuk persamaan multiline dengan perataan tanda sama dengan:
  ```latex
  \begin{align}
      \mathcal{L}_{\text{total}}(\theta) &= \mathbb{E}_{x \sim \mathcal{D}} \left[ -\log p_\theta(x) \right] + \lambda \mathcal{R}(\theta) \label{eq:loss_func} \\
      \nabla_\theta \mathcal{L}_{\text{total}}(\theta) &= \frac{1}{N} \sum_{i=1}^N \nabla_\theta \ell(f_\theta(x_i), y_i) + \lambda \theta
  \end{align}
  ```
- Rujuk persamaan secara semantik menggunakan `\eqref{eq:loss_func}` agar tanda kurung otomatis tersemat.

### 3. Pembuatan Tabel Berkualitas Publikasi (`booktabs`)
- Hindari garis vertikal; gunakan tiga garis horizontal standar industri:
  ```latex
  \begin{table}[htbp]
  \centering
  \caption{Perbandingan Throughput Kompresi Biner}
  \label{tab:throughput_comparison}
  \begin{tabular}{lrrr}
      \toprule
      Format Data & Ukuran (KB) & Enkode (ms) & Dekode (ms) \\
      \midrule
      JSON Standar & 1,024 & 14.2 & 18.5 \\
      Protobuf v3  & 312   & 3.1  & 2.8  \\
      FlatBuffers  & 340   & 3.5  & \textbf{0.1} \\
      \bottomrule
  \end{tabular}
  \end{table}
  ```

### 4. Manajemen Bibliografi (`references.bib`)
- Masukkan entri referensi terstruktur:
  ```bibtex
  @article{daffa2026astra,
    author    = {Daffa, K. and Astra, A. I.},
    title     = {High-Performance Binary Wire Formats for Agentic Swarms},
    journal   = {IEEE Transactions on Parallel Systems},
    volume    = {37},
    number    = {4},
    pages     = {210--225},
    year      = {2026}
  }
  ```

### 5. Kompilasi Dokumen Otomatis
- Gunakan `latexmk` untuk menyelesaikan siklus referensi silang dan sitasi multi-pass secara otomatis:
  ```bash
  latexmk -pdf -synctex=1 -interaction=nonstopmode main.tex
  ```

## ## Best Practices
1. **Jangan Gunakan `\\` untuk Paragraf Baru:** Pisahkan paragraf dengan baris kosong tunggal. Memaksakan `\\` akan merusak tipografi spasi vertikal LaTeX.
2. **Perhatikan Warning `Overfull \hbox`:** Tangani kata yang melampaui batas margin dengan menyesuaikan formulasi kalimat atau menambahkan titik pemenggalan kata kustom `\-`.
3. **Standarisasi Label Semantik:** Gunakan prefiks jelas: `fig:` untuk gambar, `tab:` untuk tabel, `eq:` untuk persamaan, dan `sec:` untuk bagian.
4. **Vektor Selalu Diutamakan:** Selalu gunakan format grafis berbasis vektor (`.pdf` atau `.eps`) untuk grafik data dan diagram tikz agar resolusi tetap tajam saat di-zoom.

## ## Referensi Tools
- **TeX Live / MacTeX / MiKTeX:** Distribusi resmi TeX/LaTeX lengkap lintas sistem operasi.
- **`latexmk`:** Skrip perl automasi proses kompilasi dokumen TeX/BibTeX berkelanjutan.
- **Overleaf:** Kolaboratif editor LaTeX online berbasis browser dengan preview real-time.
- **Zotero & JabRef:** Manajer referensi sitasi untuk mengelola dan mengekspor file BibTeX.
