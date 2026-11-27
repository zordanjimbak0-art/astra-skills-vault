---
name: windows-sandbox-isolation
description: "Konfigurasi Windows Sandbox (.wsb) untuk eksekusi aman file."
---

# Windows Sandbox Isolation

Skill ini memberikan instruksi mendalam untuk memanfaatkan Windows Sandbox sebagai lingkungan terisolasi (disposable virtual environment) guna pengujian aplikasi yang belum terverifikasi, analisis artefak malware ringan, serta browsing aman dengan konfigurasi file XML `.wsb`.

## Deskripsi
Windows Sandbox adalah lingkungan desktop ringan dan terisolasi yang dibangun di atas teknologi Hyper-V. Setiap kali Windows Sandbox ditutup, seluruh file, registry, dan state di dalamnya akan dihapus secara permanen. Konfigurasi deklaratif berbasis format `.wsb` memungkinkan kustomisasi kontrol jaringan (vSwitch), pemetaan folder (mapped folders dengan izin read-only atau read-write), vGPU acceleration, dan script logon otomatis (`LogonCommand`).

## Kapan Menggunakan
- Menjalankan file installer `.exe` / `.msi` yang tidak terpercaya atau mencurigakan.
- Menguji script otomatisasi (PowerShell, Batch, Python) yang berpotensi merusak konfigurasi sistem utama.
- Melakukan triase dan analisis awal terhadap payload malware dalam lingkungan terisolasi tanpa risiko infeksi persistent.
- Melakukan web browsing berisiko tinggi (kunjungan ke domain phishing/suspicious) dengan jaringan terbatas.
- Menguji kompatibilitas software baru tanpa mengotori registry host OS utama.

## Prosedur

### 1. Verifikasi Prasyarat & Mengaktifkan Windows Sandbox
Pastikan virtualisasi CPU aktif di BIOS/UEFI dan aktifkan fitur Windows Sandbox via PowerShell Administrator:
```powershell
# Cek apakah virtualisasi aktif
(Get-CimInstance Win32_Processor).VirtualizationFirmwareEnabled

# Aktifkan fitur Windows Sandbox
Enable-WindowsOptionalFeature -FeatureName "Containers-DisposableClientVM" -All -Online -NoRestart
```

### 2. Membuat Konfigurasi Sandbox untuk Analisis Malware (Isolated/Airgapped)
Buat file `malware-analysis.wsb` tanpa akses jaringan dan folder mapping read-only:
```xml
<Configuration>
  <Networking>Disable</Networking>
  <VGpu>Disable</VGpu>
  <MemoryInMB>4096</MemoryInMB>
  <MappedFolders>
    <MappedFolder>
      <HostFolder>C:\SandboxShares\Samples</HostFolder>
      <SandboxFolder>C:\Samples</SandboxFolder>
      <ReadOnly>true</ReadOnly>
    </MappedFolder>
  </MappedFolders>
  <LogonCommand>
    <Command>cmd.exe /c start explorer.exe C:\Samples</Command>
  </LogonCommand>
</Configuration>
```

### 3. Konfigurasi Sandbox untuk Pengujian Aplikasi Otomatis
Buat file `test-runner.wsb` yang otomatis mengunduh atau mengeksekusi script bootstrapping:
```xml
<Configuration>
  <Networking>Default</Networking>
  <VGpu>Enable</VGpu>
  <MemoryInMB>8192</MemoryInMB>
  <MappedFolders>
    <MappedFolder>
      <HostFolder>C:\SandboxShares\Scripts</HostFolder>
      <SandboxFolder>C:\Scripts</SandboxFolder>
      <ReadOnly>true</ReadOnly>
    </MappedFolder>
  </MappedFolders>
  <LogonCommand>
    <Command>powershell.exe -ExecutionPolicy Bypass -File C:\Scripts\bootstrap.ps1</Command>
  </LogonCommand>
</Configuration>
```

### 4. Menjalankan dan Mengotomasi Windows Sandbox via CLI
```powershell
# Menjalankan sandbox dengan konfigurasi WSB tertentu
Start-Process "C:\SandboxShares\malware-analysis.wsb"

# Menghentikan paksa Windows Sandbox (jika proses hung)
Stop-Process -Name "WindowsSandboxClient" -Force
```

## Best Practices
1. **Gunakan Read-Only pada Mapped Folders:** Jangan pernah memberikan izin `<ReadOnly>false</ReadOnly>` pada folder host saat menganalisis malware, agar file berbahaya tidak dapat mengenkripsi atau menginfeksi host.
2. **Matikan Networking untuk Sampel Berbahaya:** Selalu tetapkan `<Networking>Disable</Networking>` untuk mencegah malware menyebarkan command-and-control (C2) callback atau pivoting ke LAN lokal.
3. **Alokasikan Memori yang Proporsional:** Berikan alokasi `<MemoryInMB>` minimal 4096 MB untuk menghindari thrashing dan memory starvation pada guest OS.
4. **LogonCommand yang Efisien:** Gunakan script non-interaktif dalam `LogonCommand` dan arahkan log ke folder mapping jika memerlukan persistensi data output analitik.
5. **Waspadai Sandbox Escape:** Meskipun Sandbox terisolasi kuat oleh Hyper-V, hindari menjalankan exploit kernel ring-0 yang diketahui menargetkan vmswitch/hypervisor.

## Referensi Tools
- **File Format:** XML `.wsb` (Windows Sandbox Configuration File)
- **Eksekutabel Utama:** `WindowsSandbox.exe`, `WindowsSandboxClient.exe`
- **PowerShell Modules:** `Enable-WindowsOptionalFeature`, `Get-WindowsOptionalFeature`
- **Triage Tools Portable:** Process Hacker Portable, Sysinternals Suite (Procmon, Autoruns) yang dipetakan via mapped folder.
