---
name: snmp-network-monitoring
description: "Pemantauan jaringan SNMP v2c/v3, MIB browsing, trap receiver."
---

# SNMP Network Telemetry & Infrastructure Monitoring

Skill ini memuat instruksi komprehensif mengenai penerapan Simple Network Management Protocol (SNMP) untuk pemantauan perangkat jaringan (router, switch, server, firewall, PDU). Membahas arsitektur OID/MIB, konfigurasi SNMPv3 aman (*authPriv*), penanganan asinkron SNMP Trap, serta integrasi dengan Zabbix, Nagios, dan Prometheus.

## Deskripsi
SNMP adalah protokol standar IETF untuk mengumpulkan telemetri status operasional dan memodifikasi parameter konfigurasi perangkat di jaringan IP. Informasi disajikan dalam struktur pohon hierarkis Object Identifier (OID) yang didefinisikan oleh Management Information Base (MIB). Protokol ini mendukung polling periodik (SNMP Get/BulkGet) serta notifikasi dorong (*push notification*) instan saat terjadi insiden perangkat keras melalui SNMP Trap atau Inform.

## Kapan Menggunakan
- Memantau penggunaan bandwidth, error rate, dan status link interface router/switch secara real-time.
- Mengumpulkan metrik kesehatan hardware (temperatur CPU, kecepatan kipas, sensor power supply, SMART disk).
- Menerima alarm kegagalan perangkat secara instan tanpa menunggu siklus polling (via SNMP Trap Receiver).
- Menghubungkan perangkat non-agent (switch Cisco/MikroTik, appliance firewall) ke Zabbix, PRTG, atau LibreNMS.
- Mengonversi MIB vendor spesifik ke prometheus exporter (`snmp_exporter`) untuk visualisasi Grafana.

## Prosedur

### 1. Konfigurasi SNMPv3 Aman pada Server Linux (`/etc/snmp/snmpd.conf`)
Hindari v1/v2c dan gunakan SNMPv3 dengan autentikasi SHA dan enkripsi AES:
```bash
# 1. Hentikan service snmpd terlebih dahulu
sudo systemctl stop snmpd

# 2. Tambahkan user SNMPv3 dengan security level authPriv
sudo net-snmp-create-v3-user -ro -A "AuthSecretKey2026!" -a SHA-256 -X "PrivEncryptKey2026!" -x AES snmpadmin

# 3. Batasi interface listen pada localhost atau VLAN manajemen di /etc/snmp/snmpd.conf
# agentaddress udp:127.0.0.1:161,udp:192.168.10.5:161

# 4. Jalankan kembali service
sudo systemctl start snmpd
```

### 2. Eksekusi Query Polling Menggunakan Net-SNMP CLI
```bash
# Query status sistem menggunakan SNMPv3
snmpget -v3 -l authPriv -u snmpadmin -a SHA-256 -A "AuthSecretKey2026!" -x AES -X "PrivEncryptKey2026!" \
  192.168.10.1 SNMPv2-MIB::sysDescr.0

# Polling seluruh antarmuka jaringan (Interface Table) secara efisien dengan BulkWalk
snmpbulkwalk -v3 -l authPriv -u snmpadmin -a SHA-256 -A "AuthSecretKey2026!" -x AES -X "PrivEncryptKey2026!" \
  192.168.10.1 IF-MIB::ifDescr

# Query legacy SNMPv2c (Hanya untuk perangkat lama dalam VLAN isolasi)
snmpwalk -v2c -c MySecretCommunity 192.168.10.20 .1.3.6.1.2.1.25.3.3.1.2
```

### 3. MIB Browsing dan Translasi OID
```bash
# Menerjemahkan representasi numerik OID menjadi nama human-readable
snmptranslate -Td .1.3.6.1.2.1.1.3.0

# Memasukkan MIB vendor (misal Cisco/MikroTik)
sudo cp MIKROTIK-MIB.txt /usr/share/snmp/mibs/
# Verifikasi translasi dengan MIB baru
snmptranslate -m +MIKROTIK-MIB -IR -On mtxrWirelessClientCount
```

### 4. Konfigurasi SNMP Trap Receiver (`/etc/snmp/snmptrapd.conf`)
Menerima dan mencatat notifikasi asinkron dari perangkat jaringan:
```ini
# /etc/snmp/snmptrapd.conf
disableAuthorization no
authUser log,execute snmpadmin

# Format log output ke syslog
format1 \nTrap Diterima: %B [%a] -> OID: %N\nIsi: %W\nVariables: %v\n
```
Jalankan service trap receiver:
```bash
sudo systemctl enable --now snmptrapd
```

### 5. Integrasi Prometheus `snmp_exporter`
Generate konfigurasi generator untuk prometheus:
```yaml
# generator.yml
modules:
  cisco_switch:
    walk:
      - sysUpTime
      - interfaces
      - ifXTable
    version: 3
    auth:
      username: snmpadmin
      security_level: authPriv
      password: "AuthSecretKey2026!"
      auth_protocol: SHA256
      priv_protocol: AES
      priv_password: "PrivEncryptKey2026!"
```

## Best Practices
1. **Tinggalkan SNMP v1 dan v2c:** Community string pada v1/v2c dikirimkan dalam bentuk plaintext tanpa enkripsi, memudahkan sniffing kata sandi di jaringan.
2. **Pakai Security Level `authPriv`:** Jangan pernah menyetel level `noAuthNoPriv` atau `authNoPriv` di SNMPv3 saat memantau perangkat router/switch produksi.
3. **Isolasi Traffic SNMP ke Management VLAN:** Batasi paket UDP port 161 (SNMP Polling) dan UDP port 162 (SNMP Trap) hanya pada VLAN manajemen khusus dengan firewall access list (ACL).
4. **Optimasi Interval Polling:** Hindari frekuensi walk terlalu agresif (misal < 10 detik) pada router/switch dengan CPU lemah agar tidak memicu crash pada control plane.
5. **Gunakan Bulk Operations:** Utamakan perintah `snmpbulkwalk` atau `snmpbulkget` dibanding `snmpgetnext` sekuensial guna mengurangi round-trip time jaringan.

## Referensi Tools
- **Net-SNMP Suite:** `snmpget`, `snmpwalk`, `snmpbulkwalk`, `snmpset`, `snmptrap`, `snmptrapd`, `snmptranslate`
- **Collector & Monitoring:** Zabbix (`zabbix_server`), Nagios Core, Prometheus `snmp_exporter`, LibreNMS
- **GUI MIB Browsers:** ManageEngine MIB Browser, iReasoning MIB Browser.
