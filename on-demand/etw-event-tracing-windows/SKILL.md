---
name: etw-event-tracing-windows
description: "Arsitektur Event Tracing for Windows (ETW), ETW-ti provider, dan audit telemetri."
---

# Arsitektur Event Tracing for Windows (ETW) & Telemetri ETW-ti

Modul keahlian tingkat lanjut ini membekali agen AI ASTRA dan Komandan DAFFA dengan metodologi rekayasa telemetri Windows tingkat kernel, audit keamanan, dan analisis forensik berbasis **Event Tracing for Windows (ETW)** serta subsistem **ETW Threat Intelligence (ETW-ti)**.

## Deskripsi
Event Tracing for Windows (ETW) adalah mekanisme tracing performa tinggi dan ultra-low overhead pada level kernel Windows yang diperkenalkan untuk memfasilitasi debugging, observabilitas performa, dan telemetri keamanan. Arsitektur ETW beroperasi melalui empat komponen inti:
1. **Providers:** Komponen perangkat lunak atau driver kernel yang memancarkan event terstruktur (misal: `Microsoft-Windows-Kernel-Process`, `Microsoft-Windows-Threat-Intelligence`).
2. **Controllers:** Utilitas atau layanan yang memulai, menghentikan, dan mengonfigurasi sesi tracing (misal: `logman`, API Win32 `StartTrace`).
3. **Sessions / Buffers:** Pool memori non-paged di kernel yang mengantrekan event sebelum diteruskan ke disk (.etl) atau secara real-time ke consumer.
4. **Consumers:** Aplikasi yang membaca dan mem-parsing stream event (misal: sensor EDR, `ProcessTrace`, `PerfView`).

Khusus untuk pertahanan keamanan siber tingkat tinggi, **ETW-ti (`Microsoft-Windows-Threat-Intelligence`)** merupakan provider kernel khusus yang dilindungi oleh lisensi Microsoft Early Launch Anti-Malware (ELAM). ETW-ti memancarkan telemetri esensial yang tidak dapat dipalsukan dari user-space, mencakup operasi injeksi memori (`MiReadWriteVirtualMemory`, `MiSetInformationProcess`), manipulasi thread context, modifikasi halaman executable, serta unmapping section.

## Kapan Menggunakan
- **Pembangunan Sensor EDR / Telemetri Kustom:** Mengumpulkan jejak eksekusi proses, thread injection, pemuatan modul DLL, dan aktivitas jaringan tanpa perlu memasang hook API user-mode yang rentan bypass.
- **Threat Hunting Real-Time:** Mendeteksi anomali akses memori antar-proses (`PROCESS_VM_WRITE`, `PROCESS_VM_OPERATION`) yang mengindikasikan serangan injeksi kode.
- **Deteksi Evasion & Tampering:** Memantau aksi penonaktifan ETW user-mode (misalnya penambalan fungsi `ntdll!EtwEventWrite`).
- **Analisis Forensik Kernel:** Menginvestigasi insiden keamanan melalui parsing artefak file `.etl` (Event Trace Log) untuk merekonstruksi timeline serangan.

## Prosedur

### 1. Manajemen Sesi ETW Melalui Utilitas Controller (CLI & PowerShell)
- **Enumerasi Provider yang Tersedia:**
  ```powershell
  # Mencari provider yang relevan dengan audit proses dan ancaman
  logman query providers | findstr -i "Kernel-Process Threat-Intelligence Security-Mitigations"
  ```
- **Membuat Sesi Real-Time Kernel Tracing:**
  ```powershell
  # Membuat sesi tracing bernama 'DefensiveETWSession' yang menangkap event proses kernel
  logman create trace DefensiveETWSession -rt -p "Microsoft-Windows-Kernel-Process" 0x10 0x4 -o defensive_kernel.etl
  logman start DefensiveETWSession
  ```
- **Menghentikan dan Menghapus Sesi:**
  ```powershell
  logman stop DefensiveETWSession
  logman delete DefensiveETWSession
  ```

### 2. Implementasi ETW Real-Time Consumer dalam Bahasa C/C++
Berikut adalah implementasi consumer Win32 C++ untuk membuka sesi tracing real-time dan memproses callback event dari provider:

```cpp
#include <windows.h>
#include <evntrace.h>
#include <evntcons.h>
#include <iostream>

// Callback yang dieksekusi setiap kali ada event kernel yang masuk
VOID WINAPI ProcessKernelEventCallback(PEVENT_RECORD pEventRecord) {
    if (!pEventRecord) return;

    // Filter berdasarkan GUID provider Microsoft-Windows-Kernel-Process
    // {22fb2cd6-0e7b-422b-a0c7-2fad1fd0e716}
    const GUID KernelProcessGuid = 
        { 0x22fb2cd6, 0x0e7b, 0x422b, { 0xa0, 0xc7, 0x2f, 0xad, 0x1f, 0xd0, 0xe7, 0x16 } };

    if (IsEqualGUID(pEventRecord->EventHeader.ProviderId, KernelProcessGuid)) {
        USHORT eventId = pEventRecord->EventHeader.EventDescriptor.Id;
        ULONG processId = pEventRecord->EventHeader.ProcessId;
        ULONGLONG timeStamp = pEventRecord->EventHeader.TimeStamp.QuadPart;

        std::cout << "[ETW TELEMETRY] Event ID: " << eventId 
                  << " | PID Sumber: " << processId 
                  << " | Timestamp: " << timeStamp << std::endl;

        // Event ID 1: Process Start, Event ID 2: Process Stop
        if (eventId == 1) {
            std::cout << "  -> [NOTIFIKASI] Proses baru berhasil diinisialisasi di kernel." << std::endl;
        }
    }
}

int main() {
    EVENT_TRACE_LOGFILEW traceLog = { 0 };
    traceLog.LoggerName = (LPWSTR)L"DefensiveETWSession";
    traceLog.ProcessTraceMode = PROCESS_TRACE_MODE_REAL_TIME | PROCESS_TRACE_MODE_EVENT_RECORD;
    traceLog.EventRecordCallback = ProcessKernelEventCallback;

    TRACEHANDLE hTrace = OpenTraceW(&traceLog);
    if (hTrace == INVALID_PROCESSTRACE_HANDLE) {
        std::cerr << "Gagal membuka handle sesi trace ETW. Error: " << GetLastError() << std::endl;
        return 1;
    }

    std::cout << "Mulai mendengarkan stream event ETW kernel real-time..." << std::endl;
    ULONG status = ProcessTrace(&hTrace, 1, NULL, NULL);
    if (status != ERROR_SUCCESS) {
        std::cerr << "ProcessTrace berhenti dengan status: " << status << std::endl;
    }

    CloseTrace(hTrace);
    return 0;
}
```

### 3. Monitoring Injeksi Memori dengan ETW-ti (Threat Intelligence)
Provider `Microsoft-Windows-Threat-Intelligence` (GUID `{F4E1897C-BB5D-5668-AC15-64A7041B0130}`) menangkap operasi memori berbahaya:
- **Event ID 1 (`THREATINT_PROCESS_SUSPEND`):** Deteksi pembekuan thread/proses target untuk injeksi.
- **Event ID 2 (`THREATINT_ALLOC_VM`):** Pemanggilan `NtAllocateVirtualMemory` ke ruang alamat proses lain.
- **Event ID 3 (`THREATINT_PROTECT_VM`):** Modifikasi proteksi memori menjadi executable (`PAGE_EXECUTE_READWRITE`).
- **Event ID 4 (`THREATINT_WRITE_VM`):** Penulisan payload biner menggunakan `NtWriteVirtualMemory`.

*Catatan Taktis:* Pendaftaran consumer ETW-ti secara legal memerlukan biner yang ditandatangani dengan sertifikat ELAM Microsoft. Untuk lingkungan pengujian non-produksi, gunakan tool seperti KrabsETW atau konfigurasi kernel debugging (`testsigning on`).

### 4. Deteksi ETW Blindspot & Tampering (EtwEventWrite Patching)
Aktor ancaman sering mematikan telemetri ETW user-mode dengan menimpa instruksi pembuka `ntdll!EtwEventWrite` dengan `RET (0xC3)` atau `XOR EAX, EAX; RET`.
- **Skrip Deteksi Anomali Memori ntdll (PowerShell & P/Invoke):**
  ```powershell
  # Memvalidasi apakah byte pertama EtwEventWrite telah di-patch di memori proses lokal
  $ntdll = [System.Runtime.InteropServices.Marshal]::GetModuleHandle("ntdll.dll")
  $etwWrite = [System.Runtime.InteropServices.Marshal]::GetProcAddress($ntdll, "EtwEventWrite")
  $firstByte = [System.Runtime.InteropServices.Marshal]::ReadByte($etwWrite)

  # Pada x64 Windows normal, EtwEventWrite biasanya diawali dengan SUB RSP, ... (bukan RET 0xC3)
  if ($firstByte -eq 0xC3 -or $firstByte -eq 0x33 -or $firstByte -eq 0x31) {
      Write-Warning "[ALERT] Indikasi patching memori terdeteksi pada ntdll!EtwEventWrite! Nilai byte: 0x$($firstByte.ToString('X2'))"
  } else {
      Write-Host "[OK] ntdll!EtwEventWrite dalam kondisi valid (0x$($firstByte.ToString('X2')))." -ForegroundColor Green
  }
  ```

## Best Practices
- **Optimasi Ukuran Buffer Kernel:** Konfigurasi buffer size (misalnya 64 KB atau 128 KB) dan jumlah minimum/maksimum buffer (`-nb 16 128`) untuk mencegah hilangnya event (*event loss*) akibat lonjakan trafik sistem.
- **Gunakan Keyword Masking yang Ketat:** Jangan pernah mengaktifkan semua keyword mask (`0xFFFFFFFFFFFFFFFF`) pada provider proses berfrekuensi tinggi di server produksi karena dapat mendegradasi performa CPU hingga 15-30%.
- **Validasi Cross-Telemetry:** Jangan hanya mengandalkan event ETW user-mode. Pasangkan dengan audit kernel ETW-ti atau driver minifilter untuk menjamin integritas data saat terjadi patch memori di level user.
- **Proteksi Sensor:** Pastikan proses consumer ETW berjalan di bawah akun `NT AUTHORITY\SYSTEM` atau dilindungi oleh Protected Process Light (PPL) agar tidak dapat dihentikan oleh penyerang lokal.

## Referensi Tools
- **CLI & Pengumpulan:** `logman.exe`, `wpr.exe` (Windows Performance Recorder), `tracerpt.exe`.
- **Library & Parsing:** `KrabsETW` (C++ wrapper performa tinggi dari Microsoft), `SilkETW` (FireEye), `Microsoft.Diagnostics.Tracing.TraceEvent` (C# .NET).
- **Inspeksi & Visualisasi:** `PerfView`, `Windows Performance Analyzer (WPA)`, `ETW Explorer`.
