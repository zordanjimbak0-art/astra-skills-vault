---
name: triton-custom-gpu-kernels
description: "Pemrograman kernel GPU OpenAI Triton, fused attention, dan optimasi memori SRAM."
---

# ⚡ OpenAI Triton Custom GPU Kernels: Fused Attention, SRAM Optimization, & JIT Compilation

Modul keahlian tingkat lanjut untuk merancang, mengimplementasikan, dan mengoptimalkan kernel komputasi GPU berkinerja tinggi menggunakan **OpenAI Triton**. Modul ini berfokus pada teknik fusi operator (*kernel fusion*), optimalisasi hierarki memori GPU (SRAM / Shared Memory vs HBM / VRAM), autotuning parameter eksekusi, serta implementasi algoritma **Fused Attention** (prinsip FlashAttention) untuk menghilangkan bottleneck bandwidth memori.

---

## ## Deskripsi
Dalam arsitektur deep learning modern, eksekusi serangkaian operator PyTorch standar (misal: MatMul $\rightarrow$ Scale $\rightarrow$ Mask $\rightarrow$ Softmax $\rightarrow$ MatMul) sering kali dibatasi oleh **Memory Bandwidth Bound**. Setiap operator menulis tensor perantara (*intermediate activations*) kembali ke memori global VRAM (HBM), lalu operator berikutnya membacanya kembali, menghasilkan lonjakan traffic transfer data yang lambat dan boros VRAM.

**OpenAI Triton** merevolusi pemrograman GPU dengan menyediakan paradigma *tile-based programming* berbasis sintaks Python:
1. **Abstraksi Blok (Tile-Level Programming)**: Programmer tidak perlu mengatur thread individu atau warp intrinsics tingkat rendah seperti pada CUDA C. Operasi diekspresikan pada blok tensor 2D/3D (misal blok $64 \times 64$ atau $128 \times 64$).
2. **Kompilasi JIT Berbasis LLVM**: Compiler Triton secara otomatis mengonversi kode Python `@triton.jit` ke Intermediate Representation (IR), mengoptimalkan alokasi register, menyusun jadwal pipeline perangkat keras (*software pipelining*), dan mencegah *shared memory bank conflicts*.
3. **Pemanfaatan SRAM Maksimal**: Data dimuat satu kali dari HBM ke Shared Memory (SRAM) yang sangat cepat, diproses melalui beberapa fusi operasi matematika, dan hanya hasil akhir yang ditulis kembali ke HBM.
4. **Hardware Autotuning**: Fitur bawaan `@triton.autotune` untuk mengeksplorasi secara otomatis konfigurasi optimal ukuran blok (`BLOCK_M`, `BLOCK_N`), jumlah warp (`num_warps`), dan tahap pipeline (`num_stages`).

---

## ## Kapan Menggunakan
- **Implementasi Operator Deep Learning Kustom**: Membuat arsitektur attention baru, fungsi aktivasi non-standar, atau layer normalisasi fusi yang belum tersedia di pustaka baku PyTorch.
- **Mengatasi Out-of-Memory (OOM) pada Sequence Panjang**: Menghindari alokasi matriks skor attention $N \times N$ yang berukuran kuadratik terhadap panjang konteks token.
- **Akselerasi Inferensi & Training**: Menggantikan rangkaian operator sekuensial PyTorch lambat dengan single fused kernel berkecepatan setara kernel CUDA tulisan tangan.
- **Portabilitas Antar Arsitektur GPU**: Menulis kode kernel performa tinggi yang dapat dijalankan lintas arsitektur GPU (NVIDIA Ampere/Ada Lovelace/Hopper dan AMD ROCm/CDNA/RDNA) tanpa kompilasi ulang kode biner manual.

---

## ## Prosedur & Implementasi Teknis

### 1. Implementasi Fused Softmax Kernel dengan Autotuner
Berikut adalah implementasi kernel Fused Softmax numerik-stabil yang memproses setiap baris matriks langsung di dalam memori SRAM:

```python
import torch
import triton
import triton.language as tl

@triton.autotune(
    configs=[
        triton.Config({'BLOCK_SIZE': 1024}, num_warps=4),
        triton.Config({'BLOCK_SIZE': 2048}, num_warps=8),
        triton.Config({'BLOCK_SIZE': 4096}, num_warps=8),
    ],
    key=['n_cols'],
)
@triton.jit
def _fused_softmax_kernel(
    output_ptr, input_ptr,
    input_row_stride, output_row_stride,
    n_cols,
    BLOCK_SIZE: tl.constexpr
):
    # Dapatkan ID baris matriks yang ditugaskan ke program ini
    row_idx = tl.program_id(0)
    
    # Hitung offset memori awal baris ini
    row_start_ptr = input_ptr + row_idx * input_row_stride
    col_offsets = tl.arange(0, BLOCK_SIZE)
    input_ptrs = row_start_ptr + col_offsets
    
    # Masking untuk elemen di luar batas kolom
    mask = col_offsets < n_cols
    
    # 1. Muat baris ke SRAM register (menggunakan -inf untuk elemen di luar batas)
    row = tl.load(input_ptrs, mask=mask, other=-float('inf'))
    
    # 2. Kurangi dengan nilai maksimum untuk stabilitas numerik (mencegah overflow exp)
    row_minus_max = row - tl.max(row, axis=0)
    
    # 3. Hitung eksponensial di SRAM
    numerator = tl.exp(row_minus_max)
    denominator = tl.sum(numerator, axis=0)
    
    # 4. Normalisasi softmax
    softmax_output = numerator / denominator
    
    # 5. Tuliskan hasil akhir kembali ke memori global
    output_row_start_ptr = output_ptr + row_idx * output_row_stride
    output_ptrs = output_row_start_ptr + col_offsets
    tl.store(output_ptrs, softmax_output, mask=mask)

def triton_fused_softmax(x: torch.Tensor) -> torch.Tensor:
    """Wrapper Python untuk memanggil kernel Triton Fused Softmax."""
    n_rows, n_cols = x.shape
    y = torch.empty_like(x)
    
    # 1 thread block per baris matriks
    grid = (n_rows,)
    
    _fused_softmax_kernel[grid](
        y, x,
        x.stride(0), y.stride(0),
        n_cols
    )
    return y
```

### 2. Implementasi Fused Attention (FlashAttention Forward Pass)
Implementasi inti algoritma FlashAttention: mengomputasi attention tanpa menyimpan matriks perantara $S = Q K^T$ ke memori VRAM:

```python
import torch
import triton
import triton.language as tl

@triton.jit
def _fused_attention_fwd_kernel(
    Q, K, V, sm_scale,
    Out,
    stride_qz, stride_qh, stride_qm, stride_qk,
    stride_kz, stride_kh, stride_kn, stride_kk,
    stride_vz, stride_vh, stride_vn, stride_vk,
    stride_oz, stride_oh, stride_om, stride_ok,
    Z, H, N_CTX,
    BLOCK_M: tl.constexpr,
    BLOCK_DMODEL: tl.constexpr,
    BLOCK_N: tl.constexpr,
):
    start_m = tl.program_id(0)
    off_hz = tl.program_id(1)
    
    # Alokasi offset pointer batch dan attention head
    q_offset = off_hz * stride_qh
    k_offset = off_hz * stride_kh
    v_offset = off_hz * stride_vh
    o_offset = off_hz * stride_oh
    
    # Inisialisasi blok query Q
    offs_m = start_m * BLOCK_M + tl.arange(0, BLOCK_M)
    offs_d = tl.arange(0, BLOCK_DMODEL)
    
    q_ptrs = Q + q_offset + offs_m[:, None] * stride_qm + offs_d[None, :] * stride_qk
    q = tl.load(q_ptrs, mask=offs_m[:, None] < N_CTX, other=0.0)
    
    # Variabel pelacak Online Softmax: m_i (max running) dan l_i (sum exp)
    m_i = tl.zeros([BLOCK_M], dtype=tl.float32) - float("inf")
    l_i = tl.zeros([BLOCK_M], dtype=tl.float32)
    acc = tl.zeros([BLOCK_M, BLOCK_DMODEL], dtype=tl.float32)
    
    # Loop melewati seluruh blok K dan V (Causal Masking)
    for start_n in range(0, (start_m + 1) * BLOCK_M, BLOCK_N):
        offs_n = start_n + tl.arange(0, BLOCK_N)
        
        # Muat blok K
        k_ptrs = K + k_offset + offs_n[None, :] * stride_kn + offs_d[:, None] * stride_kk
        k = tl.load(k_ptrs, mask=offs_n[None, :] < N_CTX, other=0.0)
        
        # Hitung Q * K^T pada SRAM Tensor Cores
        qk = tl.zeros([BLOCK_M, BLOCK_N], dtype=tl.float32)
        qk += tl.dot(q, k)
        qk *= sm_scale
        
        # Terapkan Causal Masking (hanya token masa lalu yang boleh dilihat)
        mask = offs_m[:, None] >= offs_n[None, :]
        qk = tl.where(mask, qk, float("-inf"))
        
        # Pembaruan Online Softmax
        m_ij = tl.max(qk, 1)
        m_new = tl.maximum(m_i, m_ij)
        alpha = tl.exp(m_i - m_new)
        p = tl.exp(qk - m_new[:, None])
        
        # Update akumulator l_i
        l_i = l_i * alpha + tl.sum(p, 1)
        
        # Muat blok V
        v_ptrs = V + v_offset + offs_n[:, None] * stride_vn + offs_d[None, :] * stride_vk
        v = tl.load(v_ptrs, mask=offs_n[:, None] < N_CTX, other=0.0)
        
        # Akumulasi hasil Attention * V ke dalam SRAM register
        acc = acc * alpha[:, None]
        acc += tl.dot(p.to(tl.float16), v)
        m_i = m_new
        
    # Normalisasi akhir hasil akumulasi
    acc = acc / l_i[:, None]
    
    # Tuliskan hasil akhir ke tensor Output di VRAM
    out_ptrs = Out + o_offset + offs_m[:, None] * stride_om + offs_d[None, :] * stride_ok
    tl.store(out_ptrs, acc.to(tl.float16), mask=offs_m[:, None] < N_CTX)

def triton_fused_attention(q, k, v, sm_scale=None):
    """
    Eksekusi Fused Causal Attention menggunakan kernel kustom Triton.
    Bentuk tensor: (Batch, Heads, SeqLen, Dim)
    """
    Z, H, N_CTX, D = q.shape
    if sm_scale is None:
        sm_scale = 1.0 / (D ** 0.5)
        
    out = torch.empty_like(q)
    BLOCK_M = 64
    BLOCK_N = 64
    
    grid = (triton.cdiv(N_CTX, BLOCK_M), Z * H)
    
    _fused_attention_fwd_kernel[grid](
        q, k, v, sm_scale,
        out,
        q.stride(0), q.stride(1), q.stride(2), q.stride(3),
        k.stride(0), k.stride(1), k.stride(2), k.stride(3),
        v.stride(0), v.stride(1), v.stride(2), v.stride(3),
        out.stride(0), out.stride(1), out.stride(2), out.stride(3),
        Z, H, N_CTX,
        BLOCK_M=BLOCK_M,
        BLOCK_DMODEL=D,
        BLOCK_N=BLOCK_N,
        num_warps=4,
        num_stages=2
    )
    return out
```

### 3. Benchmarking Kinerja & Verifikasi Akurasi Numerik
Skrip untuk memvalidasi bahwa output Triton kernel identik dengan PyTorch native dan mengukur kecepatan (TFLOPS):

```python
def benchmark_and_verify():
    device = "cuda"
    batch, heads, seq_len, dim = 2, 8, 2048, 64
    
    q = torch.randn((batch, heads, seq_len, dim), dtype=torch.float16, device=device)
    k = torch.randn((batch, heads, seq_len, dim), dtype=torch.float16, device=device)
    v = torch.randn((batch, heads, seq_len, dim), dtype=torch.float16, device=device)
    
    # 1. Komputasi Triton
    out_triton = triton_fused_attention(q, k, v)
    
    # 2. Komputasi PyTorch Causal Scaled Dot Product Attention
    out_torch = torch.nn.functional.scaled_dot_product_attention(q, k, v, is_causal=True)
    
    # Verifikasi toleransi presisi FP16
    diff = torch.max(torch.abs(out_triton - out_torch)).item()
    print(f"[+] Verifikasi Numerik: Maksimum Selisih Absolut = {diff:.5e}")
    assert diff < 1e-2, "Error akurasi melebihi batas toleransi!"
    
    # 3. Ukur Latensi Eksekusi (Warmup + Benchmark)
    for _ in range(10): triton_fused_attention(q, k, v)
    torch.cuda.synchronize()
    
    start_event = torch.cuda.Event(enable_timing=True)
    end_event = torch.cuda.Event(enable_timing=True)
    
    start_event.record()
    for _ in range(100):
        triton_fused_attention(q, k, v)
    end_event.record()
    torch.cuda.synchronize()
    
    avg_latency_ms = start_event.elapsed_time(end_event) / 100
    # Formula TFLOPS untuk Causal Attention: 2 * Batch * Heads * SeqLen^2 * Dim
    flops = 2 * batch * heads * (seq_len ** 2) * dim
    tflops = (flops / (avg_latency_ms * 1e-3)) / 1e12
    
    print(f"[+] Rata-rata Latensi Kernel : {avg_latency_ms:.3f} ms")
    print(f"[+] Compute Throughput       : {tflops:.2f} TFLOPS")

if __name__ == "__main__":
    benchmark_and_verify()
```

---

## ## Best Practices
1. **Memastikan Kontiguitas Tensor (`.contiguous()`)**:
   - Selalu periksa bahwa tensor input berstatus kontigu sebelum dioper ke pointer Triton. Stride yang tidak konsisten akibat operasi slicing atau transpose dapat menyebabkan corrupt data saat memuat blok memori.
2. **Menyesuaikan Ukuran Blok dengan Batas SRAM**:
   - Total memori yang digunakan oleh blok (misal: `BLOCK_M * BLOCK_DMODEL * sizeof(fp16)`) tidak boleh melampaui kapasitas SRAM per Streaming Multiprocessor (SM) GPU (biasanya 64 KB - 228 KB).
3. **Penyetelan `num_warps` dan `num_stages`**:
   - Gunakan `num_warps=4` untuk ukuran blok sedang dan `num_warps=8` untuk blok besar ($128 \times 128$) guna memaksimalkan *occupancy* GPU.
   - Setel `num_stages=3` atau `4` pada GPU NVIDIA Ampere/Ada Lovelace untuk mengaktifkan pemuatan data asinkron via Tensor Memory Accelerator (TMA).
4. **Pemanfaatan `tl.dot`**:
   - Operasi perkalian matriks harus selalu menggunakan `tl.dot` agar compiler Triton dapat memetakannya ke hardware Tensor Cores.

---

## ## Referensi Tools
- **Repositori Resmi:** [openai/triton](https://github.com/openai/triton)
- **Implementasi FlashAttention:** [Dao-AILab/flash-attention](https://github.com/Dao-AILab/flash-attention)
- **Triton Documentation & Tutorials:** https://triton-lang.org/
- **GPU Profiler:** NVIDIA Nsight Compute (NCU) & PyTorch Profiler
