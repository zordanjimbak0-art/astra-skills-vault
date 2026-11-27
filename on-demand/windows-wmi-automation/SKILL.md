---
name: windows-wmi-automation
description: "Automasi sistem Windows via WMI/CIM queries."
---

# Windows WMI & CIM Automation

Skill ini menyediakan panduan operasional teknis untuk mengelola, mengaudit, dan mengotomasi sistem operasi Windows menggunakan Windows Management Instrumentation (WMI) dan Common Information Model (CIM). Memungkinkan inspeksi perangkat keras, telemetri sistem secara real-time, manajemen proses jarak jauh, dan langganan event berbasis WMI.

## Deskripsi
Windows Management Instrumentation (WMI) adalah implementasi Microsoft atas Web-Based Enterprise Management (WBEM) dan CIM standard. Melalui protokol CIM/WMI, agen dapat mengeksekusi inspeksi hardware, pemantauan status service, auditing konfigurasi keamanan, dan remote command execution pada infrastruktur Windows lokal maupun domain Active Directory.

## Kapan Menggunakan
- Mengumpulkan inventori hardware mendalam (CPU, RAM, Motherboard, Disk SMART, BIOS).
- Mengaudit aplikasi terpasang, hotfix OS, driver hardware, serta service yang berjalan.
- Mengotomasi tindakan sistem saat event tertentu terjadi (WMI Event Filters & Consumers).
- Mengelola komputer remote tanpa memerlukan remote desktop GUI via WinRM/DCOM.
- Investigasi forensik proses anomali, network connection, atau eksekusi perintah mencurigakan.

## Prosedur

### 1. Eksekusi Query CIM Dasar (PowerShell Modern)
Selalu prioritaskan cmdlet `Get-CimInstance` dibanding `Get-WmiObject` yang sudah deprecated:
```powershell
# Informasi Sistem Operasi & Uptime
Get-CimInstance -ClassName Win32_OperatingSystem | Select-Object Caption, Version, LastBootUpTime, TotalVisibleMemorySize, FreePhysicalMemory

# Inventori Processor & Arsitektur
Get-CimInstance -ClassName Win32_Processor | Select-Object Name, NumberOfCores, NumberOfLogicalProcessors, MaxClockSpeed

# Status Disk & Partisi
Get-CimInstance -ClassName Win32_LogicalDisk -Filter "DriveType=3" | Select-Object DeviceID, VolumeName, Size, FreeSpace
```

### 2. Inventori Software Tanpa Efek Samping
Hindari `Win32_Product` karena memicu verifikasi paket MSI (self-repair). Gunakan registry atau CIM class alternatif:
```powershell
# Query Installed Software melalui WMI registry provider atau CIM
Get-CimInstance -ClassName Win32_InstalledStoreProgram | Select-Object Name, Version, Vendor
# Atau query hotfix/update yang terpasang
Get-CimInstance -ClassName Win32_QuickFixEngineering | Sort-Object InstalledOn -Descending
```

### 3. Remote Management Menggunakan CIM Session
Untuk administrasi remote machine secara aman menggunakan WinRM (WS-Management):
```powershell
$sessionOptions = New-CimSessionOption -Protocol Wsman
$session = New-CimSession -ComputerName "TARGET-PC" -SessionOption $sessionOptions

# Menjalankan query remote
Get-CimInstance -CimSession $session -ClassName Win32_Service -Filter "State='Running' and StartMode='Auto'"

# Hentikan session setelah selesai
Remove-CimSession -CimSession $session
```

### 4. Eksekusi Method (Process Creation & Service Management)
```powershell
# Menjalankan proses remote atau lokal via CIM
Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{CommandLine = "calc.exe"}

# Mengubah status service
$service = Get-CimInstance -ClassName Win32_Service -Filter "Name='Spooler'"
Invoke-CimMethod -InputObject $service -MethodName StopService
```

### 5. Konfigurasi WMI Permanent Event Subscription
Digunakan untuk automasi berbasis event (misalnya peringatan saat disk penuh atau USB terpasang):
```powershell
# Buat Event Filter (Deteksi instance creation pada USB drive)
$filterArgs = @{
    Name = 'USBInsertFilter'
    EventNamespace = 'root\cimv2'
    QueryLanguage = 'WQL'
    Query = "SELECT * FROM __InstanceCreationEvent WITHIN 2 WHERE TargetInstance ISA 'Win32_LogicalDisk' AND TargetInstance.DriveType = 2"
}
$filter = Set-CimInstance -ClassName __EventFilter -Namespace 'root\subscription' -Arguments $filterArgs
```

## Best Practices
1. **Gunakan CIM, Bukan WMI Lama:** Gunakan cmdlet `*-Cim*` (berbasis WS-Man, port 5985/5986) daripada `*-Wmi*` (berbasis DCOM/RPC port 135) untuk keandalan firewall dan performa lebih cepat.
2. **Hindari Query `Win32_Product`:** Gunakan registri `Uninstall` keys atau query package manager untuk menghindari event ID 1035 dan pelambatan I/O.
3. **Optimasi WQL Filter:** Selalu gunakan parameter `-Filter` untuk membatasi data di sisi server daripada melakukan piping ke `Where-Object`.
4. **Keamanan Remote:** Pastikan WinRM dikonfigurasi dengan enkripsi TLS atau di dalam trust boundary yang terautentikasi Kerberos.
5. **Pembersihan Resource:** Selalu tutup dan bersihkan CIM session (`Remove-CimSession`) untuk mencegah memory leak pada target host.

## Referensi Tools
- **PowerShell Cmdlets:** `Get-CimInstance`, `Set-CimInstance`, `Invoke-CimMethod`, `New-CimSession`
- **Utility Bawaan:** `wbemtest.exe` (WMI Tester GUI), `wmic.exe` (Legacy CLI), `winrm.cmd`
- **WMI Explorer:** Alat open-source GUI untuk eksplorasi namespace dan properti kelas WMI.
