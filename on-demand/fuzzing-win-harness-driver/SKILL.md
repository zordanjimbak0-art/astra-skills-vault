---
name: fuzzing-win-harness-driver
description: "Fuzzing driver kernel Windows dengan harness IOCTL kustom dan Driver Verifier."
---

# Fuzzing Driver Kernel Windows & Harness IOCTL Kustom

Modul keahlian tingkat lanjut ini membekali agen AI ASTRA dan Komandan DAFFA dengan metodologi pengujian keamanan dan keandalan driver kernel Windows (WDM/KMDF) menggunakan teknik **IOCTL Fuzzing**, pembuatan **Test Harness C++**, konfigurasi **Driver Verifier**, dan analisis crash dump (BSOD) dengan **WinDbg**.

## Deskripsi
Driver kernel Windows berkomunikasi dengan proses di user-mode melalui antarmuka *I/O Control (IOCTL)* yang diproses oleh fungsi dispatch routine `IRP_MJ_DEVICE_CONTROL`. Karena kode driver berjalan di Ring 0 (kernel space), kesalahan penanganan buffer input/output, validasi pointer, atau kalkulasi panjang data dapat menyebabkan *Blue Screen of Death (BSOD)*, korupsi pool memori, atau eskalasi hak istimewa (*Privilege Escalation*).

Fuzzing driver kernel dilakukan dengan mengirimkan ribuan mutasi data buffer dan variasi kode kontrol IOCTL secara terprogram ke device object (`\\.\DeviceName`). Untuk mengungkap bug tersembunyi yang tidak memicu crash seketika, utilitas bawaan Windows **Driver Verifier** diaktifkan untuk memaksakan alokasi *Special Pool*, pengecekan IRQL yang ketat, dan pelacakan pelepasan memori (*pool leaks*).

## Kapan Menggunakan
- **Quality Assurance (QA) & Security Review Driver:** Menguji stabilitas driver perangkat keras kustom sebelum penandatanganan sertifikat WHQL.
- **Audit Kerentanan Driver Pihak Ketiga:** Mengidentifikasi celah *Bring Your Own Vulnerable Driver (BYOVD)* pada driver utilitas sistem, anti-cheat, atau periferal.
- **Deteksi Memory Corruption di Kernel:** Menguji ketahanan terhadap eksploitasi buffer overflow, double free, race condition, dan penggunaan pointer user-space tanpa validasi (`ProbeForRead`/`ProbeForWrite`).
- **Analisis Regresi Kernel:** Memastikan pembaruan update firmware atau driver tidak menimbulkan instabilitas sistem operasi.

## Prosedur

### 1. Dekonstruksi Struktur IOCTL & Metode Transfer Buffer
Setiap kode kontrol IOCTL adalah integer 32-bit yang didefinisikan menggunakan makro `CTL_CODE`:
```c
#define CTL_CODE( DeviceType, Function, Method, Access ) ( \
    ((DeviceType) << 16) | ((Access) << 14) | ((Function) << 2) | (Method) \
)
```
Empat metode transfer buffer kernel:
- **`METHOD_BUFFERED` (0):** I/O Manager mengalokasikan buffer di kernel pool (`Irp->AssociatedIrp.SystemBuffer`). Paling aman dari race conditions.
- **`METHOD_IN_DIRECT` (1) / `METHOD_OUT_DIRECT` (2):** I/O Manager membuat MDL (*Memory Descriptor List*) dan mengunci halaman memori fisik.
- **`METHOD_NEITHER` (3):** I/O Manager meneruskan pointer virtual mentah langsung dari user-space (`Type3InputBuffer` dan `UserBuffer`). **Zona bahaya tinggi:** Driver wajib membungkus akses dengan `__try / __except` dan memvalidasi alamat dengan `ProbeForRead` / `ProbeForWrite`.

### 2. Konfigurasi Lingkungan Uji & Driver Verifier
Fuzzing **wajib** dilakukan pada mesin virtual (Hyper-V / VMware) dengan snapshot siap pulih:
1. Jalankan command prompt sebagai Administrator:
   ```cmd
   :: Mengaktifkan Driver Verifier dengan flag standar untuk driver target
   verifier /standard /driver target_driver.sys

   :: Menambahkan flag tingkat lanjut: Special Pool (0x1), Force IRQL Checking (0x2), Deadlock Detection (0x20)
   verifier /flags 0x23 /driver target_driver.sys

   :: Periksa status verifier aktif
   verifier /query
   ```
2. Hubungkan kernel debugger (WinDbg) via KDNET atau Virtual COM port untuk menangkap breakpoint sebelum mesin restart otomatis.

### 3. Pembuatan Custom C++ IOCTL Fuzzing Harness
Berikut adalah kode sumber harness user-mode dalam C++ untuk melakukan fuzzing terarah pada driver target:

```cpp
#include <windows.h>
#include <iostream>
#include <vector>
#include <random>

// Generator payload acak untuk mutasi buffer
void GenerateFuzzPayload(std::vector<BYTE>& buffer) {
    static std::mt19937 rng(1337);
    static std::uniform_int_distribution<int> byteDist(0, 255);
    static std::uniform_int_distribution<int> boundaryDist(0, 4);

    for (size_t i = 0; i < buffer.size(); ++i) {
        int choice = boundaryDist(rng);
        switch (choice) {
            case 0: buffer[i] = 0x00; break;       // Null byte
            case 1: buffer[i] = 0xFF; break;       // All-ones
            case 2: buffer[i] = 0x41; break;       // Karakter 'A'
            case 3: buffer[i] = 0x7F; break;       // Nilai boundary int8
            default: buffer[i] = (BYTE)byteDist(rng); break;
        }
    }
}

void RunIoctlFuzzer(LPCWSTR devicePath, DWORD baseFunctionCode, DWORD count) {
    HANDLE hDevice = CreateFileW(
        devicePath,
        GENERIC_READ | GENERIC_WRITE,
        FILE_SHARE_READ | FILE_SHARE_WRITE,
        NULL,
        OPEN_EXISTING,
        FILE_ATTRIBUTE_NORMAL,
        NULL
    );

    if (hDevice == INVALID_HANDLE_VALUE) {
        std::cerr << "[ERROR] Gagal membuka handle ke device: " << GetLastError() << std::endl;
        return;
    }

    std::cout << "[INFO] Berhasil membuka handle ke device kernel. Memulai siklus fuzzing..." << std::endl;

    const std::vector<DWORD> testSizes = { 0, 4, 8, 16, 64, 256, 1024, 4096, 65535 };
    DWORD bytesReturned = 0;

    for (DWORD func = baseFunctionCode; func < baseFunctionCode + count; ++func) {
        // Uji keempat metode transfer: METHOD_BUFFERED (0), METHOD_IN_DIRECT (1), etc.
        for (DWORD method = 0; method <= 3; ++method) {
            DWORD ioctlCode = CTL_CODE(FILE_DEVICE_UNKNOWN, func, method, FILE_ANY_ACCESS);

            for (DWORD size : testSizes) {
                std::vector<BYTE> inBuffer(size);
                std::vector<BYTE> outBuffer(size);
                GenerateFuzzPayload(inBuffer);

                // Tangani exception user-mode agar harness tidak mati jika terjadi error Win32
                __try {
                    BOOL result = DeviceIoControl(
                        hDevice,
                        ioctlCode,
                        inBuffer.empty() ? NULL : inBuffer.data(),
                        (DWORD)inBuffer.size(),
                        outBuffer.empty() ? NULL : outBuffer.data(),
                        (DWORD)outBuffer.size(),
                        &bytesReturned,
                        NULL
                    );

                    // Driver merespon normal atau menolak permintaan dengan aman
                }
                __except (EXCEPTION_EXECUTE_HANDLER) {
                    std::cout << "[CRASH USERSPACE] Exception tertangkap pada IOCTL 0x" 
                              << std::hex << ioctlCode << " Size: " << size << std::endl;
                }
            }
        }
    }

    CloseHandle(hDevice);
    std::cout << "[SUKSES] Fuzzing suite selesai dieksekusi tanpa BSOD kritis." << std::endl;
}

int main() {
    // Contoh nama symbolic link device driver
    LPCWSTR targetDevice = L"\\\\.\\TargetVulnerableDriver";
    DWORD baseCode = 0x800;
    DWORD iterationCount = 50;

    RunIoctlFuzzer(targetDevice, baseCode, iterationCount);
    return 0;
}
```

### 4. Analisis Crash Dump Kernel (BSOD) via WinDbg
Ketika pengujian memicu BSOD, debugger kernel WinDbg akan menangkap status sistem:
1. **Analisis Otomatis:**
   ```windbg
   !analyze -v
   ```
2. **Evaluasi Call Stack dan Register:**
   ```windbg
   k        ; Tampilkan Call Stack dari thread penyebab crash
   r        ; Periksa nilai register prosesor saat crash terjadi
   ```
3. **Pemeriksaan Pool Memori dan Driver Verifier:**
   ```windbg
   !verifier 3 target_driver.sys   ; Detail pelanggaran aturan verifier
   !pool <alamat_memori>           ; Analisis integritas pool header
   ```

### 5. Triage Bugcheck Kernel Umum
- **`0x00000050: PAGE_FAULT_IN_NONPAGED_AREA`:** Driver mencoba mengakses memori tidak valid pada IRQL >= DISPATCH_LEVEL, atau membaca pointer user-mode yang dibebaskan tanpa pengecekan.
- **`0x000000D1: DRIVER_IRQL_NOT_LESS_OR_EQUAL`:** Driver menyentuh halaman memori paged-out pada tingkat IRQL yang terlalu tinggi.
- **`0x000000C4: DRIVER_VERIFIER_DETECTED_VIOLATION`:** Driver Verifier menangkap pelanggaran fatal (seperti alokasi pool ganda, deadlock, atau kebocoran memori).

## Best Practices
- **Gunakan Mesin Virtual Terisolasi:** Jangan pernah menjalankan harness fuzzing pada mesin fisik operasional utama.
- **Aktifkan Special Pool:** Opsi Special Pool di Driver Verifier menempatkan setiap alokasi memori pada halaman terlindung terpisah dengan pembatas (*guard page*), memastikan memory overrun langsung memicu crash seketika pada instruksi yang bermasalah.
- **Lakukan Uji Konkurensi Multithreaded:** Buat multiple thread yang secara bersamaan mengirimkan IOCTL ke handle device yang sama untuk memicu kerentanan *Race Condition* (TOCTOU - Time of Check to Time of Use).
- **Simpan Input Reproduksi (Seed Logging):** Selalu catat kombinasi parameter exact IOCTL code, input size, output size, dan buffer hex ke file log disk sebelum memanggil `DeviceIoControl`.

## Referensi Tools
- **Debugging & Kernel Tracing:** `WinDbg Preview`, `Driver Verifier (verifier.exe)`, `KDNET`.
- **Inspeksi Device & Object:** `WinObj` (Sysinternals), `DeviceTree` (OSR Online).
- **Framework Fuzzing Lanjut:** `WTF` (What The Fuzz), `kAFL`, `Honggfuzz`, `IOCTLbf`.
