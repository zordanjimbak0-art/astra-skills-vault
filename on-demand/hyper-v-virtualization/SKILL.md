---
name: hyper-v-virtualization
description: "Manajemen mesin virtual Hyper-V, snapshot, nested virtualization."
---

# Hyper-V Virtualization Management

Skill ini menyediakan panduan operasional komprehensif untuk merancang, mengonfigurasi, dan mengotomasi mesin virtual (VM) pada Microsoft Hyper-V. Meliputi provisi VM berbasis PowerShell, konfigurasi Virtual Switch, Nested Virtualization (menjalankan hypervisor di dalam VM), manajemen checkpoint/snapshot, dan tuning alokasi resource.

## Deskripsi
Hyper-V adalah hypervisor tipe 1 (bare-metal) bawaan enterprise dari Microsoft. Dengan modul PowerShell `Hyper-V`, seluruh siklus hidup VM dapat diotomasi tanpa interaksi GUI: pembuatan VM Generation 2 (UEFI & Secure Boot), konfigurasi dynamic memory, pembuatan vSwitch (Internal, External, Private), eksploitasi nested virtualization untuk lab lab WSL2/Docker/KVM, dan snapshot rollback.

## Kapan Menggunakan
- Mengotomasi staging dan deployment lingkungan server virtual (Windows Server, Linux/Ubuntu/Debian).
- Mengonfigurasi Nested Virtualization untuk menjalankan Docker, WSL2, atau hypervisor lain di dalam VM Hyper-V.
- Mengatur isolasi topologi jaringan virtual menggunakan Private Switch atau NAT Internal Switch.
- Manajemen checkpoint cepat (Standard vs Production Checkpoint) sebelum update/patching OS kritis.
- Migrasi, ekspor, dan impor VM template ke host lain secara non-interaktif.

## Prosedur

### 1. Persiapan dan Pembuatan Virtual Switch (NAT/Internal)
Buat vSwitch tipe Internal dan pasangkan konfigurasi IP NAT untuk akses internet guest tanpa mengekspos guest ke LAN:
```powershell
# Buat internal virtual switch
New-VMSwitch -Name "InternalNAT" -SwitchType Internal

# Identifikasi indeks interface dan pasang default gateway IP
$ifIndex = (Get-NetAdapter "vEthernet (InternalNAT)").ifIndex
New-NetIPAddress -IPAddress 192.168.100.1 -PrefixLength 24 -InterfaceIndex $ifIndex

# Buat rule NAT untuk subnet virtual
New-NetNat -Name "HyperV-NAT" -InternalIPInterfaceAddressPrefix "192.168.100.0/24"
```

### 2. Provisi VM Generation 2 Berbasis PowerShell
```powershell
$vmName = "Lab-Ubuntu-Server"
$vhdPath = "D:\HyperV\Disks\$vmName.vhdx"

# Buat disk virtual dinamis
New-VHD -Path $vhdPath -SizeBytes 50GB -Dynamic

# Buat VM baru (Gen 2 dengan UEFI)
New-VM -Name $vmName -Generation 2 -MemoryStartupBytes 4GB -VHDPath $vhdPath -SwitchName "InternalNAT"

# Tuning CPU dan Dynamic Memory
Set-VM -Name $vmName -ProcessorCount 4 -DynamicMemory -MemoryMinimumBytes 2GB -MemoryMaximumBytes 8GB

# Hubungkan ISO Installer
Add-VMDvdDrive -VMName $vmName -Path "D:\ISOs\ubuntu-24.04-live-server-amd64.iso"
Set-VMFirmware -VMName $vmName -FirstBootDevice (Get-VMDvdDrive -VMName $vmName)
```

### 3. Mengaktifkan Nested Virtualization
Wajib dijalankan saat VM dalam kondisi mati untuk menjalankan Docker, Hyper-V, atau WSL2 di dalam guest VM:
```powershell
# VM harus dalam status OFF
Stop-VM -Name $vmName -TurnOff

# Buka ekstensi virtualisasi CPU ke guest OS
Set-VMProcessor -VMName $vmName -ExposeVirtualizationExtensions $true

# Aktifkan MAC address spoofing pada network adapter jika diperlukan
Get-VMNetworkAdapter -VMName $vmName | Set-VMNetworkAdapter -MacAddressSpoofing On
```

### 4. Manajemen Snapshot (Checkpoint) & State
```powershell
# Konfigurasi checkpoint tipe Production (VSS-based) atau Standard (memory state)
Set-VM -Name $vmName -CheckpointType Production

# Buat checkpoint baru
Checkpoint-VM -Name $vmName -SnapshotName "Pre-Kernel-Upgrade-Snapshot"

# Rollback ke checkpoint tertentu
Restore-VMCheckpoint -Name "Pre-Kernel-Upgrade-Snapshot" -VMName $vmName -Confirm:$false

# Hapus checkpoint setelah verifikasi berhasil (merging differencing disk)
Get-VMCheckpoint -VMName $vmName -Name "Pre-Kernel-Upgrade-Snapshot" | Remove-VMCheckpoint
```

## Best Practices
1. **Pilih Generation 2:** Selalu gunakan Generation 2 untuk OS modern guna mendukung UEFI, Secure Boot, VMBus SCSI controller, dan performa boot lebih cepat.
2. **Bedakan Production vs Standard Checkpoints:** Gunakan *Production Checkpoints* (memanfaatkan VSS / file system freeze) untuk server database/production. Gunakan *Standard Checkpoints* hanya jika membutuhkan capture memory/state aplikasi saat freeze.
3. **Konfigurasi Dynamic Memory dengan Benar:** Berikan buffer minimal 20% dan batas minimum yang realistis untuk mencegah guest OS mengalami out-of-memory crash.
4. **Penyimpanan di SSD/NVMe Terpisah:** Tempatkan file VHDX pada drive penyimpanan performa tinggi dengan partisi ReFS atau NTFS 64KB cluster size.
5. **Matikan VM dengan Graceful Shutdown:** Gunakan `Stop-VM -Name $vmName` (shutdown via Integration Services), hindari opsi `-TurnOff` kecuali VM mengalami crash/hung total.

## Referensi Tools
- **PowerShell Module:** `Hyper-V` (`New-VM`, `Get-VM`, `Set-VMProcessor`, `Checkpoint-VM`)
- **GUI Management:** `virtmgmt.msc` (Hyper-V Manager), `vmconnect.exe` (Virtual Machine Connection)
- **Disk Tools:** `Convert-VHD`, `Resize-VHD`, `Optimize-VHD`
- **Network Stack:** NetAdapter, NetTCPIP, NetNat cmdlets.
