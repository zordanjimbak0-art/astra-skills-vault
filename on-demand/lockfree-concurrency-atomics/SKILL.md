---
name: lockfree-concurrency-atomics
description: "Struktur data lock-free, atomic CAS ring buffer, dan model memori acquire-release."
---

# 🔒 Pemrograman Konkurensi Lock-Free C++: Atomic CAS, SPSC Ring Buffer, & Model Memori C++11

Modul keahlian tingkat lanjut untuk merekayasa struktur data bebas kunci (**Lock-Free & Wait-Free Data Structures**) dalam bahasa C++ modern. Membahas operasi atomik perangkat keras (**Compare-And-Swap / CAS**), eliminasi *False Sharing* melalui alinyemen *Cache Line*, pemahaman formal model memori C++ (**Acquire-Release Semantics**), serta mitigasi *ABA Problem*.

---

## ## Deskripsi
Mekanisme sinkronisasi konkuren tradisional berbasis kunci (`std::mutex`, `std::unique_lock`, Semaphore) memiliki overhead yang merusak kinerja pada sistem real-time:
1. **Kernel Context Switching**: Ketika thread mengalami kontensi kunci, OS menidurkan thread tersebut, memicu penalti ribuan siklus CPU untuk pergantian konteks register dan *cache pollution*.
2. **Priority Inversion & Deadlock**: Thread berprioritas rendah yang memegang kunci dapat memblokir thread berprioritas tinggi (kritis pada thread audio engine dan robotika).

**Pemrograman Lock-Free** menyelesaikan masalah ini dengan memanfaatkan instruksi atomik perangkat keras CPU:
- **Jaminan Kemajuan Sistem (System-Wide Progress)**: Setidaknya satu thread dijamin menyelesaikan pekerjaannya dalam jumlah langkah tertentu, terlepas dari status thread lainnya.
- **Model Memori C++ (Memory Ordering)**:
  - `std::memory_order_relaxed`: Operasi atomik tanpa sinkronisasi visibilitas atau urutan instruksi memori lainnya.
  - `std::memory_order_release`: Penghalang memori searah (*store-release barrier*). Memastikan semua penulisan memori sebelumnya selesai dan terlihat oleh thread lain sebelum operasi rilis ini dieksekusi.
  - `std::memory_order_acquire`: Penghalang memori searah (*load-acquire barrier*). Memastikan pembacaan memori berikutnya tidak dapat diurutkan mendahului operasi acquire ini.
  - `std::memory_order_seq_cst`: Menegakkan satu urutan eksekusi global yang identik di semua core CPU dengan penalti performa perangkat keras penuh (*hardware bus locking / MFENCE*).
- **False Sharing Prevention**: Memisahkan variabel yang sering ditulis oleh core CPU berbeda ke cache-line 64-byte terpisah menggunakan `alignas(64)`.

---

## ## Kapan Menggunakan
- **Komunikasi Audio Thread Real-Time**: Mentransfer paket data audio dari background thread ke callback audio driver (ASIO, CoreAudio, WASAPI) di mana mutex lock terlarang karena dapat menyebabkan *audio dropouts/glitches*.
- **Game Engine Job System**: Antrian task dispatcher berkecepatan tinggi antar worker threads multi-core.
- **High-Frequency Trading & Market Data Feeds**: Pemrosesan jutaan order book pesan per detik dengan latensi sub-mikrodetik.
- **Asynchronous Non-Blocking Logger**: Pencatatan telemetri sistem di mana thread komputasi tidak boleh terhambat oleh I/O disk.

---

## ## Prosedur & Implementasi Teknis

### 1. Implementasi C++ SPSC (Single-Producer Single-Consumer) Lock-Free Queue
Struktur data antrian melingkar (*circular ring buffer*) berkinerja tinggi bebas alokasi dinamis:

```cpp
#include <atomic>
#include <cstddef>
#include <new>
#include <utility>
#include <type_traits>

// Ukuran standar baris cache CPU modern x86-64
constexpr size_t CACHE_LINE_SIZE = 64;

template <typename T, size_t Capacity>
class LockFreeSPSCQueue {
    static_assert((Capacity & (Capacity - 1)) == 0, "Capacity WAJIB merupakan bilangan pangkat dua!");
    static_assert(std::is_trivially_copyable_v<T>, "T harus bertipe trivially copyable untuk efisiensi memori");

public:
    LockFreeSPSCQueue() : head_(0), tail_(0) {}

    // Produser: Menambahkan elemen ke antrian (Hanya boleh dipanggil oleh 1 thread produser)
    bool TryPush(const T& item) {
        const size_t current_tail = tail_.load(std::memory_order_relaxed);
        const size_t current_head = head_.load(std::memory_order_acquire);

        // Jika buffer penuh, gagalkan push secara instan tanpa memblokir
        if ((current_tail - current_head) >= Capacity) {
            return false;
        }

        // Tulis data ke dalam slot buffer
        buffer_[current_tail & (Capacity - 1)] = item;

        // Sinkronisasi: Publikasikan posisi tail baru ke konsumen
        tail_.store(current_tail + 1, std::memory_order_release);
        return true;
    }

    // Konsumen: Mengambil elemen dari antrian (Hanya boleh dipanggil oleh 1 thread konsumen)
    bool TryPop(T& item) {
        const size_t current_head = head_.load(std::memory_order_relaxed);
        const size_t current_tail = tail_.load(std::memory_order_acquire);

        // Jika buffer kosong
        if (current_head == current_tail) {
            return false;
        }

        // Baca data dari slot buffer
        item = buffer_[current_head & (Capacity - 1)];

        // Sinkronisasi: Beri tahu produser bahwa slot telah dikosongkan
        head_.store(current_head + 1, std::memory_order_release);
        return true;
    }

    bool IsEmpty() const noexcept {
        return head_.load(std::memory_order_relaxed) == tail_.load(std::memory_order_relaxed);
    }

    size_t Size() const noexcept {
        const size_t h = head_.load(std::memory_order_relaxed);
        const size_t t = tail_.load(std::memory_order_relaxed);
        return (t >= h) ? (t - h) : 0;
    }

private:
    // Buffer array dialokasikan secara statis kontigu
    T buffer_[Capacity];

    // Isolasi head dan tail pada baris cache berbeda untuk mengeliminasi False Sharing
    alignas(CACHE_LINE_SIZE) std::atomic<size_t> head_;
    alignas(CACHE_LINE_SIZE) std::atomic<size_t> tail_;
};
```

### 2. Implementasi Bounded MPMC (Multi-Producer Multi-Consumer) Menggunakan Atomic CAS
Antrian multi-thread yang aman dipanggil oleh banyak produser dan konsumen sekaligus menggunakan *sequence turn tickets*:

```cpp
#include <atomic>
#include <cstdint>
#include <vector>

template <typename T>
class BoundedMPMCQueue {
    struct Node {
        std::atomic<size_t> turn;
        T data;
    };

public:
    explicit BoundedMPMCQueue(size_t buffer_size)
        : buffer_mask_(buffer_size - 1),
          buffer_(new Node[buffer_size]),
          enqueue_pos_(0),
          dequeue_pos_(0) {
        // Inisialisasi giliran (turn ticket) awal
        for (size_t i = 0; i < buffer_size; ++i) {
            buffer_[i].turn.store(i, std::memory_order_relaxed);
        }
    }

    ~BoundedMPMCQueue() {
        delete[] buffer_;
    }

    bool TryEnqueue(const T& data) {
        Node* node;
        size_t pos = enqueue_pos_.load(std::memory_order_relaxed);

        while (true) {
            node = &buffer_[pos & buffer_mask_];
            const size_t turn = node->turn.load(std::memory_order_acquire);
            const intptr_t diff = static_cast<intptr_t>(turn) - static_cast<intptr_t>(pos);

            if (diff == 0) {
                // Slot siap untuk diisi. Klaim nomor antrian melalui Atomic CAS
                if (enqueue_pos_.compare_exchange_weak(pos, pos + 1, std::memory_order_relaxed)) {
                    break;
                }
            } else if (diff < 0) {
                // Buffer penuh
                return false;
            } else {
                pos = enqueue_pos_.load(std::memory_order_relaxed);
            }
        }

        // Tulis data dan serahkan giliran ke konsumen berikutnya
        node->data = data;
        node->turn.store(pos + 1, std::memory_order_release);
        return true;
    }

    bool TryDequeue(T& data) {
        Node* node;
        size_t pos = dequeue_pos_.load(std::memory_order_relaxed);

        while (true) {
            node = &buffer_[pos & buffer_mask_];
            const size_t turn = node->turn.load(std::memory_order_acquire);
            const intptr_t diff = static_cast<intptr_t>(turn) - static_cast<intptr_t>(pos + 1);

            if (diff == 0) {
                // Data telah siap untuk dibaca. Klaim nomor posisi baca melalui CAS
                if (dequeue_pos_.compare_exchange_weak(pos, pos + 1, std::memory_order_relaxed)) {
                    break;
                }
            } else if (diff < 0) {
                // Buffer kosong
                return false;
            } else {
                pos = dequeue_pos_.load(std::memory_order_relaxed);
            }
        }

        data = node->data;
        // Buka slot kembali untuk produser pada putaran berikutnya
        node->turn.store(pos + buffer_mask_ + 1, std::memory_order_release);
        return true;
    }

private:
    const size_t buffer_mask_;
    Node* const buffer_;

    alignas(CACHE_LINE_SIZE) std::atomic<size_t> enqueue_pos_;
    alignas(CACHE_LINE_SIZE) std::atomic<size_t> dequeue_pos_;
};
```

### 3. Stress Test & Verifikasi Integritas Data
Uji integritas dengan jutaan item ditransfer antar thread konkuren:

```cpp
#include <thread>
#include <iostream>
#include <chrono>

int main() {
    constexpr size_t QUEUE_CAPACITY = 65536; // 64K slots
    constexpr size_t TOTAL_ITEMS = 5000000;   // 5 Juta transaksi
    LockFreeSPSCQueue<uint64_t, QUEUE_CAPACITY> queue;

    std::cout << "[*] Memulai Stress Test SPSC Lock-Free Queue..." << std::endl;
    auto t_start = std::chrono::high_resolution_clock::now();

    // Thread Produser
    std::thread producer([&]() {
        for (uint64_t i = 1; i <= TOTAL_ITEMS; ++i) {
            while (!queue.TryPush(i)) {
                #if defined(__x86_64__) || defined(_M_X64)
                _mm_pause(); // CPU yield hint untuk spin-loop
                #endif
            }
        }
    });

    // Thread Konsumen
    uint64_t sum = 0;
    std::thread consumer([&]() {
        uint64_t val = 0;
        for (size_t i = 0; i < TOTAL_ITEMS; ++i) {
            while (!queue.TryPop(val)) {
                #if defined(__x86_64__) || defined(_M_X64)
                _mm_pause();
                #endif
            }
            sum += val;
        }
    });

    producer.join();
    consumer.join();

    auto t_end = std::chrono::high_resolution_clock::now();
    double elapsed_sec = std::chrono::duration<double>(t_end - t_start).count();

    // Validasi nilai checksum aritmatika: N * (N + 1) / 2
    uint64_t expected_sum = (TOTAL_ITEMS * (TOTAL_ITEMS + 1ULL)) / 2ULL;
    std::cout << "[+] Selesai dalam: " << elapsed_sec << " detik." << std::endl;
    std::cout << "[+] Throughput: " << (TOTAL_ITEMS / elapsed_sec) / 1e6 << " Mops/sec." << std::endl;
    std::cout << "[+] Validasi Sum: " << (sum == expected_sum ? "BERHASIL (MATCH)" : "GAGAL (CORRUPT)") << std::endl;

    return 0;
}
```

---

## ## Best Practices
1. **Wajib Pisahkan Variabel Tulis Lintas Cache Line**:
   - Gunakan `alignas(64)` pada `head_` dan `tail_`. Tanpa alinyemen ini, penulisan produser akan membatalkan status L1 cache konsumen secara konstan (*cache ping-pong*), menjatuhkan performa hingga 10x lipat.
2. **Kapasitas Ukuran Selalu Pangkat Dua ($2^N$)**:
   - Operator modulo `%` membutuhkan puluhan siklus clock pembagian integer. Dengan ukuran pangkat dua, operasi digantikan dengan bitwise mask: `index & (Capacity - 1)` yang memakan hanya 1 siklus CPU.
3. **Penyisipan Instruksi `_mm_pause()` pada Spin Loop**:
   - Saat melakukan polling `while (!TryPush())`, panggil `_mm_pause()` (atau `yield` pada ARM). Instruksi ini mencegah CPU melakukan spekulasi eksekusi loop yang memboroskan daya dan menghindari *memory pipeline replay penalty*.
4. **Verifikasi Menggunakan ThreadSanitizer (TSan)**:
   - Kompilasi kode dengan flag `-fsanitize=thread` pada GCC/Clang untuk mendeteksi data race tak terlihat atau pelanggaran *memory ordering* yang sulit ditemukan pada pengujian biasa.

---

## ## Referensi Tools
- **Analisis Race Condition:** Clang/GCC ThreadSanitizer (`-fsanitize=thread`)
- **Pustaka Produksi Teruji:** [cameron314/concurrentqueue](https://github.com/cameron314/concurrentqueue)
- **Folly Concurrency Suite:** [facebook/folly](https://github.com/facebook/folly) (AtomicHashMap, MPMCQueue)
- **Standar Memori C++:** ISO/IEC C++ `std::atomic` Specification
