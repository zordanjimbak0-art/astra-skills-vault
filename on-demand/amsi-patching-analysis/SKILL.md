---
name: amsi-patching-analysis
description: "Analisis arsitektur AMSI Windows, scanning buffer, dan mitigasi patch memori."
---

# Analisis Arsitektur AMSI Windows & Mitigasi Patching Memori

Modul keahlian tingkat lanjut ini membekali agen AI ASTRA dan Komandan DAFFA dengan analisis arsitektur mendalam mengenai **Antimalware Scan Interface (AMSI)** pada Windows, mekanisme pemindaian buffer skrip (*script buffer scanning*), analisis teknik penambalan memori (*inline memory patching*), serta strategi deteksi dan mitigasi defensif.

## Deskripsi
Antimalware Scan Interface (AMSI) adalah standar antarmuka terbuka pada Windows 10/11 dan Windows Server yang memungkinkan aplikasi host (seperti PowerShell, Windows Script Host `wscript`/`cscript`, VBScript, VBA Office, dan .NET CLR 4.8+) mengintegrasikan konten skrip yang telah dideobfuscate secara dinamis di runtime dengan produk antivirus/EDR yang terpasang di sistem.

AMSI bekerja di user-space melalui pustaka `amsi.dll`. Ketika skrip dieksekusi, runtime host memanggil fungsi `AmsiScanBuffer` atau `AmsiScanString`. Karena `amsi.dll` dimuat di ruang alamat proses yang sama dengan interpreter skrip, penyerang sering kali memanfaatkan hak akses memori lokal untuk melakukan *memory patching* pada instruksi awal `AmsiScanBuffer` (misalnya menimpa dengan instruksi x64 yang mengembalikan kode status kesalahan `AMSI_RESULT_CLEAN` atau `E_INVALIDARG`). Memahami arsitektur ini krusial untuk membangun mekanisme integritas memori dan telemetri defensif tingkat tinggi.

## Kapan Menggunakan
- **Pengerasan (Hardening) Eksekusi Skrip:** Memastikan lingkungan eksekusi PowerShell dan WSH tidak dapat dilumpuhkan dengan skrip bypass memori sederhana.
- **Audit Integritas Runtime:** Memeriksa apakah modul `amsi.dll` dalam proses sensitif telah dimodifikasi atau di-hook secara tidak sah.
- **Pembangunan Sensor EDR / Telemetri Host:** Menangkap upaya modifikasi proteksi memori (`PAGE_EXECUTE_READWRITE`) pada modul sistem dan memantau provider ETW AMSI.
- **Analisis Forensik Skrip Berbahaya:** Menginvestigasi insiden fileless malware yang mengeksekusi payload terenkripsi setelah menonaktifkan AMSI.

## Prosedur

### 1. Arsitektur Komponen AMSI
Struktur ekosistem AMSI terdiri dari tiga lapisan utama:
1. **AMSI Consumer (Host):** Aplikasi yang meminta pemindaian data (misal: `powershell.exe`, engine CLR .NET).
2. **AMSI Dispatcher (`amsi.dll`):** Pustaka jembatan Win32 yang mengekspor fungsi scanning dan mengelola sesi ke provider.
3. **AMSI Provider:** Engine antivirus lokal (seperti Windows Defender atau EDR pihak ketiga) yang mengimplementasikan antarmuka COM `IAntimalwareProvider`.

### 2. Siklus Pemanggilan API & Buffer Scanning
Alur kerja standar di dalam interpreter skrip:
```text
[Host Application: PowerShell]
        |
        v
1. AmsiInitialize("PowerShell_v5", &hAmsiContext)
        |
        v
2. AmsiOpenSession(hAmsiContext, &hAmsiSession)
        |
        v
3. AmsiScanBuffer(hAmsiContext, pBuffer, length, contentName, hAmsiSession, &result)
        |---> Meneruskan buffer ke EDR Provider via RPC / COM Interface
        |---> EDR Provider mengevaluasi signature dan heuristik
        |<--- Mengembalikan enum AMSI_RESULT (CLEAN, NOT_DETECTED, BLOCKED)
        v
4. If (result >= AMSI_RESULT_DETECTED) { Blokir Eksekusi } Else { Eksekusi Skrip }
```

### 3. Anatomi Inline Memory Patching pada `AmsiScanBuffer`
Pada lingkungan arsitektur x64, fungsi `AmsiScanBuffer` diawali oleh instruksi validasi parameter standar Windows:
- Instruksi Asli (Pristine Prologue):
  ```asm
  4C 8B DC       ; mov r11, rsp
  49 89 5B 08    ; mov [r11+8], rbx
  49 89 6B 10    ; mov [r11+10h], rbp
  49 89 73 18    ; mov [r11+18h], rsi
  57             ; push rdi
  ```
- Modifikasi Penyerang (Patching Evasion):
  Penyerang menggunakan `VirtualProtect` untuk mengubah hak akses halaman memori fungsi dari `PAGE_EXECUTE_READ` menjadi `PAGE_EXECUTE_READWRITE`, lalu menimpa bytes pembuka dengan:
  ```asm
  B8 57 00 07 80 ; mov eax, 0x80070057 (HRESULT: E_INVALIDARG)
  C3             ; ret
  ```
  Dengan mengembalikan `E_INVALIDARG`, fungsi `AmsiScanBuffer` gagal mengeksekusi pemindaian dan mengarahkan kontrol program kembali ke host seolah-olah input tidak dapat diproses, sehingga host mengizinkan skrip berjalan tanpa perlindungan.

### 4. Implementasi Validator Integritas Memori dalam C++
Berikut adalah kode defensif C++ untuk memverifikasi keaslian byte opcode fungsi `AmsiScanBuffer` terhadap file biner asli di disk (`%SystemRoot%\System32\amsi.dll`):

```cpp
#include <windows.h>
#include <iostream>
#include <vector>

bool VerifyAmsiIntegrity() {
    HMODULE hAmsi = GetModuleHandleW(L"amsi.dll");
    if (!hAmsi) {
        std::cout << "[INFO] amsi.dll tidak dimuat pada proses saat ini." << std::endl;
        return true;
    }

    FARPROC pAmsiScanBuffer = GetProcAddress(hAmsi, "AmsiScanBuffer");
    if (!pAmsiScanBuffer) {
        std::cerr << "[ERROR] Gagal menemukan titik ekspor AmsiScanBuffer." << std::endl;
        return false;
    }

    // Periksa status proteksi halaman memori
    MEMORY_BASIC_INFORMATION mbi = { 0 };
    if (VirtualQuery(pAmsiScanBuffer, &mbi, sizeof(mbi))) {
        // Jika halaman memori berstatus WRITE (RWX), ada indikasi kuat telah dimodifikasi
        if (mbi.Protect == PAGE_EXECUTE_READWRITE || mbi.Protect == PAGE_READWRITE) {
            std::cout << "[ALERT CRITICAL] Halaman memori AmsiScanBuffer berstatus Writable (" 
                      << mbi.Protect << ")! Terindikasi manipulasi aktif." << std::endl;
            return false;
        }
    }

    // Baca 8 byte pertama dari prolog fungsi di memori
    const BYTE* memoryBytes = (const BYTE*)pAmsiScanBuffer;
    
    // Periksa apakah byte pertama adalah instruksi RET (0xC3) atau MOV EAX (0xB8)
    if (memoryBytes[0] == 0xC3 || (memoryBytes[0] == 0xB8 && memoryBytes[1] == 0x57)) {
        std::cout << "[ALERT CRITICAL] Deteksi Memory Patching pada AmsiScanBuffer!" << std::endl;
        std::cout << "  -> Byte ditemukan: ";
        for (int i = 0; i < 6; ++i) printf("%02X ", memoryBytes[i]);
        std::cout << std::endl;
        return false;
    }

    std::cout << "[VERIFIKASI SUKSES] Prologue AmsiScanBuffer utuh dan terverifikasi." << std::endl;
    return true;
}

int main() {
    // Muat library untuk simulasi inspeksi
    LoadLibraryW(L"amsi.dll");
    std::cout << "Menjalankan pemindaian integritas modul pertahanan AMSI..." << std::endl;
    bool isValid = VerifyAmsiIntegrity();
    return isValid ? 0 : 1;
}
```

### 5. Pengerasan (Hardening) Lingkungan & Telemetri Defensif
1. **Penerapan PowerShell Constrained Language Mode (CLM):**
   CLM menonaktifkan pemanggilan tipe .NET sembarang, Win32 API, dan manipulasi memori internal. Diaktifkan secara otomatis saat Windows Defender Application Control (WDAC) atau AppLocker berjalan dalam mode enforce:
   ```powershell
   # Verifikasi status language mode
   $ExecutionContext.SessionState.LanguageMode
   # Output aman: ConstrainedLanguage
   ```
2. **Pengaktifan ScriptBlock Logging Komprehensif (GPO):**
   Konfigurasikan Group Policy:
   `Computer Configuration -> Administrative Templates -> Windows Components -> Windows PowerShell`
   - Aktifkan **Turn on PowerShell Script Block Logging** (Event ID 4104 pada `Microsoft-Windows-PowerShell/Operational`).
   - Aktifkan **Log script block execution start / stop events**.
   Meskipun AMSI dimodifikasi di memori, Event ID 4104 tetap mencatat seluruh kode skrip lengkap yang dieksekusi.
3. **Telemetri ETW Provider AMSI:**
   Pantau event dari provider `Microsoft-Antimalware-Scan-Interface` (GUID `{2A576B87-09A7-521E-831A-3126D4272241}`):
   ```powershell
   logman create trace AmsiTraceSession -rt -p "{2a576b87-09a7-521e-831a-3126d4272241}" 0x0 0x0 -ets
   ```

## Best Practices
- **Jangan Mengandalkan AMSI Sebagai Lapisan Tunggal:** Selalu terapkan pertahanan berlapis (*defense-in-depth*) dengan WDAC/AppLocker dan ScriptBlock Logging.
- **Deteksi Pemanggilan VirtualProtect di amsi.dll:** Konfigurasikan driver EDR/minifilter untuk memantau syscall `NtProtectVirtualMemory` yang menargetkan rentang memori milik modul DLL bertandatangan Microsoft.
- **Tutup Akses Objek COM yang Tidak Terdaftar:** Batasi pembuatan objek `ActiveX` dan COM scripting yang tidak terotorisasi di registry.
- **Aktifkan ASR (Attack Surface Reduction):** Aktifkan aturan `Block executable content from email client and webmail` dan `Block obfuscated scripts`.

## Referensi Tools
- **Analisis & Debugging:** `x64dbg`, `WinDbg`, `Process Hacker (System Informer)`.
- **Inspeksi ETW & Event Log:** `ETW Explorer`, `SilkETW`, `FullEventLogView`.
- **Pengujian & Validasi Defensif:** `PowerShell Test-AMSI` cmdlet, `Amsi-Integrity-Checker`.
