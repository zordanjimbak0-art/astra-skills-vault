---
name: wireguard-kernel-mesh
description: "Jaringan mesh VPN WireGuard kernel, crypto-key routing, dan tunnel keepalive."
---

# Jaringan Mesh VPN WireGuard Kernel & Crypto-Key Routing

Modul keahlian tingkat lanjut ini membekali agen AI ASTRA dan Komandan DAFFA dengan metodologi arsitektur dan konfigurasi jaringan **WireGuard VPN** di ruang kernel (*kernel-space*), konsep **Crypto-Key Routing**, orkestrasi topologi **Full-Mesh**, serta pemeliharaan tunnel dengan **PersistentKeepalive**.

## Deskripsi
WireGuard adalah protokol VPN komunikasi terenkripsi generasi baru yang beroperasi langsung di dalam kernel Linux (`wireguard.ko`) dan kernel Windows (`WireGuard-NT`). Dibandingkan IPSec dan OpenVPN yang memiliki jutaan baris kode kompleks, WireGuard hanya memiliki sekitar 4.000 baris kode kernel yang ramping dan mudah diaudit.

Karakteristik fundamental WireGuard berpusat pada:
1. **Crypto-Key Routing:** Setiap peer publik diidentifikasi langsung oleh kunci publik Curve25519 miliknya. WireGuard memetakan pasangan kunci publik tersebut dengan daftar alamat IP yang diizinkan (`AllowedIPs`). Ketika paket keluar dikirim ke IP tertentu, WireGuard mencari peer yang memiliki IP tersebut di daftar `AllowedIPs`-nya, mengenkripsi dengan kunci simetris hasil pertukaran Diffie-Hellman, dan membungkusnya ke dalam paket UDP.
2. **Stateless & Silent Operation:** WireGuard tidak merespons paket UDP yang tidak memiliki signature kriptografi yang valid, membuatnya tidak dapat dipindai oleh port scanner (`nmap` menganggap port closed/filtered).
3. **Throughput Gigabit & Latensi Minimal:** Karena berjalan di ruang kernel tanpa perpindahan konteks buffer bolak-balik antara kernel dan user-mode, WireGuard mampu mencapai saturasi bandwidth 10 Gbps+ dengan efisiensi daya CPU yang sangat tinggi.

## Kapan Menggunakan
- **Interkoneksi Multi-Cloud / Hybrid-Cloud Mesh:** Menghubungkan VPS di AWS, GCP, Azure, dan on-premise server ke dalam satu subnet privat datar.
- **Underlay Jaringan Kubernetes Terdistribusi:** Mengamankan komunikasi *pod-to-pod* dan *node-to-node* antar cluster geografis.
- **Akses Jarak Jauh Aman (Remote Access Infrastructure):** Menghubungkan workstation administrator ke server produksi tanpa mengekspos port manajemen (SSH, RDP) ke internet publik.
- **Bypass Pembatasan Jaringan & NAT Traversal:** Menghubungkan node yang berada di balik Symmetric NAT menggunakan tunnel persistent keepalive.

## Prosedur

### 1. Pembuatan Kunci Kriptografi & Interface Kernel
Jalankan perintah berikut pada setiap node untuk menghasilkan pasangan kunci Curve25519:
```bash
# Set umask agar kunci privat hanya bisa dibaca oleh root
umask 077
wg genkey | tee privatekey | wg pubkey > publickey

# Menampilkan kunci yang dihasilkan
echo "Private Key: $(cat privatekey)"
echo "Public Key: $(cat publickey)"
```

### 2. Konfigurasi Topologi Full-Mesh Multi-Node (`wg0.conf`)
Misalkan kita memiliki 3 node dalam subnet privat mesh `10.100.0.0/24`:
- **Node-A (Gateway/Coordinator):** Public IP `203.0.113.10`, Mesh IP `10.100.0.1`
- **Node-B (Worker-1):** Mesh IP `10.100.0.2`
- **Node-C (Worker-2):** Mesh IP `10.100.0.3`

**File Konfigurasi Node-A (`/etc/wireguard/wg0.conf`):**
```ini
[Interface]
Address = 10.100.0.1/24
ListenPort = 51820
PrivateKey = <Private_Key_Node_A>

# Forwarding dan NAT Masquerade untuk trafik egress
PostUp = iptables -A FORWARD -i %i -j ACCEPT; iptables -A FORWARD -o %i -j ACCEPT; iptables -t nat -A POSTROUTING -o eth0 -j MASQUERADE
PostDown = iptables -D FORWARD -i %i -j ACCEPT; iptables -D FORWARD -o %i -j ACCEPT; iptables -t nat -D POSTROUTING -o eth0 -j MASQUERADE

# Peer: Node-B
[Peer]
PublicKey = <Public_Key_Node_B>
AllowedIPs = 10.100.0.2/32

# Peer: Node-C
[Peer]
PublicKey = <Public_Key_Node_C>
AllowedIPs = 10.100.0.3/32
```

**File Konfigurasi Node-B (`/etc/wireguard/wg0.conf`):**
```ini
[Interface]
Address = 10.100.0.2/24
ListenPort = 51820
PrivateKey = <Private_Key_Node_B>

# Peer: Node-A
[Peer]
PublicKey = <Public_Key_Node_A>
Endpoint = 203.0.113.10:51820
AllowedIPs = 10.100.0.0/24
# Mengirim paket keepalive setiap 25 detik untuk menjaga state NAT firewall tetap terbuka
PersistentKeepalive = 25
```

### 3. Pengaktifan Kernel IP Forwarding & Service Systemd
Aktifkan routing paket di level kernel Linux:
```bash
# Aktifkan packet forwarding di sysctl
echo "net.ipv4.ip_forward = 1" | sudo tee -a /etc/sysctl.d/99-wireguard.conf
echo "net.ipv6.conf.all.forwarding = 1" | sudo tee -a /etc/sysctl.d/99-wireguard.conf
sudo sysctl --system

# Menyalakan interface WireGuard menggunakan wg-quick
sudo wg-quick up wg0

# Daftarkan agar berjalan otomatis saat booting sistem
sudo systemctl enable wg-quick@wg0
```

### 4. Telemetri Status Tunnel Real-Time
- **Periksa Status Handshake & Bandwidth Transfer:**
  ```bash
  sudo wg show
  ```
  *Contoh Output:*
  ```text
  interface: wg0
    public key: YF0x...A=
    private key: (hidden)
    listening port: 51820

  peer: jK8L...Z=
    endpoint: 198.51.100.5:51820
    allowed ips: 10.100.0.2/32
    latest handshake: 14 seconds ago
    transfer: 1.25 MiB received, 4.88 MiB sent
    persistent keepalive: every 25 seconds
  ```

### 5. Skrip Otomasi Pemantauan Tunnel & Failover (Bash)
Berikut adalah watchdog script untuk merestart interface jika handshake terputus lebih dari 3 menit:

```bash
#!/usr/bin/env bash
# WireGuard Tunnel Heartbeat Watchdog

PEER_PUBKEY="<Public_Key_Target_Peer>"
MAX_INACTIVE_SEC=180
CURRENT_TIME=$(date +%s)

LAST_HANDSHAKE=$(wg show wg0 latest-handshakes | grep "$PEER_PUBKEY" | awk '{print $2}')

if [ -z "$LAST_HANDSHAKE" ] || [ "$LAST_HANDSHAKE" -eq 0 ]; then
    echo "[ALERT] Belum ada handshake tercatat untuk peer: $PEER_PUBKEY. Merestart interface..."
    systemctl restart wg-quick@wg0
    exit 1
fi

DELTA=$(( CURRENT_TIME - LAST_HANDSHAKE ))

if [ $DELTA -gt $MAX_INACTIVE_SEC ]; then
    echo "[WARNING] Tunnel hang! Handshake terakhir terjadi $DELTA detik yang lalu. Memulai reset..."
    systemctl restart wg-quick@wg0
else
    echo "[OK] Tunnel sehat. Handshake terakhir: $DELTA detik yang lalu."
fi
```

## Best Practices
- **Konfigurasi Nilai MTU yang Tepat:** MTU default Ethernet adalah 1500 byte. WireGuard menambahkan header IPv4 (20 byte) + UDP (8 byte) + WireGuard (32 byte) = 60 byte overhead. Tetapkan `MTU = 1420` (atau `1280` pada jaringan seluler/IPv6) untuk mencegah fragmentasi paket IP.
- **Terapkan PersistentKeepalive pada Klien NAT:** Perangkat di belakang router rumah/kantor wajib mengaktifkan `PersistentKeepalive = 25` agar firewall tidak menghapus tabel state UDP NAT.
- **Rotasi Kunci Secara Berkala:** Meskipun ChaCha20-Poly1305 sangat kuat, lakukan rotasi keypair secara teratur pada server produksi untuk membatasi dampak jika private key terekspos.
- **Gunakan Pre-Shared Key (PSK) untuk Ketahanan Pasca-Kuantum:** Tambahkan opsi `PresharedKey` di blok `[Peer]` untuk menambahkan enkripsi simetris 256-bit di atas Curve25519 sebagai mitigasi ancaman komputer kuantum di masa depan.

## Referensi Tools
- **Core CLI:** `wg`, `wg-quick`, `wireguard-tools`.
- **Driver Kernel:** Linux in-tree `wireguard`, Windows kernel driver `WireGuard-NT`.
- **Orkestrator Mesh Otomatis:** `Tailscale` (berbasis WireGuard), `Netmaker`, `Innernet`, `Headscale` (open-source coordination server).
