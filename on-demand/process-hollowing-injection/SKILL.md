---
name: process-hollowing-injection
description: "Analisis mekanisme process hollowing, Early Bird APC, dan deteksi unmapping memori."
---

# Analisis Mekanisme Process Hollowing & Deteksi Unmapping Memori

Modul keahlian tingkat lanjut ini membekali agen AI ASTRA dan Komandan DAFFA dengan metodologi analisis mendalam terhadap teknik injeksi proses **Process Hollowing (RunPE)**, varian **Early Bird APC Injection**, serta strategi pendeteksian defensif berbasis unmapping memori dan anomali VAD (*Virtual Address Descriptor*).

## Deskripsi
Process Hollowing adalah teknik injeksi kode siluman di mana penyerang membuat proses Windows yang sah (seperti `svchost.exe`, `notepad.exe`, atau `explorer.exe`) dalam status ditangguhkan (*suspended*). Ruang alamat memori executable asli dari proses target kemudian dilepas (*unmapped*) menggunakan syscall `NtUnmapViewOfSection` atau ditimpa di alamat image base asli, lalu digantikan oleh payload berbahaya (PE biner). Setelah header dan section baru ditulis dan pointer entri diatur ulang pada konteks thread (`SetThreadContext`), thread diaktifkan kembali (`ResumeThread`).

Varian lanjutannya, **Early Bird APC**, menghindari sebagian besar hooking EDR user-mode dengan mengantrekan Asynchronous Procedure Call (APC) via `QueueUserAPC` ke thread utama proses target saat proses masih berstatus `CREATE_SUSPENDED`. Saat thread pertama kali di-resume, kernel Windows mengeksekusi rutin APC terlebih dahulu sebelum titik masuk utama (*OEP - Original Entry Point*) dieksekusi, mendahului inisialisasi DLL sensor keamanan.

## Kapan Menggunakan
- **Analisis Forensik & Malware Triage:** Mengidentifikasi proses yang tampak sah di Task Manager namun sebenarnya mengeksekusi biner tersembunyi yang berbeda dari disk.
- **Pembangunan Rule Deteksi EDR/SIEM:** Mengembangkan signature deteksi telemetri untuk syscall unmapping memori dan alokasi `PAGE_EXECUTE_READWRITE` pada segmentasi PEB.
- **Threat Hunting Lanjut:** Memindai memori host untuk mencari ketidaksesuaian (*mismatch*) antara struktur `PEB->ImageBaseAddress` dengan file biner yang di-map di disk.
- **Evaluasi Ketahanan Endpoint:** Menguji apakah sensor pertahanan mampu mengidentifikasi eksekusi APC sebelum entry point biner utama berjalan.

## Prosedur

### 1. Dekonstruksi Alur Eksekusi Process Hollowing
Secara internal pada arsitektur Windows OS, alur injeksi process hollowing terdiri dari 5 fase:
1. **Target Spawning:** `CreateProcessW` dipanggil dengan flag `CREATE_SUSPENDED (0x00000004)`.
2. **Unmapping / Carving:** Memanggil `NtUnmapViewOfSection` untuk melepaskan section executable asli di memori target (alamat `ImageBase`).
3. **Memory Allocation:** `VirtualAllocEx` mengalokasikan region baru di memori target pada alamat image base yang diinginkan dengan proteksi `PAGE_EXECUTE_READWRITE`.
4. **PE Reconstruction & Writing:** Header PE dan tiap-tiap section (.text, .data, .rsrc) ditulis ke proses target menggunakan `WriteProcessMemory`. Jika relokasi dasar (base relocation) diperlukan, tabel delta delta relokasi dihitung ulang.
5. **Context Manipulation & Execution:** Konteks register thread dibaca melalui `GetThreadContext`, register RIP/RCX (x64) diarahkan ke `AddressOfEntryPoint` yang baru, disimpan dengan `SetThreadContext`, dan dijalankan melalui `ResumeThread`.

### 2. Dekonstruksi Variasi Early Bird APC
Early Bird APC mengubah vektor eksekusi:
1. Target dibuat dalam status `CREATE_SUSPENDED`.
2. Alokasi memori payload dilakukan melalui `VirtualAllocEx` dan ditulis via `WriteProcessMemory`.
3. Memanggil `QueueUserAPC` dengan parameter fungsi callback diarahkan ke alamat buffer shellcode/payload dan parameter thread handle proses yang ditangguhkan.
4. Ketika `ResumeThread` dipanggil, thread melakukan transisi kernel-ke-user mode. Scheduler kernel mengeksekusi rutin `KiInitializeUserApc`, memicu eksekusi payload sebelum hook EDR di `ntdll.dll` atau engine AV selesai memuat.

### 3. Deteksi Defensif: Validasi ImageBase vs VAD Mapping dalam C++
Berikut adalah kode program C++ untuk mendeteksi ketidakcocokan (*hollowed process mismatch*) antara `PEB->ImageBaseAddress` dengan backing file di disk:

```cpp
#include <windows.h>
#include <winternl.h>
#include <psapi.h>
#include <iostream>

typedef NTSTATUS(NTAPI* pfnNtQueryInformationProcess)(
    HANDLE ProcessHandle,
    PROCESSINFOCLASS ProcessInformationClass,
    PVOID ProcessInformation,
    ULONG ProcessInformationLength,
    PULONG ReturnLength
);

bool DetectProcessHollowing(DWORD pid) {
    HANDLE hProcess = OpenProcess(PROCESS_QUERY_INFORMATION | PROCESS_VM_READ, FALSE, pid);
    if (!hProcess) return false;

    HMODULE hNtdll = GetModuleHandleW(L"ntdll.dll");
    pfnNtQueryInformationProcess NtQueryInfoProcess = 
        (pfnNtQueryInformationProcess)GetProcAddress(hNtdll, "NtQueryInformationProcess");

    PROCESS_BASIC_INFORMATION pbi = { 0 };
    ULONG returnLength = 0;
    NTSTATUS status = NtQueryInfoProcess(hProcess, ProcessBasicInformation, &pbi, sizeof(pbi), &returnLength);

    if (status != 0 || !pbi.PebBaseAddress) {
        CloseHandle(hProcess);
        return false;
    }

    // Baca ImageBaseAddress dari struktur PEB
    PVOID pebImageBase = nullptr;
    SIZE_T bytesRead = 0;
    // Offset ImageBaseAddress pada PEB x64 adalah 0x10
    ReadProcessMemory(hProcess, (PBYTE)pbi.PebBaseAddress + 0x10, &pebImageBase, sizeof(PVOID), &bytesRead);

    // Kueri informasi memori pada ImageBaseAddress
    MEMORY_BASIC_INFORMATION mbi = { 0 };
    VirtualQueryEx(hProcess, pebImageBase, &mbi, sizeof(mbi));

    // Indikasi 1: Memori biner utama tidak di-back oleh file (MEM_PRIVATE alih-alih MEM_IMAGE)
    if (mbi.Type == MEM_PRIVATE) {
        std::cout << "[ALERT] Deteksi Process Hollowing pada PID: " << pid << std::endl;
        std::cout << "  -> Region ImageBase dialokasikan sebagai MEM_PRIVATE (bukan MEM_IMAGE file di disk)!" << std::endl;
        CloseHandle(hProcess);
        return true;
    }

    // Indikasi 2: Proteksi memori section executable adalah PAGE_EXECUTE_READWRITE (RWX)
    if (mbi.Protect == PAGE_EXECUTE_READWRITE) {
        std::cout << "[ALERT] Deteksi Proteksi RWX Anomali pada PID: " << pid << std::endl;
        CloseHandle(hProcess);
        return true;
    }

    CloseHandle(hProcess);
    return false;
}

int main() {
    DWORD targetPid = 1337; // Contoh target PID
    std::cout << "Memulai audit integritas VAD dan PEB untuk PID: " << targetPid << std::endl;
    DetectProcessHollowing(targetPid);
    return 0;
}
```

### 4. Telemetri Sysmon & Deteksi Berbasis SIGMA
- **Sysmon Event ID 25 (ProcessTampering - Image is replaced):**
  Sysmon modern memiliki pendeteksian spesifik terhadap modifikasi image biner di memori:
  ```xml
  <Sysmon schemaversion="4.90">
    <EventFiltering>
      <RuleGroup name="ProcessTampering" groupRelation="or">
        <ProcessTampering onmatch="include">
          <Type condition="is">Image is replaced</Type>
        </ProcessTampering>
      </RuleGroup>
    </EventFiltering>
  </Sysmon>
  ```
- **Sysmon Event ID 10 (ProcessAccess dengan Mask Mencurigakan):**
  Deteksi pembukaan handle ke proses sistem dengan hak akses `PROCESS_VM_WRITE (0x0020)` dan `PROCESS_VM_OPERATION (0x0008)` yang dieksekusi dari direktori user/temp.

### 5. Prosedur Triage Memori dengan Utilitas Forensik
1. Jalankan pemindaian otomatis memori menggunakan `pe-sieve` atau `hollows_hunter`:
   ```cmd
   hollows_hunter.exe /pname svchost.exe /hooks
   ```
2. Analisis output report: Cari temuan tagged `HOLLOWED` atau `UNMAPPED`.
3. Lakukan dump section memori yang anomali untuk analisis reverse engineering (ekstraksi konfigurasi C2).

## Best Practices
- **Implementasi Exploit Guard & ACG (Arbitrary Code Guard):** Aktifkan mitigasi `MitigationOptions` yang melarang modifikasi halaman executable (`PAGE_EXECUTE_READWRITE`) dan alokasi kode dinamis di proses sensitif.
- **Audit Process Spawning Flags:** Pantau telemetri kernel terhadap pemanggilan API `NtCreateUserProcess` yang menyertakan atribut `CreateSuspended` tanpa diikuti oleh eksekusi normal dalam waktu singkat.
- **Waspadai Anomali JIT Kompiler:** Aplikasi .NET (CLR) dan NodeJS secara alami mengalokasikan halaman `MEM_PRIVATE` dengan izin eksekusi. Pastikan pengecekan PEB dikhususkan untuk executable native C/C++ Windows non-managed.
- **Monitoring Driver ETW-ti:** Gunakan kernel-level telemetry dari provider `Microsoft-Windows-Threat-Intelligence` untuk menangkap event `MiUnmapViewOfSection` sebelum event sampai ke tingkat user-mode.

## Referensi Tools
- **Deteksi Memori Real-Time:** `pe-sieve`, `hollows_hunter`, `Moneta` (Forrest Orr), `Process Hacker / System Informer`.
- **Forensik Memori Pasif:** `Volatility 3` (plugin `windows.malfind`, `windows.vadinfo`), `Rekall`.
- **Audit Kernel & Debugging:** `WinDbg`, `Process Explorer` (memeriksa status image mapping).
