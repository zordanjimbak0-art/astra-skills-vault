---
name: powershell-offensive
description: "Skrip PowerShell untuk audit keamanan ofensif, AMSI analysis."
---

# PowerShell Security Auditing & Control Hardening

Modul keahlian khusus ini membekali agen AI ASTRA dan Komandan DAFFA dengan metodologi audit postur keamanan PowerShell, analisis cara kerja Antimalware Scan Interface (AMSI), konfigurasi telemetri Script Block Logging (Event ID 4104), serta evaluasi dan penegakan Constrained Language Mode (CLM) untuk menangkal eksekusi kode berbahaya.

## Deskripsi
PowerShell adalah antarmuka otomatisasi dan administrasi utama pada sistem operasi Windows modern. Karena akses mendalamnya ke .NET Framework dan Windows API, PowerShell kerap dijadikan target vektor Living-off-the-Land (LotL) oleh penyerang. Skill ini mencakup audit keamanan eksekusi skrip, analisis deteksi AMSI, pemantauan Script Block Logging, pengujian dan penegakan Constrained Language Mode (CLM), serta deteksi pola skrip terobfuskasi dalam konteks audit pertahanan sistem.

## Kapan Menggunakan
- **Audit Postur Keamanan Endpoint Windows:** Memeriksa kesiapan kontrol pertahanan eksekusi skrip di workstation dan server.
- **Implementasi Kebijakan AppLocker / WDAC:** Mengonfigurasi lingkungan sistem agar otomatis mengunci sesi PowerShell non-admin ke dalam Constrained Language Mode.
- **Konfigurasi Logging Telemetri EDR/SIEM:** Mengaktifkan logging mendalam (Script Block, Module, dan Transcription Logging) untuk deteksi ancaman real-time.
- **Analisis Forensik Skrip Mencurigakan:** Mendekode dan menganalisis artefak skrip PowerShell yang ditemukan dalam investigasi insiden keamanan.

## Prosedur

### 1. Evaluasi Execution Policy & Kesalahpahaman Keamanan
- **Audit Status Kebijakan Eksekusi Saat Ini:**
  ```powershell
  Get-ExecutionPolicy -List
  ```
- **Prinsip Penting:** *ExecutionPolicy bukanlah batas keamanan (security boundary)* melainkan pengaman dasar agar pengguna awam tidak sengaja menjalankan skrip eksternal. ExecutionPolicy dapat dengan mudah dilintasi dengan parameter `-ExecutionPolicy Bypass` atau `-EncodedCommand`.
- **Batas Keamanan Nyata:** Proteksi eksekusi sejati harus mengandalkan **Windows Defender Application Control (WDAC)** atau **AppLocker** yang menegakkan Constrained Language Mode.

### 2. Analisis Mekanisme Antimalware Scan Interface (AMSI)
- **Cara Kerja AMSI:** AMSI adalah antarmuka standar di mana engine hosting (PowerShell, WScript, CScript, Office Macro) meneruskan buffer konten skrip yang telah didekode atau dievaluasi ke engine antivirus/EDR yang terdaftar di sistem (`AmsiScanBuffer` / `AmsiOpenSession`).
- **Audit Proteksi AMSI:** Uji apakah AMSI aktif dan merespons deteksi dengan string pengujian standar (misal string uji EICAR atau string pengujian AMSI resmi Microsoft):
  ```powershell
  'AMSI Test Sample: ' + '7e72c8ce-8610-4339-bb59-1f0e0abb49a9'
  ```
  *(Sistem yang terlindungi akan memunculkan pesan error pemblokiran dari antivirus).*
- **Deteksi Upaya Tampering AMSI:** Pantau upaya patching memori terhadap pustaka `amsi.dll` (misal modifikasi instruksi fungsi `AmsiScanBuffer` di runtime) melalui sensor EDR atau Sysmon Event ID 10 (ProcessAccess).

### 3. Konfigurasi Script Block Logging & Transcription (Event ID 4104)
- **Aktivasi via Registry / Group Policy:**
  Pastikan registry key berikut terkonfigurasi pada mesin:
  ```powershell
  $regPath = "HKLM:\Software\Policies\Microsoft\Windows\PowerShell\ScriptBlockLogging"
  if (!(Test-Path $regPath)) { New-Item -Path $regPath -Force | Out-Null }
  Set-ItemProperty -Path $regPath -Name "EnableScriptBlockLogging" -Value 1 -Type DWord
  Set-ItemProperty -Path $regPath -Name "EnableScriptBlockInvocationLogging" -Value 1 -Type DWord
  ```
- **Aktivasi Transcription Logging:**
  Mencatat seluruh input dan output terminal sesi PowerShell ke direktori log yang terlindungi:
  ```powershell
  $transPath = "HKLM:\Software\Policies\Microsoft\Windows\PowerShell\Transcription"
  if (!(Test-Path $transPath)) { New-Item -Path $transPath -Force | Out-Null }
  Set-ItemProperty -Path $transPath -Name "EnableTranscripting" -Value 1 -Type DWord
  Set-ItemProperty -Path $transPath -Name "OutputDirectory" -Value "C:\PSTranscripts" -Type String
  ```
- **Inspeksi Log di Event Viewer:**
  Buka jalur: `Applications and Services Logs -> Microsoft -> Windows -> PowerShell/Operational`.
  Fokus pada **Event ID 4104** (Script Block text logging) yang merekam isi skrip lengkap bahkan setelah melalui beberapa lapisan decoding/obfuskasi runtime.

### 4. Evaluasi & Penegakan Constrained Language Mode (CLM)
- **Pemeriksaan Mode Bahasa Sesi Saat Ini:**
  ```powershell
  $ExecutionContext.SessionState.LanguageMode
  ```
- **Perbedaan Mode:**
  - `FullLanguage`: Akses tanpa batas ke seluruh .NET runtime API, tipe objek custom, dan pemanggilan unmanaged Win32 API.
  - `ConstrainedLanguage`: Membatasi tipe data hanya pada tipe primitif yang aman (string, integer, boolean), memblokir manipulasi pointer memori, refleksi .NET, add-type kompilasi C#, serta eksekusi COM object berbahaya.
- **Pengujian Simulasi CLM dalam Sesi:**
  ```powershell
  $ExecutionContext.SessionState.LanguageMode = "ConstrainedLanguage"
  ```
- **Penegakan Permanen:** Ditegakkan secara otomatis pada tingkat kernel/OS saat Windows Defender Application Control (WDAC) atau AppLocker diaktifkan dalam mode whitelist.

### 5. Audit Pola Obfuskasi & Download Cradles
- Buat kueri audit untuk mendeteksi konstruksi berbahaya di log Script Block:
  - Download cradle jaringan: `Net.WebClient`, `DownloadFile`, `DownloadString`, `Invoke-WebRequest`, `Bitstransfer`.
  - Eksekusi string memori: `Invoke-Expression`, `IEX`, `[ScriptBlock]::Create()`.
  - Obfuskasi format teks: Penggunaan berlebihan karakter backtick (`` ` ``), concat operator (`+`), string reversal, enkripsi Base64 ganda (`[System.Convert]::FromBase64String`).

## Best Practices
- Hapus atau nonaktifkan fitur opsional versi lawas PowerShell v2 (`Disable-WindowsOptionalFeature -Online -FeatureName MicrosoftWindowsPowerShellV2Root`) agar penyerang tidak dapat melakukan downgrade attack untuk memotong AMSI.
- Terapkan kebijakan AppLocker / WDAC agar akun pengguna non-administrator secara default selalu berjalan dalam Constrained Language Mode.
- Forward seluruh log Event ID 4104 dan 4103 ke SIEM terpusat dengan alert instan untuk pendeteksian keyword berisiko tinggi.
- Batasi akses ke direktori penyimpanan transkrip PowerShell (`C:\PSTranscripts`) hanya untuk grup Administrator dan Security Auditor.

## Referensi Tools
- **Built-in Windows Cmdlets:** `Get-ExecutionPolicy`, `Set-ExecutionPolicy`, `$ExecutionContext.SessionState`.
- **Audit & Endpoint Security:** Microsoft Defender for Endpoint (MDE), Sysmon (Event ID 1 process creation & ID 7 module loading).
- **Hardening Frameworks:** Microsoft Security Compliance Toolkit, CIS Benchmark for Windows 10/11, WDAC Wizard.
- **Log Collectors & SIEM:** Winlogbeat, Splunk Universal Forwarder, Elastic Agent.
