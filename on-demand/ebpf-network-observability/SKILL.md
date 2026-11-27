---
name: ebpf-network-observability
description: "Observabilitas kernel Linux eBPF, XDP packet filtering, dan tracepoint profiling."
---

# Observabilitas Jaringan & Filtering Kernel Linux Berbasis eBPF / XDP

Modul keahlian tingkat lanjut ini membekali agen AI ASTRA dan Komandan DAFFA dengan penguasaan teknologi **Extended Berkeley Packet Filter (eBPF)** dan **eXpress Data Path (XDP)** pada kernel Linux untuk observabilitas jaringan performa tinggi, filtering paket berkecepatan kawat (*line-rate packet filtering*), dan profiling latensi TCP.

## Deskripsi
eBPF adalah teknologi revolusioner pada kernel Linux yang memungkinkan eksekusi kode biner mini secara aman dan sandboxed langsung di ruang kernel tanpa perlu memodifikasi kode sumber kernel atau memuat modul kernel tradisional. Sebelum dieksekusi, bytecode eBPF divalidasi oleh *Kernel Verifier* untuk menjamin keamanan memori (mencegah loop tak terhingga, dereferensi pointer null, atau memory leak), kemudian dikompilasi ke instruksi native mesin melalui *Just-In-Time (JIT) Compiler*.

Pada domain jaringan, **XDP (eXpress Data Path)** menyediakan hook eBPF pada lapisan terendah dari stack jaringan Linux—langsung di dalam driver kartu jaringan (NIC) sebelum alokasi struktur kernel `sk_buff` dilakukan. Hal ini memungkinkan pemrosesan jutaan paket per detik (*10M+ packets per second*) dengan CPU overhead mendekati nol untuk mitigasi DDoS, load balancing, dan audit keamanan real-time.

## Kapan Menggunakan
- **Mitigasi Serangan DDoS L3/L4 Real-Time:** Menjatuhkan (*drop*) paket banjir SYN, UDP, atau ICMP langsung di level driver NIC (`XDP_DROP`).
- **Observabilitas Jaringan Mikro-Layanan Tanpa Intrusi:** Menangkap metrik latensi TCP, error socket, dan status koneksi tanpa memodifikasi kode aplikasi atau menambahkan sidecar proxy yang berat.
- **Profiling Kinerja Stack Kernel:** Melacak siklus hidup socket jaringan menggunakan tracepoint kernel `inet_sock_set_state`.
- **Firewalling Berperforma Tinggi:** Menggantikan aturan iptables/nftables ribuan baris dengan lookup hash map eBPF berkecepatan konstan O(1).

## Prosedur

### 1. Arsitektur Hook eBPF & Alur Eksekusi
```text
[NIC Hardware]
       |
       v
[XDP Hook (Driver / Generic)]  <--- (Eksekusi eBPF: XDP_DROP / XDP_PASS / XDP_TX)
       |
  (sk_buff dialokasikan jika lolos)
       |
       v
[Traffic Control (tc)]
       |
       v
[Linux TCP/IP Stack]          <--- (Tracepoint: inet_sock_set_state, sock:sock_set_mark)
       |
       v
[User-Space Sockets]
```

### 2. Implementasi Program XDP Packet Filter dalam Bahasa C Kernel
Berikut adalah kode sumber C eBPF kernel yang memvalidasi header Ethernet dan IP, serta memblokir alamat IP yang tercantum dalam hash map blacklist:

```c
// File: xdp_filter.bpf.c
#include <linux/bpf.h>
#include <linux/if_ether.h>
#include <linux/ip.h>
#include <linux/in.h>
#include <bpf/bpf_helpers.h>
#include <bpf/bpf_endian.h>

// Definisi eBPF Hash Map untuk menyimpan IP blacklist (IPv4)
struct {
    __uint(type, BPF_MAP_TYPE_HASH);
    __uint(max_entries, 10000);
    __type(key, __u32);   // Alamat IP tujuan/sumber (network byte order)
    __type(value, __u64); // Counter jumlah paket yang diblokir
} blacklist_map SEC(".maps");

SEC("xdp")
int filter_incoming_packets(struct xdp_md *ctx) {
    void *data_end = (void *)(long)ctx->data_end;
    void *data = (void *)(long)ctx->data;

    // 1. Validasi batas memori Ethernet Header (Wajib untuk lolos verifier)
    struct ethhdr *eth = data;
    if ((void *)(eth + 1) > data_end) {
        return XDP_PASS;
    }

    // Hanya proses paket IPv4 (0x0800)
    if (eth->h_proto != bpf_htons(ETH_P_IP)) {
        return XDP_PASS;
    }

    // 2. Validasi batas memori IP Header
    struct iphdr *ip = (void *)(eth + 1);
    if ((void *)(ip + 1) > data_end) {
        return XDP_PASS;
    }

    __u32 src_ip = ip->saddr;

    // 3. Lookup ke dalam BPF Map
    __u64 *drop_count = bpf_map_lookup_elem(&blacklist_map, &src_ip);
    if (drop_count) {
        // Tambah counter paket terblokir
        __sync_fetch_and_add(drop_count, 1);
        // Jatuhkan paket secara instan di level driver NIC
        return XDP_DROP;
    }

    return XDP_PASS;
}

char _license[] SEC("license") = "GPL";
```

### 3. Kompilasi Bytecode & Loading XDP ke Interface Jaringan
- **Kompilasi BPF C ke Bytecode ELF dengan Clang:**
  ```bash
  clang -g -O2 -target bpf -c xdp_filter.bpf.c -o xdp_filter.o
  ```
- **Pasang Program XDP ke Interface Jaringan (misal: `eth0`):**
  ```bash
  # Mode xdpgeneric (berjalan di semua NIC) atau xdpdrv (native driver performance)
  sudo ip link set dev eth0 xdpgeneric obj xdp_filter.o sec xdp

  # Verifikasi apakah program aktif
  ip link show dev eth0
  ```
- **Melepas Program XDP dari Interface:**
  ```bash
  sudo ip link set dev eth0 xdpgeneric off
  ```

### 4. Manajemen eBPF Map Menggunakan `bpftool`
- **Melihat Program eBPF yang Sedang Berjalan:**
  ```bash
  sudo bpftool prog list
  ```
- **Menambahkan Alamat IP ke Blacklist Map secara Dinamis:**
  ```bash
  # Misal memblokir IP 192.168.1.100 (Hex: 0x6401A8C0) dengan inisial counter 0
  sudo bpftool map update name blacklist_map key hex c0 a8 01 64 value hex 00 00 00 00 00 00 00 00
  ```
- **Melihat Statistik Paket Terblokir:**
  ```bash
  sudo bpftool map dump name blacklist_map
  ```

### 5. Observabilitas Transisi State Socket TCP dengan Tracepoint
Gunakan tracepoint kernel `tracepoint/sock/inet_sock_set_state` untuk mengukur durasi siklus hidup koneksi TCP:
```c
// File: tcp_trace.bpf.c
#include <linux/bpf.h>
#include <bpf/bpf_helpers.h>

struct trace_event_raw_inet_sock_set_state {
    __u64 unused;
    const void *skaddr;
    int oldstate;
    int newstate;
    __u16 sport;
    __u16 dport;
    __u8 family;
};

SEC("tracepoint/sock/inet_sock_set_state")
int trace_tcp_state_change(struct trace_event_raw_inet_sock_set_state *ctx) {
    // TCP_ESTABLISHED = 1, TCP_CLOSE = 7
    if (ctx->newstate == 1) {
        bpf_printk("[TCP CONNECT] Port Asal: %d -> Port Tujuan: %d\n", ctx->sport, ctx->dport);
    } else if (ctx->newstate == 7) {
        bpf_printk("[TCP CLOSED] Port Asal: %d -> Port Tujuan: %d\n", ctx->sport, ctx->dport);
    }
    return 0;
}

char _license[] SEC("license") = "GPL";
```
Pantau output trace melalui buffer debug kernel:
```bash
sudo cat /sys/kernel/debug/tracing/trace_pipe
```

## Best Practices
- **Wajib Lakukan Pengecekan Batas Pointer (Bounds Checking):** eBPF Verifier akan menolak memuat program jika ada potensi pembacaan pointer di luar `ctx->data_end`.
- **Pilih Hook yang Sesuai Kebutuhan:** Gunakan XDP jika butuh performa drop/filter tercepat. Gunakan TC (Traffic Control) jika membutuhkan modifikasi paket egress atau skenario pembentukan trafik (*traffic shaping*).
- **Gunakan BPF Ring Buffer untuk Telemetri:** Gantikan `BPF_MAP_TYPE_PERF_EVENT_ARRAY` yang lama dengan `BPF_MAP_TYPE_RINGBUF` pada kernel modern (>= 5.8) untuk transfer data yang lebih efisien dan bebas memory lock.
- **Pinning Maps untuk Persistensi:** Gunakan bpftool untuk me-pin map ke BPF virtual filesystem (`/sys/fs/bpf/my_map`) agar data state tetap tersimpan saat program user-space restart.

## Referensi Tools
- **Toolchain & Compiler:** `clang`, `llvm`, `libbpf`, `bpftool`.
- **Pengembangan Tingkat Lanjut:** `Cilium` (jaringan & keamanan K8s), `BCC` (BPF Compiler Collection), `bpftrace`.
- **Debugging & Profiling:** `trace-cmd`, `perf`, `syscount`.
