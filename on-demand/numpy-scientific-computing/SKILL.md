---
name: numpy-scientific-computing
description: "Komputasi numerik NumPy, operasi array multidimensi, aljabar linear."
---

# NumPy Scientific & Numerical Computing

Modul keahlian komputasi numerik performa tinggi berbasis C menggunakan NumPy, manipulasi larik n-dimensi (`ndarray`), aljabar linear terapan, transformasi Fourier cepat (FFT), dan simulasi stokastik.

## Deskripsi
Keahlian ini mencakup pemanfaatan arsitektur memori contiguous NumPy untuk pemrosesan larik numerik skala besar tanpa overhead interpreter Python. Fokus meliputi aturan *broadcasting* multi-dimensi, manipulasi bentuk (*reshaping*, *strides*, *memory layouts* C vs Fortran), operasi matriks dan dekomposisi aljabar linear (`np.linalg`), analisis domain frekuensi (`np.fft`), serta pembangkitan bilangan acak modern berbasis generator BitGenerator (`np.random.default_rng`).

## Kapan Menggunakan
- **Komputasi Matriks & Vektor:** Perhitungan transformasi spasial 3D/2D, proyeksi grafis, fisika partikel, atau dinamika mekanik game.
- **Preprocessing & Manipulasi Data Biner:** Memproses buffer data sensor, audio mentah PCM, citra piksel n-channel, atau representasi embedding ML.
- **Simulasi Saintifik & Monte Carlo:** Menjalankan sampling statistik masif dan simulasi probabilitas berbasis loop ter-vektorisasi.
- **Pemrosesan Sinyal Frekuensi:** Filter audio, analisis spektrum frekuensi audio/vibrasi menggunakan FFT.

## Prosedur Standar Eksekusi

### 1. Alokasi Memori Efisien & Pengaturan Tipe Data
Gunakan generator larik dengan tipe data presisi tepat untuk menghemat bandwidth cache CPU:
```python
import numpy as np

# Inisialisasi array tanpa memori acak (zeroed vs uninitialized)
buffer_zeros = np.zeros((1024, 1024), dtype=np.float32)
scratchpad = np.empty((512, 512), dtype=np.int32) # Alokasi cepat tanpa clearing

# Pengecekan atribut memori dan kontinuitas
print("Shape:", buffer_zeros.shape)
print("Item size (bytes):", buffer_zeros.itemsize)
print("Total size (MB):", buffer_zeros.nbytes / (1024 * 1024))
print("C-Contiguous:", buffer_zeros.flags["C_CONTIGUOUS"])
```

### 2. Pemanfaatan Broadcasting & Vektorisasi
Eliminasi nested loop Python dengan aturan broadcasting dimensi NumPy:
```python
# Menghitung jarak Euclidean pairwise antar titik 3D
points_a = np.random.default_rng(42).random((500, 3), dtype=np.float32)
points_b = np.random.default_rng(42).random((200, 3), dtype=np.float32)

# Reshape dengan newaxis untuk memicu broadcasting: (500, 1, 3) - (1, 200, 3) -> (500, 200, 3)
diff = points_a[:, np.newaxis, :] - points_b[np.newaxis, :, :]
distances = np.linalg.norm(diff, axis=2) # Hasil matriks jarak dimensi (500, 200)
```

### 3. Operasi Aljabar Linear (`np.linalg`)
Lakukan inversi, dekomposisi matriks, dan penyelesaian sistem persamaan linear:
```python
# Sistem persamaan linear Ax = b
A = np.array([[3.0, 1.0], [1.0, 2.0]], dtype=np.float64)
b = np.array([9.0, 8.0], dtype=np.float64)

# Selesaikan x secara numerik stabil
x = np.linalg.solve(A, b)

# Dekomposisi Singular Value Decomposition (SVD)
U, S, Vt = np.linalg.svd(A)

# Eigenvalues & Eigenvectors untuk analisis rotasi / kestabilan
eigenvalues, eigenvectors = np.linalg.eig(A)
```

### 4. Fast Fourier Transform (FFT)
Analisis spektrum sinyal frekuensi waktu:
```python
sampling_rate = 44100 # Hz
duration = 1.0 # detik
t = np.linspace(0, duration, int(sampling_rate * duration), endpoint=False)
signal = 0.6 * np.sin(2 * np.pi * 440 * t) + 0.4 * np.sin(2 * np.pi * 880 * t)

# Eksekusi Real FFT untuk sinyal real
fft_spectrum = np.fft.rfft(signal)
freq_bins = np.fft.rfftfreq(len(t), d=1.0 / sampling_rate)
magnitudes = np.abs(fft_spectrum)

dominant_freq = freq_bins[np.argmax(magnitudes)]
```

### 5. Pembangkitan Bilangan Acak Modern (`default_rng`)
Hindari API lawas `np.random.seed()`, gunakan generator thread-safe:
```python
rng = np.random.default_rng(seed=1337)

# Distribusi normal terarah & sampling acak
gaussian_noise = rng.normal(loc=0.0, scale=1.0, size=(1000, 10))
integers = rng.integers(low=1, high=100, size=50)
shuffled_indices = rng.permutation(100)
```

## Best Practices
- **Manfaatkan In-Place Computation (`out=` parameter):** Untuk menghemat alokasi memori sementara pada array raksasa, sertakan parameter output target (contoh: `np.add(a, b, out=a)`).
- **Hindari Implicit Copying:** Pahami perbedaan antara *view* (slicing `arr[0:10]`) dan *copy* (boolean indexing `arr[arr > 0]` atau fancy indexing `arr[[1, 3, 5]]`). Jangan memanggil `.copy()` kecuali mutasi terisolasi memang dibutuhkan.
- **Pilih Kontiguitas yang Tepat:** Pastikan array berada dalam format C-contiguous sebelum dilewatkan ke ekstensi C/C++, CUDA, atau pustaka seperti OpenCV dan PyTorch (`np.ascontiguousarray()`).
- **Gunakan Tipe Data Ringkas Sesuai Kebutuhan:** Utamakan `float32` untuk komputasi grafis dan neural network; gunakan `float64` hanya ketika presisi floating-point sangat krusial.

## Referensi Tools
- **Pustaka Inti:** `numpy`, `scipy.linalg`, `scipy.fft`, `scipy.spatial`
- **Ekstensi Akselerasi:** `numba` (JIT compiler untuk NumPy), `cupy` (NumPy GPU drop-in replacement)
- **Benchmarking:** `timeit`, `cProfile`
