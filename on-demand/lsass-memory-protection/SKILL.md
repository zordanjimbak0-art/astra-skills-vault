---
name: lsass-memory-protection
description: "Konfigurasi proteksi LSASS Windows, RunAsPPL, Credential Guard, dan audit token."
---

# Proteksi Memori LSASS Windows, RunAsPPL & Credential Guard

Modul keahlian tingkat lanjut ini membekali agen AI ASTRA dan Komandan DAFFA dengan strategi komprehensif untuk mengamankan proses **Local Security Authority Subsystem Service (`lsass.exe`)** dari teknik ekstraksi kredensial (*credential dumping*), implementasi **Protected Process Light (RunAsPPL)**, **Credential Guard (VBS)**, dan audit token privilege.

## Deskripsi
Proses `lsass.exe` bertanggung jawab memvalidasi otentikasi pengguna, mengelola token keamanan, serta menyimpan kredensial runtime (seperti NTLM hashes, tiket Kerberos TGT/TGS, dan plain-text password jika WDigest aktif). Karena perannya yang sentral, LSASS merupakan target utama penyerang dalam tahap post-exploitation untuk eskalasi hak istimewa (*privilege escalation*) dan pergerakan lateral (*lateral movement*) menggunakan perkakas seperti Mimikatz, ProcDump, atau `comsvcs.dll MiniDump`.

Arsitektur pertahanan modern Windows menyediakan lapisan proteksi multi-tier:
1. **LSA Protection (RunAsPPL):** Menetapkan LSASS sebagai proses PPL (*Protected Process Light*). Proses non-PPL (bahkan dengan hak akses `NT AUTHORITY\SYSTEM` atau `SeDebugPrivilege`) dilarang membuka handle ke LSASS dengan akses baca/tulis memori (`PROCESS_VM_READ`, `PROCESS_VM_WRITE`).
2. **Credential Guard (VBS):** Menggunakan Virtualization-Based Security (VBS) berbasis Hyper-V untuk mengisolasi rahasia otentikasi (kunci LSA, hash, Kerberos) di dalam micro-kernel terpisah bernama *Isolated User Mode (IUM)* atau *Virtual Secure Mode (VSM)* yang sama sekali tidak dapat diakses dari OS host konvensional.

## Kapan Menggunakan
- **Pengerasan (Hardening) Host & Server:** Mengamankan Active Directory Domain Controller (DC), jump host, dan workstation enterprise.
- **Mitigasi Serangan Credential Dumping:** Mencegah tool ekstraksi memori membaca artefak NTLM, DPAPI, dan Kerberos secara sepihak.
- **Audit Token & Privilege Hunting:** Membatasi akun pengguna dan grup administratif dari penyalahgunaan hak istimewa `SeDebugPrivilege`.
- **Pemantauan SOC / SIEM Real-Time:** Menangkap telemetri pembuatan handle yang mencurigakan ke proses `lsass.exe`.

## Prosedur

### 1. Konfigurasi LSA Protection (RunAsPPL)
- **Aktivasi Mode Audit Terlebih Dahulu (Direkomendasikan untuk Enterprise):**
  Sebelum mengaktifkan proteksi penuh, uji apakah terdapat plugin/driver smart card pihak ketiga yang belum ditandatangani oleh Microsoft:
  ```powershell
  # Aktifkan mode audit di registry
  New-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\Lsa" `
      -Name "AuditLevel" -Value 8 -PropertyType DWORD -Force
  ```
  Pantau Event Viewer pada: `Applications and Services Logs -> Microsoft -> Windows -> CodeIntegrity -> Operational`.
  - **Event ID 3065 / 3066:** Menandakan adanya binary yang akan diblokir saat RunAsPPL aktif.

- **Aktivasi Enforce RunAsPPL & RunAsPPLBoot:**
  ```powershell
  # Nilai 1 = RunAsPPL aktif (dapat dinonaktifkan via registry)
  # Nilai 2 = RunAsPPL aktif dan dikunci oleh UEFI (RunAsPPLBoot, tidak dapat dinonaktifkan tanpa akses firmware)
  Set-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\Lsa" `
      -Name "RunAsPPL" -Value 1 -Type DWord -Force

  Set-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\Lsa" `
      -Name "RunAsPPLBoot" -Value 2 -Type DWord -Force
  ```
  *Restart sistem diperlukan untuk menerapkan perubahan tingkat kernel.*

### 2. Penerapan Windows Defender Credential Guard (VBS/HVCI)
Credential Guard memerlukan arsitektur 64-bit, UEFI Secure Boot, dan virtualisasi CPU (Intel VT-x / AMD-V) aktif:
- **Konfigurasi via Group Policy (GPO):**
  1. Buka `gpedit.msc`.
  2. Masuk ke: `Computer Configuration -> Administrative Templates -> System -> Device Guard`.
  3. Buka **Turn On Virtualization Based Security**:
     - Atur ke **Enabled**.
     - *Select Platform Security Level:* **Secure Boot and DMA Protection**.
     - *Virtualization Based Protection of Code Integrity:* **Enabled with UEFI lock**.
     - *Credential Guard Configuration:* **Enabled with UEFI lock**.
     - *Secure Launch Configuration:* **Enabled**.

### 3. Pembatasan Token Hak Istimewa (`SeDebugPrivilege`)
Hak `SeDebugPrivilege` memungkinkan proses untuk membuka handle ke proses apa pun di sistem dengan hak penuh:
1. Buka `secpol.msc` (Local Security Policy).
2. Navigasikan ke: `Security Settings -> Local Policies -> User Rights Assignment`.
3. Buka kebijakan **Debug programs**.
4. Hapus seluruh pengguna dan grup, sisakan hanya akun administratif lokal strictly terkontrol atau kosongkan sama sekali untuk server layanan.

### 4. Konfigurasi Sysmon Rule untuk Deteksi Akses Handle LSASS (Event ID 10)
Berikut adalah konfigurasi filter XML Sysmon untuk mendeteksi pembukaan handle ke `lsass.exe` dengan hak akses berbahaya:

```xml
<Sysmon schemaversion="4.90">
  <EventFiltering>
    <RuleGroup name="LSASS_Protection" groupRelation="or">
      <ProcessAccess onmatch="include">
        <TargetImage condition="is">C:\Windows\System32\lsass.exe</TargetImage>
      </ProcessAccess>
    </RuleGroup>
    <RuleGroup name="LSASS_Exclusions" groupRelation="and">
      <ProcessAccess onmatch="exclude">
        <!-- Kecualikan proses sistem bawaan yang sah -->
        <SourceImage condition="is">C:\Windows\System32\svchost.exe</SourceImage>
        <SourceImage condition="is">C:\Windows\System32\csrss.exe</SourceImage>
        <SourceImage condition="is">C:\Windows\System32\winlogon.exe</SourceImage>
        <SourceImage condition="is">C:\Program Files\Windows Defender\MsMpEng.exe</SourceImage>
        <!-- GrantedAccess 0x1400 atau 0x1000 umum untuk query status biasa -->
        <GrantedAccess condition="is">0x1000</GrantedAccess>
      </ProcessAccess>
    </RuleGroup>
  </EventFiltering>
</Sysmon>
```
*Tanda Bahaya GrantedAccess:* Nilai seperti `0x1010` (QUERY_LIMITED + VM_READ), `0x1038` (QUERY_LIMITED + VM_READ + VM_WRITE), atau `0x1FFFFF` (PROCESS_ALL_ACCESS) dari proses seperti `cmd.exe`, `powershell.exe`, atau `rundll32.exe`.

### 5. Skrip Audit Otomasi Status Proteksi LSASS Berbasis PowerShell
Berikut adalah skrip audit untuk memvalidasi konfigurasi LSA Protection dan status Credential Guard:

```powershell
Write-Host "=== AUDIT KEAMANAN SUBSISTEM LSASS WINDOWS ===" -ForegroundColor Cyan

# 1. Audit Registry RunAsPPL
$lsaKey = "HKLM:\SYSTEM\CurrentControlSet\Control\Lsa"
$pplValue = (Get-ItemProperty -Path $lsaKey -ErrorAction SilentlyContinue).RunAsPPL
$pplBootValue = (Get-ItemProperty -Path $lsaKey -ErrorAction SilentlyContinue).RunAsPPLBoot

Write-Host "[1] Status Registry LSA Protection:"
if ($pplValue -eq 1 -or $pplValue -eq 2) {
    Write-Host "  -> RunAsPPL: DIAKTIFKAN (Value: $pplValue)" -ForegroundColor Green
} else {
    Write-Host "  -> RunAsPPL: TIDAK DIAKTIFKAN (Rentan Mimikatz!)" -ForegroundColor Red
}

if ($pplBootValue -eq 2) {
    Write-Host "  -> RunAsPPLBoot: DIKUNCI UEFI (Proteksi Maksimal)" -ForegroundColor Green
}

# 2. Audit WMI Virtualization-Based Security (VBS) & Credential Guard
Write-Host "`n[2] Status Credential Guard (VBS):"
$dg = Get-CimInstance -Namespace "root\Microsoft\Windows\DeviceGuard" -ClassName "Win32_DeviceGuard" -ErrorAction SilentlyContinue

if ($dg) {
    $vbsRunning = $dg.VirtualizationBasedSecurityStatus -eq 2
    Write-Host "  -> Status Layanan VBS: $(if ($vbsRunning) {'BERJALAN'} else {'NONAKTIF'})" `
        -ForegroundColor $(if ($vbsRunning) {'Green'} else {'Red'})

    # Kode 1 pada SecurityServicesRunning merepresentasikan Credential Guard
    $credGuardRunning = $dg.SecurityServicesRunning -contains 1
    Write-Host "  -> Credential Guard: $(if ($credGuardRunning) {'AKTIF (IUM Terisolasi)'} else {'NONAKTIF'})" `
        -ForegroundColor $(if ($credGuardRunning) {'Green'} else {'Red'})
} else {
    Write-Host "  -> Tidak dapat mengakses WMI Win32_DeviceGuard." -ForegroundColor Yellow
}

# 3. Audit Status WDigest (Penyimpanan Plaintext Password)
$wdigestKey = "HKLM:\SYSTEM\CurrentControlSet\Control\SecurityProviders\WDigest"
$useLogonCredential = (Get-ItemProperty -Path $wdigestKey -ErrorAction SilentlyContinue).UseLogonCredential
Write-Host "`n[3] Status WDigest Plaintext Caching:"
if ($useLogonCredential -eq 0 -or $null -eq $useLogonCredential) {
    Write-Host "  -> WDigest Plaintext Caching: NONAKTIF (Aman)" -ForegroundColor Green
} else {
    Write-Host "  -> WDigest Plaintext Caching: AKTIF! (Password tersimpan dalam teks terbuka di RAM)" -ForegroundColor Red
}
```

## Best Practices
- **Kombinasikan RunAsPPL dengan Credential Guard:** RunAsPPL melindungi proses LSASS dari injeksi kode user-mode, sedangkan Credential Guard melindungi rahasia kredensial meskipun ada driver kernel jahat (BYOVD) yang berhasil mematikan bit PPL pada objek `EPROCESS`.
- **Aktifkan Aturan Attack Surface Reduction (ASR):** Aktifkan aturan Windows Defender ASR GUID `9e6c4e1f-7d60-472f-ba1a-a39ef669e4b2` (*Block credential stealing from the Windows local security authority subsystem*).
- **Nonaktifkan WDigest & NTLMv1:** Pastikan `UseLogonCredential = 0` dan batasi negosiasi protokol otentikasi hanya pada Kerberos AES dan NTLMv2.
- **Audit Driver Pihak Ketiga:** Verifikasi seluruh sertifikat driver kernel yang terpasang menggunakan WHQL (Windows Hardware Quality Labs) untuk meminimalkan risiko eksploitasi kernel-to-user bypass.

## Referensi Tools
- **Audit & Diagnostik:** `Win32_DeviceGuard` CIM Class, `msinfo32.exe` (System Information - Device Guard Virtualization based security), `Process Explorer`.
- **Monitoring Telemetri:** `Sysmon` (Event ID 10), `Microsoft-Windows-CodeIntegrity` Log, `Security Event Log` (Event ID 4673 - Privileged Service Called).
- **Pengujian Keamanan Resmi:** Microsoft Defender for Endpoint Assessment Tools.
