---
name: simd-avx2-vectorization
description: "Vektorisasi SIMD AVX2/SSE intrinsics C++ dan paralelisasi data komputasi intensif."
---

# ⚡ Vektorisasi SIMD C++: AVX2, FMA, SSE Intrinsics, & Komputasi Paralel Berkinerja Ekstrem

Modul keahlian tingkat lanjut untuk merekayasa dan mengoptimalkan kode komputasi berkinerja tinggi menggunakan instruksi perangkat keras **SIMD (Single Instruction, Multiple Data)** x86-64 dengan **AVX2 (Advanced Vector Extensions 256-bit)**, **FMA (Fused Multiply-Add)**, dan **SSE Intrinsics** dalam bahasa pemrograman C/C++.

---

## ## Deskripsi
Pada komputasi CPU sekuensial konvensional (*Scalar Execution*), setiap instruksi matematika (seperti perkalian float) hanya memproses sepasang angka tunggal dalam satu siklus clock. Hal ini menyisakan hingga 80%-90% kapasitas unit eksekusi aritmatika CPU modern (ALU / FPU) dalam keadaan tidak terutilisasi.

**Vektorisasi SIMD** memanfaatkan register berukuran lebar (128-bit XMM untuk SSE, 256-bit YMM untuk AVX2) untuk mengeksekusi operasi matematika pada larik data paralel:
1. **Laju Paralelisme Data 256-bit**: Satu register YMM mampu menampung secara simultan:
   - $8 \times$ bilangan riil presisi tunggal (`float`, 32-bit).
   - $4 \times$ bilangan riil presisi ganda (`double`, 64-bit).
   - $8 \times$ integer bertanda 32-bit (`int32_t`) atau $32 \times$ integer 8-bit (`uint8_t`).
2. **Fused Multiply-Add (FMA3)**: Mengomputasi formula $d = a \times b + c$ dalam satu siklus instruksi perangkat keras dengan presisi floating-point penuh (hanya satu kali pembulatan akhir), secara instan melipatgandakan batas teoritis FLOPS CPU.
3. **Data-Oriented Design (SoA vs AoS)**: Mengorganisasi struktur data dari *Array of Structures* (AoS) menjadi *Structure of Arrays* (SoA) agar data tersusun kontigu di memori, memungkinkan operasi `_mm256_load_ps` langsung tanpa *gather/scatter* yang mahal.
4. **Alinyemen Memori 32-Byte**: Mengalokasikan buffer data pada batas alamat kelipatan 32-byte untuk mencegah penalti pembacaan memori lintas batas cache-line.

---

## ## Kapan Menggunakan
- **Pencarian Kesamaan Vektor AI (Vector Search & RAG)**: Menghitung Cosine Similarity atau Euclidean Distance ($L_2$) pada jutaan vektor embedding berdimensi 768-1536 di dalam in-memory vector database CPU.
- **Simulasi Fisika & Game Engine**: Transformasi matriks $4 \times 4$, pergerakan partikel, deteksi tabrakan bounding box (AABB ray-box intersection).
- **Pemrosesan Sinyal Digital (Audio DSP & Citra)**: Filter biquad, konvolusi kernel, Fast Fourier Transform (FFT), dan blending piksel warna.
- **Kuantisasi Tensor & Inferensi Ringan**: Mengimplementasikan dekuantisasi bobot model 4-bit / 8-bit secara cepat di thread CPU.

---

## ## Prosedur & Implementasi Teknis

### 1. Header & Konfigurasi Compiler Flag
Sertakan header standar intrinsics dan aktifkan instruksi pada compiler:

- **MSVC (Visual Studio):** Tambahkan flag `/arch:AVX2 /O2 /fp:fast`
- **GCC / Clang:** Tambahkan flag `-mavx2 -mfma -O3 -ffast-math`

```cpp
#include <immintrin.h> // Header terpadu seluruh intrinsics x86 (SSE, AVX, AVX2, FMA)
#include <iostream>
#include <vector>
#include <chrono>
#include <cmath>
```

### 2. Implementasi AVX2 + FMA Dot Product Teroptimasi
Fungsi dot product dengan unrolling 4-akumulator untuk menutupi latensi pipeline FPU (latency hiding) dan penanganan sisa elemen (*scalar tail*):

```cpp
float DotProductAVX2(const float* a, const float* b, size_t size) {
    // Pastikan pointer teralinyemen 32-byte untuk kinerja maksimal
    size_t i = 0;
    
    // 4 register akumulator untuk memecah dependency chain
    __m256 acc0 = _mm256_setzero_ps();
    __m256 acc1 = _mm256_setzero_ps();
    __m256 acc2 = _mm256_setzero_ps();
    __m256 acc3 = _mm256_setzero_ps();

    // Loop unrolling: Proses 32 float (4 register x 8 float) per iterasi
    for (; i + 31 < size; i += 32) {
        __m256 va0 = _mm256_loadu_ps(a + i + 0);
        __m256 vb0 = _mm256_loadu_ps(b + i + 0);
        acc0 = _mm256_fmadd_ps(va0, vb0, acc0); // acc0 += va0 * vb0

        __m256 va1 = _mm256_loadu_ps(a + i + 8);
        __m256 vb1 = _mm256_loadu_ps(b + i + 8);
        acc1 = _mm256_fmadd_ps(va1, vb1, acc1);

        __m256 va2 = _mm256_loadu_ps(a + i + 16);
        __m256 vb2 = _mm256_loadu_ps(b + i + 16);
        acc2 = _mm256_fmadd_ps(va2, vb2, acc2);

        __m256 va3 = _mm256_loadu_ps(a + i + 24);
        __m256 vb3 = _mm256_loadu_ps(b + i + 24);
        acc3 = _mm256_fmadd_ps(va3, vb3, acc3);
    }

    // Gabungkan ke-4 akumulator menjadi satu register
    acc0 = _mm256_add_ps(acc0, acc1);
    acc2 = _mm256_add_ps(acc2, acc3);
    __m256 totalAcc = _mm256_add_ps(acc0, acc2);

    // Proses sisa blok 8 float
    for (; i + 7 < size; i += 8) {
        __m256 va = _mm256_loadu_ps(a + i);
        __m256 vb = _mm256_loadu_ps(b + i);
        totalAcc = _mm256_fmadd_ps(va, vb, totalAcc);
    }

    // Reduksi Horizontal 256-bit register ke satu float scalar
    // 1. Ekstrak bagian high 128-bit dan low 128-bit
    __m128 vlow  = _mm256_castps256_ps128(totalAcc);
    __m128 vhigh = _mm256_extractf128_ps(totalAcc, 1);
    __m128 v128  = _mm_add_ps(vlow, vhigh);

    // 2. Reduksi di dalam 128-bit register
    __m128 shuf  = _mm_movehdup_ps(v128); // [1, 1, 3, 3]
    __m128 sums  = _mm_add_ps(v128, shuf);
    shuf         = _mm_movehl_ps(shuf, sums); // [2, 3, ...]
    sums         = _mm_add_ss(sums, shuf);
    float result = _mm_cvtss_f32(sums);

    // 3. Tangani elemen sisa scalar (tail)
    for (; i < size; ++i) {
        result += a[i] * b[i];
    }

    return result;
}
```

### 3. Komputasi Cosine Similarity Massal untuk Vector Database RAG
Menghitung dot product dan magnitude vektor secara simultan untuk pencarian semantik berkecepatan tinggi:

```cpp
float CosineSimilarityAVX2(const float* vecA, const float* vecB, size_t dim) {
    __m256 dotAcc = _mm256_setzero_ps();
    __m256 normA_Acc = _mm256_setzero_ps();
    __m256 normB_Acc = _mm256_setzero_ps();

    size_t i = 0;
    for (; i + 7 < dim; i += 8) {
        __m256 a = _mm256_loadu_ps(vecA + i);
        __m256 b = _mm256_loadu_ps(vecB + i);

        dotAcc   = _mm256_fmadd_ps(a, b, dotAcc);
        normA_Acc = _mm256_fmadd_ps(a, a, normA_Acc);
        normB_Acc = _mm256_fmadd_ps(b, b, normB_Acc);
    }

    // Helper fungsi lambda reduksi horizontal
    auto HorizontalSum = []( __m256 vec ) -> float {
        __m128 low  = _mm256_castps256_ps128(vec);
        __m128 high = _mm256_extractf128_ps(vec, 1);
        __m128 v128 = _mm_add_ps(low, high);
        __m128 shuf = _mm_movehdup_ps(v128);
        __m128 sums = _mm_add_ps(v128, shuf);
        shuf        = _mm_movehl_ps(shuf, sums);
        sums        = _mm_add_ss(sums, shuf);
        return _mm_cvtss_f32(sums);
    };

    float dotProduct = HorizontalSum(dotAcc);
    float normA      = HorizontalSum(normA_Acc);
    float normB      = HorizontalSum(normB_Acc);

    // Remainder loop
    for (; i < dim; ++i) {
        dotProduct += vecA[i] * vecB[i];
        normA      += vecA[i] * vecA[i];
        normB      += vecB[i] * vecB[i];
    }

    if (normA <= 0.0f || normB <= 0.0f) return 0.0f;
    return dotProduct / (std::sqrt(normA) * std::sqrt(normB));
}
```

### 4. Vektorisasi Operasi Integer: Alpha Blending 32-Piksel Simultan
Operasi manipulasi byte (`uint8_t`) menggunakan SIMD integer intrinsics:

```cpp
void BlendPixelsAVX2(const uint8_t* src, uint8_t* dst, uint8_t alpha, size_t count) {
    // 1 register = 32 pixel byte
    __m256i vAlpha = _mm256_set1_epi16(alpha);
    __m256i vInvAlpha = _mm256_set1_epi16(255 - alpha);
    
    size_t i = 0;
    for (; i + 31 < count; i += 32) {
        __m256i s = _mm256_loadu_si256(reinterpret_cast<const __m256i*>(src + i));
        __m256i d = _mm256_loadu_si256(reinterpret_cast<const __m256i*>(dst + i));

        // Pecah 32 byte integer menjadi 2 bagian 16-bit integer untuk perhitungan perkalian
        __m256i s_lo = _mm256_unpacklo_epi8(s, _mm256_setzero_si256());
        __m256i s_hi = _mm256_unpackhi_epi8(s, _mm256_setzero_si256());
        __m256i d_lo = _mm256_unpacklo_epi8(d, _mm256_setzero_si256());
        __m256i d_hi = _mm256_unpackhi_epi8(d, _mm256_setzero_si256());

        // Formula: (src * alpha + dst * (255 - alpha)) / 255
        __m256i res_lo = _mm256_add_epi16(_mm256_mullo_epi16(s_lo, vAlpha), _mm256_mullo_epi16(d_lo, vInvAlpha));
        __m256i res_hi = _mm256_add_epi16(_mm256_mullo_epi16(s_hi, vAlpha), _mm256_mullo_epi16(d_hi, vInvAlpha));

        res_lo = _mm256_srli_epi16(res_lo, 8); // Aproksimasi pembagian 256
        res_hi = _mm256_srli_epi16(res_hi, 8);

        // Kemas kembali ke 32 byte integer
        __m256i result = _mm256_packus_epi16(res_lo, res_hi);
        _mm256_storeu_si256(reinterpret_cast<__m256i*>(dst + i), result);
    }
}
```

---

## ## Best Practices
1. **Alokasikan Memori Teralinyemen 32-Byte**:
   - Gunakan `_aligned_malloc(bytes, 32)` pada Windows MSVC atau `posix_memalign()` pada Linux.
   - Dengan alinyemen 32-byte, kita dapat menggunakan `_mm256_load_ps` alih-alih `_mm256_loadu_ps` yang lebih ramah cache controller.
2. **Hindari Reduksi Horizontal di Dalam Loop Panas**:
   - Instruksi horizontal seperti `_mm256_hadd_ps` memiliki latensi eksekusi tinggi (~3-5 siklus) dan throughput rendah. Lakukan akumulasi secara vertikal pada beberapa register vektor terpisah, dan lakukan reduksi horizontal hanya SATU KALI setelah loop selesai.
3. **Panggil `_mm256_zeroupper()` Setelah Selesai**:
   - Jika mencampurkan kode AVX dengan instruksi SSE legasi (misal memanggil library pihak ketiga), eksekusi `_mm256_zeroupper()` untuk membersihkan bit high register YMM dan mencegah penalti siklus CPU *AVX-to-SSE transition state*.
4. **Bantu Compiler dengan Keyword `__restrict`**:
   - Deklarasikan pointer sebagai `const float* __restrict a` untuk memberi tahu compiler bahwa buffer memori tidak saling tumpang tindih (*no pointer aliasing*), memungkinkan compiler memaksimalkan reordering instruksi.

---

## ## Referensi Tools
- **Intel Intrinsics Guide:** https://www.intel.com/content/www/us/en/docs/intrinsics-guide/index.html
- **Compiler Optimization Explorer:** [godbolt.org](https://godbolt.org/) (Analisis output assembly `-O3 -mavx2`)
- **Tabel Siklus Instruksi CPU:** Agner Fog Instruction Tables (agner.org)
- **Google Benchmark:** Framework benchmarking mikrosekon C++
