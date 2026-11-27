---
name: windows-defender-config
description: "Konfigurasi lanjutan Windows Defender, exclusion rules, ASR rules."
---

# Konfigurasi Lanjutan Windows Defender & Hardening Endpoint

Modul keahlian konfigurasi sistem pertahanan Windows ini membekali agen AI ASTRA dan Komandan DAFFA dengan prosedur teknis pengerasan (hardening) Microsoft Defender Antivirus, penerapan aturan Attack Surface Reduction (ASR), manajemen pengecualian (*exclusion rules*) yang aman, aktivasi proteksi anti-ransomware Controlled Folder Access (CFA), serta mitigasi memori tingkat lanjut melalui Exploit Protection.

## Deskripsi
Microsoft Defender Antivirus pada Windows 10/11 dan Windows Server adalah mesin proteksi endpoint bawaan yang sangat kapabel bila dikonfigurasi melampaui setelan standarnya. Skill ini memandu pengelolaan parameter Defender menggunakan modul PowerShell `Defender`, penerapan GUID rule ASR untuk memutus vektor serangan berbasis dokumen Office dan skrip, isolasi folder penting dari modifikasi ransomware, serta konfigurasi mitigasi proses seperti DEP, ASLR, dan Control Flow Guard (CFG).

## Kapan Menggunakan
- **Hardening Endpoint Workstation & Server:** Memperkuat postur keamanan sistem operasi Windows terhadap malware modular dan teknik Living-off-the-Land (LotL).
- **Mitigasi Serangan Ransomware:** Mengunci folder data berharga agar hanya aplikasi terpercaya yang dapat memodifikasi file di dalamnya.
- **Audit & Pembersihan Exclusion List:** Menghapus pengecualian folder/file liar yang sering dimanfaatkan malware untuk bersembunyi dari pemindaian antivirus.
- **Implementasi Standar Kepatuhan Keamanan:** Menerapkan baseline keamanan Microsoft Security Baseline atau CIS Windows Benchmark.

## Prosedur

### 1. Audit Status & Konfigurasi Defender Saat Ini
- **Pemeriksaan Status Operasional:**
  ```powershell
  Get-MpComputerStatus | Select-Object AntivirusEnabled, RealTimeProtectionEnabled, IoavProtectionEnabled, AntispywareSignatureVersion, FullScanAge
  ```
- **Inspeksi Preferensi & Pengecualian Aktif:**
  ```powershell
  Get-MpPreference | Select-Object -Property ExclusionPath, ExclusionProcess, ExclusionExtension, AttackSurfaceReductionRules_Ids, EnableControlledFolderAccess
  ```

### 2. Penerapan Attack Surface Reduction (ASR) Rules
ASR rules memblokir perilaku umum yang sering dieksploitasi oleh penyerang. Terapkan GUID rule dengan action `1` (Block / Enforce) atau `2` (Audit):
- **Daftar GUID ASR Esensial:**
  - `D4F940AB-401B-4EFC-AADC-AD5F3C50688A`: Blokir aplikasi Office membuat child process.
  - `92E97FA1-2EDF-4476-BDD6-9DD0B4DDDC7B`: Blokir pemanggilan Win32 API dari Office macro.
  - `56EB6159-3584-4761-A01B-05102E4C6E87`: Blokir eksekusi skrip mencurigakan atau diobfuskasi.
  - `01443614-cd74-433a-b99e-2ecdc07bfc25`: Blokir Adobe Reader membuat child process.
  - `9e6c4e1f-7d60-472f-ba1a-a39ef669e4b2`: Blokir pencurian kredensial dari LSASS (credential stealing).
  - `b2b3f03d-6a65-4f7b-a9c7-1c7ef74a9ba4`: Blokir binary yang tidak terpercaya/kurang dikenal.
- **Perintah PowerShell Mengaktifkan Rule ASR:**
  ```powershell
  $ruleId = "9e6c4e1f-7d60-472f-ba1a-a39ef669e4b2"
  Add-MpPreference -AttackSurfaceReductionRules_Ids $ruleId -AttackSurfaceReductionRules_Actions Enabled
  ```

### 3. Konfigurasi Controlled Folder Access (Proteksi Anti-Ransomware)
- **Aktivasi Fitur Controlled Folder Access:**
  ```powershell
  Set-MpPreference -EnableControlledFolderAccess Enabled
  ```
- **Menambahkan Folder Data Sensitif ke Daftar Terproteksi:**
  ```powershell
  Add-MpPreference -ControlledFolderAccessProtectedFolders "D:\DataProyek"
  Add-MpPreference -ControlledFolderAccessProtectedFolders "E:\DatabaseBackup"
  ```
- **Memberikan Izin pada Aplikasi Terpercaya (Whitelisting):**
  Hanya izinkan executable spesifik yang legal dan terverifikasi untuk menulis ke folder terproteksi:
  ```powershell
  Add-MpPreference -ControlledFolderAccessAllowedApplications "C:\Program Files\AplikasiSaya\app.exe"
  ```

### 4. Praktik Manajemen Exclusion yang Aman
- **Bahaya Exclusion Liar:** Jangan pernah menambahkan folder umum (seperti `C:\`, `C:\Windows\Temp`, atau `C:\Users\Public`) ke dalam `ExclusionPath`.
- **Menambahkan Pengecualian Terbatas (Least Privilege Exclusions):**
  Hanya kecualikan direktori build internal proyek pengembang yang sangat terisolasi:
  ```powershell
  Add-MpPreference -ExclusionPath "C:\Users\USER\Documents\Game\BuildArtifacts\"
  ```
- **Audit Rutin & Hapus Exclusion Tak Dikenal:**
  ```powershell
  Remove-MpPreference -ExclusionPath "C:\SuspiciousFolder\"
  ```

### 5. Konfigurasi Exploit Protection (Process Mitigation)
- **Pengaturan Mitigasi Memori Global:**
  Aktifkan proteksi Data Execution Prevention (DEP) dan Mandatory Address Space Layout Randomization (ASLR):
  ```powershell
  Set-ProcessMitigation -System -Enable DEP,SEHOP
  ```
- **Penerapan Mitigasi Khusus per Aplikasi:**
  Kunci proteksi pada browser atau biner khusus:
  ```powershell
  Set-ProcessMitigation -Name custom_app.exe -Enable HighEntropyASLR,StrictHandleCheck,DisableExtensionPoints
  ```

## Best Practices
- **Evaluasi Mode Audit Terlebih Dahulu:** Sebelum menerapkan aturan ASR dalam mode Block permanen, jalankan dalam mode Audit (`Action = 2`) selama 1-2 minggu untuk memverifikasi apakah ada aplikasi legal internal yang terblokir (cek Event ID 1121/1122).
- **Proteksi Anti-Tampering:** Pastikan fitur *Tamper Protection* aktif melalui Windows Security App atau Group Policy untuk mencegah malware mematikan Defender melalui registry `DisableAntiSpyware`.
- **Pemantauan Log Terpusat:** Pantau log Defender di Event Viewer: `Applications and Services Logs -> Microsoft -> Windows -> Windows Defender/Operational` (Event ID 1116 = Malware Ditemukan, 1117 = Tindakan Karantina Sukses, 1121 = ASR Rule Memblokir Operasi).
- **Pembaruan Definisi Berkelanjutan:** Pastikan update signature Defender diperbarui minimal setiap 4-8 jam melalui `Update-MpSignature`.

## Referensi Tools
- **PowerShell Module:** Modul bawaan `Defender` (`Get-MpPreference`, `Set-MpPreference`, `Add-MpPreference`, `Update-MpSignature`).
- **Sysinternals Suite:** Process Explorer, AccessChk (untuk memverifikasi ACL pada service Defender).
- **Audit & Baseline:** Microsoft Security Compliance Toolkit, LGPO (Local Group Policy Object utility), CIS Windows Benchmarks.
- **Monitoring Event:** Windows Event Viewer, Sysmon, Microsoft Defender for Endpoint (MDE).
