---
name: qemu-kvm-emulation
description: "Emulasi arsitektur multi-platform QEMU/KVM (ARM, MIPS, RISC-V)."
---

# QEMU & KVM Multi-Platform Emulation

Skill ini memuat panduan komprehensif untuk menjalankan emulasi arsitektur CPU silang (cross-architecture), virtualisasi performa tinggi berbasis Kernel-based Virtual Machine (KVM), manipulasi image disk (`qcow2`, `raw`), serta tuning akselerasi hardware VirtIO.

## Deskripsi
QEMU (Quick EMUlator) adalah emulator dan virtualizer open-source serbaguna. Dalam mode emulasi sistem penuh (full system emulation), QEMU mampu menjalankan sistem operasi yang dirancang untuk arsitektur target (seperti ARM Cortex, MIPS, RISC-V) pada prosesor x86_64 host. Jika berjalan di atas Linux host dengan arsitektur yang sama, QEMU memanfaatkan akselerasi kernel KVM untuk performa near-native.

## Kapan Menggunakan
- Menganalisis firmware IoT berbasis arsitektur MIPS atau ARM (reverse engineering router/kamera).
- Menguji software dan sistem operasi pada arsitektur emerging seperti RISC-V (RV64GC).
- Melakukan cross-platform binary testing menggunakan user-mode emulation (`qemu-arm-static`).
- Melakukan low-level kernel debugging dengan remote GDB stub (`-gdb tcp::1234 -S`).
- Mengonversi dan memodifikasi image disk virtual antar hypervisor (VMDK, VHDX, QCOW2, RAW).

## Prosedur

### 1. Manajemen Disk Image Menggunakan `qemu-img`
```bash
# Membuat disk image QCOW2 dengan kompresi dan snapshot capability
qemu-img create -f qcow2 -o preallocation=metadata lab-disk.qcow2 30G

# Memeriksa integritas dan struktur layer disk
qemu-img info lab-disk.qcow2

# Membuat differencing disk (overlay snapshot) di atas base image
qemu-img create -f qcow2 -b base-os.qcow2 -F qcow2 test-overlay.qcow2

# Konversi format VHDX atau VMDK ke QCOW2
qemu-img convert -p -f vhdx -O qcow2 source.vhdx converted-target.qcow2
```

### 2. Emulasi Arsitektur aarch64 (ARM64)
Menjalankan OS 64-bit ARM dengan UEFI firmware EDK2:
```bash
qemu-system-aarch64 \
  -M virt -cpu cortex-a57 -smp 4 -m 4096 \
  -bios /usr/share/qemu-efi-aarch64/QEMU_EFI.fd \
  -drive file=arm64-disk.qcow2,if=none,id=hd0,format=qcow2 \
  -device virtio-blk-pci,drive=hd0 \
  -netdev user,id=net0,hostfwd=tcp::2222-:22 \
  -device virtio-net-pci,netdev=net0 \
  -nographic
```

### 3. Emulasi Arsitektur RISC-V 64-bit (RV64)
```bash
qemu-system-riscv64 \
  -M virt -m 2048 -smp 2 \
  -kernel /usr/lib/riscv64-linux-gnu/opensbi/generic/fw_jump.elf \
  -device virtio-net-device,netdev=net0 \
  -netdev user,id=net0,hostfwd=tcp::2223-:22 \
  -drive file=riscv64-debian.img,format=raw,id=hd0 \
  -device virtio-blk-device,drive=hd0 \
  -append "root=/dev/vda1 rw console=ttyS0" \
  -nographic
```

### 4. Tuning Virtualisasi Performa Tinggi x86_64 dengan KVM & VirtIO
Jika dijalankan pada host Linux yang mendukung KVM:
```bash
qemu-system-x86_64 \
  -enable-kvm -cpu host -smp 4 -m 8192 \
  -drive file=server.qcow2,if=none,id=drive0,format=qcow2,cache=none,aio=native \
  -device virtio-blk-pci,drive=drive0,bootindex=1 \
  -netdev tap,id=net0,ifname=tap0,script=no,downscript=no,vhost=on \
  -device virtio-net-pci,netdev=net0,mac=52:54:00:12:34:56 \
  -daemonize
```

### 5. Kernel Debugging Menggunakan GDB Stub
```bash
# Menjalankan VM dan menunggu GDB terhubung sebelum boot CPU
qemu-system-x86_64 -kernel bzImage -initrd initramfs.cpio.gz -append "console=ttyS0 nokaslr" -s -S -nographic

# Pada terminal terpisah (GDB Client):
# gdb vmlinux
# (gdb) target remote :1234
# (gdb) b start_kernel
# (gdb) c
```

## Best Practices
1. **Gunakan Device VirtIO:** Selalu utamakan `virtio-blk-pci` dan `virtio-net-pci` dibanding driver emulasi legacy seperti `ide-hd` atau `rtl8139` guna memangkas overhead CPU hingga 80%.
2. **Aktifkan `aio=native` dan `cache=none`:** Untuk host Linux KVM enterprise, kombinasi ini memanfaatkan Direct I/O kernel Linux untuk performa disk setara native.
3. **Pilih Mode Eksekusi yang Tepat:** Gunakan *User-mode Emulation* (`qemu-arm` / `qemu-mips`) jika hanya butuh menjalankan satu file ELF binary tanpa repot-repot mem-boot kernel dan userland lengkap.
4. **Matikan KASLR Saat Debugging:** Tambahkan parameter kernel `nokaslr` pada baris `-append` saat melakukan kernel debugging agar address symbol GDB tidak teracak.
5. **Gunakan Snapshot Differencing Disk:** Manfaatkan parameter `-b base.qcow2` saat pengujian destruktif agar file base OS tetap utuh dan pemulihan dapat dilakukan instan dengan menghapus overlay file.

## Referensi Tools
- **CLI Emulators:** `qemu-system-x86_64`, `qemu-system-aarch64`, `qemu-system-riscv64`, `qemu-system-mips`
- **User-mode Emulators:** `qemu-arm-static`, `qemu-aarch64-static`, `qemu-mips-static`
- **Disk Utilities:** `qemu-img`, `qemu-nbd` (Network Block Device mount tool)
- **Monitoring & Debugging:** GDB (`gdb-multiarch`), QEMU Monitor (via `-monitor telnet::4444,server,nowait` atau stdio).
