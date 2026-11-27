---
name: dns-bind-server
description: "Konfigurasi authoritative DNS server BIND9, zone file management."
---

# BIND9 DNS Server & Zone Management

Skill ini memberikan panduan komprehensif dalam instalasi, arsitektur, dan pengoperasian Berkeley Internet Name Domain (BIND9) sebagai Authoritative DNS Server maupun Caching Recursive Resolver. Membahas penulisan zone file standar RFC, proteksi integritas record dengan DNSSEC, pembatasan transfer zona via TSIG, dan mitigasi serangan amplifikasi DNS.

## Deskripsi
BIND9 adalah standar de facto perangkat lunak DNS di internet. Perangkat ini bertanggung jawab mengonversi nama domain yang mudah dibaca manusia menjadi alamat IP numerik. BIND9 mendukung resolusi hierarkis terdistribusi, replikasi zona master-slave (AXFR/IXFR), otentikasi kriptografis DNSSEC untuk mencegah *DNS spoofing* dan *cache poisoning*, serta mekanisme keamanan modern seperti Response Rate Limiting (RRL) dan Split-Horizon DNS Views.

## Kapan Menggunakan
- Menyiapkan authoritative name server primer atau sekunder untuk domain internal (.lan, .corp) atau publik.
- Membangun recursive caching resolver internal guna mempercepat resolusi nama dan menyaring domain berbahaya.
- Mengonfigurasi penandatanganan kriptografis DNSSEC (KSK dan ZSK) untuk menjamin keaslian data record.
- Mengisolasi record DNS internal dari internet publik menggunakan fitur `view` (Split-Horizon DNS).
- Melakukan troubleshooting mendalam kegagalan resolusi, SOA serial mismatch, atau delegasi zona.

## Prosedur

### 1. Konfigurasi Global Options & Keamanan (`named.conf.options`)
```bind
options {
    directory "/var/cache/bind";

    // Proteksi: Hanya izinkan subnet internal melakukan query rekursif
    recursion yes;
    allow-recursion { 127.0.0.1; 192.168.1.0/24; 10.0.0.0/8; };
    allow-query { any; };

    // Mencegah eksfiltrasi data zona tanpa otorisasi
    allow-transfer { none; };

    // Validasi kriptografis DNSSEC
    dnssec-validation auto;

    // Response Rate Limiting (Mitigasi DDoS DNS Amplification)
    rate-limit {
        responses-per-second 10;
        window 5;
    };

    listen-on port 53 { any; };
    listen-on-v6 { any; };
};
```

### 2. Deklarasi Zona Lokal (`named.conf.local`)
```bind
// Zona forward untuk domain lokal
zone "corp.internal" {
    type master;
    file "/etc/bind/zones/db.corp.internal";
    allow-transfer { 192.168.1.15; }; // IP secondary DNS
    also-notify { 192.168.1.15; };
};

// Zona reverse untuk subnet 192.168.1.0/24
zone "1.168.192.in-addr.arpa" {
    type master;
    file "/etc/bind/zones/db.192.168.1";
    allow-transfer { 192.168.1.15; };
};
```

### 3. Pembuatan Authoritative Zone File (`db.corp.internal`)
```bind
$TTL    86400
@       IN      SOA     ns1.corp.internal. admin.corp.internal. (
                              2026091301 ; Serial YYYYMMDDNN
                                   3600 ; Refresh (1 jam)
                                   1800 ; Retry (30 menit)
                                 604800 ; Expire (1 minggu)
                                  86400 ; Negative Cache TTL (1 hari)
)

; Name Servers
@       IN      NS      ns1.corp.internal.
@       IN      NS      ns2.corp.internal.

; Mail Exchanger
@       IN      MX      10 mail.corp.internal.

; A Records
ns1     IN      A       192.168.1.10
ns2     IN      A       192.168.1.15
mail    IN      A       192.168.1.20
app     IN      A       192.168.1.30

; CNAME Record
www     IN      CNAME   app.corp.internal.

; Security TXT Records (SPF & DMARC)
@       IN      TXT     "v=spf1 mx ip4:192.168.1.20 -all"
_dmarc  IN      TXT     "v=DMARC1; p=reject; rua=mailto:dmarc@corp.internal"
```

### 4. Validasi Sintaks dan Pengelolaan Service BIND9
Sebelum memuat ulang daemon, wajib periksa kebenaran sintaks konfigurasi:
```bash
# Validasi file konfigurasi utama
named-checkconf

# Validasi sintaks zone file
named-checkzone corp.internal /etc/bind/zones/db.corp.internal

# Reload zona tanpa menghentikan service
rndc reload corp.internal

# Periksa status operasional named
rndc status
```

### 5. Mengaktifkan DNSSEC Otomatis (BIND 9.16+)
Tambahkan blok `dnssec-policy` modern di `named.conf`:
```bind
dnssec-policy "standard" {
    keys {
        ksk key-directory lifetime unlimited algorithm ecdsa256;
        zsk key-directory lifetime 60d algorithm ecdsa256;
    };
};

zone "corp.internal" {
    type master;
    file "/etc/bind/zones/db.corp.internal";
    dnssec-policy standard;
    inline-signing yes;
};
```

## Best Practices
1. **Pisahkan Resolver dan Authoritative:** Jangan pernah membuka resolver publik (*Open Resolver*) ke internet karena akan disalahgunakan untuk serangan DNS Amplification DDoS.
2. **Perbarui Serial Number:** Setiap kali mengedit zone file, tingkatkan nomor serial SOA (format `YYYYMMDDNN`) agar slave server mendeteksi perubahan zona.
3. **Gunakan TSIG Key untuk Replikasi Zona:** Amankan komunikasi AXFR/IXFR antar master dan slave server menggunakan kunci kriptografi simetris TSIG (`tsig-keygen`).
4. **Validasi Sebelum Reload:** Selalu jalankan `named-checkconf` dan `named-checkzone` sebelum mengeksekusi `rndc reload` atau me-restart daemon untuk menghindari downtime.
5. **Gunakan Algoritma Kriptografi Modern untuk DNSSEC:** Gunakan algoritma ECDSA P-256 (`ecdsa256`) atau Ed25519 dibanding RSA/SHA1 untuk ukuran tanda tangan lebih ringkas dan keamanan lebih tinggi.

## Referensi Tools
- **BIND9 Binaries:** `named`, `rndc` (Remote Name Daemon Control), `named-checkconf`, `named-checkzone`
- **DNSSEC Utilities:** `dnssec-signzone`, `dnssec-keygen`, `delv` (Domain Exception List Validator)
- **Investigasi & Query DNS:** `dig` (`dig +trace`, `dig +dnssec`), `nslookup`, `host`.
