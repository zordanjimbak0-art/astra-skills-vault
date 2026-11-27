---
name: packet-injection-defense
description: "Analisis integritas paket raw socket: deteksi serangan ARP spoofing."
---

# 📡 Packet Injection & ARP Spoofing Defense

Modul keahlian analisis lalu lintas paket data tingkat rendah pada layer jaringan dan data link.

## 1. Fokus Keahlian
- Deteksi anomali pemetaan MAC address dan pencegahan ARP poisoning pada gateway.
- Analisis integritas payload TCP/UDP dan deteksi paket palsu (*spoofed packets*).
- Pembuatan filter inspeksi paket kustom menggunakan Scapy di lingkungan lab.

## 2. Praktik Terbaik
1. Aktifkan Dynamic ARP Inspection (DAI) dan DHCP Snooping pada infrastruktur switch.
2. Selalu gunakan protokol terenkripsi (TLS/SSH) untuk melindungi muatan data.
