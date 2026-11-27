---
name: suricata-ids-rule-engine
description: "Engine deteksi intrusi jaringan Suricata IDS/IPS, ruleset signature, dan EVE JSON."
---

# Engine Deteksi Intrusi Jaringan Suricata IDS/IPS & Ruleset Signature

Modul keahlian tingkat lanjut ini membekali agen AI ASTRA dan Komandan DAFFA dengan penguasaan arsitektur engine deteksi intrusi jaringan **Suricata IDS/IPS**, penulisan aturan (*signature rule writing*) performa tinggi, analisis protokol layer 7, serta pemrosesan log telemetri **EVE JSON (`eve.json`)**.

## Deskripsi
Suricata adalah engine pemantauan keamanan jaringan (*Network Security Monitoring - NSM*), pendeteksi intrusi (*Intrusion Detection System - IDS*), dan pencegah intrusi (*Intrusion Prevention System - IPS*) berbasis sumber terbuka dengan arsitektur multithreaded modern. Suricata mampu melakukan inspeksi paket mendalam (*Deep Packet Inspection - DPI*) pada kecepatan 10G/40G/100G dengan membagi beban kerja komputasi parsing protokol ke seluruh core CPU melalui model alokasi thread `workers`.

Kekuatan utama Suricata terletak pada kemampuan identifikasi protokol otomatis (meliputi HTTP/1.x, HTTP/2, TLS, DNS, SMB, SSH, Modbus, DICOM), pencocokan signature string cepat berbasis algoritma Aho-Corasick dan Hyperscan, serta ekstraksi sidik jari kriptografi TLS (*JA3/JA3S dan JA4*). Semua event telemetri dialirkan dalam format JSON terstruktur standar industri yang disebut **EVE (Extensible Event Format)**.

## Kapan Menggunakan
- **Monitoring & Pertahanan Perimeter Jaringan:** Memantau seluruh lalu lintas ingress/egress di gateway perbatasan atau subnet DMZ.
- **Pendeteksian Command and Control (C2):** Menangkap beaconing malware melalui HTTP headers anomali, TLS SNI domain mencurigakan, atau DNS tunneling.
- **Pencegahan Eksploitasi Real-Time (IPS Inline):** Mengintegrasikan Suricata dengan Netfilter NFQueue atau AF_PACKET untuk menjatuhkan (*drop*) paket exploit sebelum mencapai target.
- **Analisis Forensik Lalu Lintas Jaringan (PCAP Triage):** Memverifikasi file dump pcap dari insiden keamanan untuk menemukan artefak eksploitasi dan kebocoran data.

## Prosedur

### 1. Anatomi Sintaks Aturan (Signature) Suricata
Setiap aturan Suricata diformat dalam struktur berikut:
```text
action protocol source_ip source_port -> dest_ip dest_port (rule_options)
```
- **Action:** `alert` (mencatat peringatan), `drop` (blokir paket dalam mode IPS), `pass` (lewati tanpa inspeksi), `reject` (kirim TCP RST atau ICMP unreachable).
- **Protocol:** `tcp`, `udp`, `icmp`, `ip`, `http`, `tls`, `dns`, `smb`, `ftp`.
- **Direction:** `->` (arah umum trafik dari sumber ke tujuan), `<>` (dua arah).

### 2. Penulisan Custom Ruleset untuk Deteksi Ancaman Siber

#### A. Deteksi Pola C2 Beaconing pada HTTP Header (User-Agent Mencurigakan & URI)
```text
alert http $HOME_NET any -> $EXTERNAL_NET any ( \
    msg:"ASTRA-THREAT C2 Beaconing Generic Agent Terdeteksi"; \
    flow:established,to_server; \
    http.method; content:"POST"; \
    http.uri; content:"/api/v1/sync"; fast_pattern; \
    http.user_agent; content:"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AstraAgent/2.1"; nocase; \
    http.header_names; content:!"Referer"; \
    classtype:trojan-activity; \
    sid:1000001; rev:1; \
)
```
*Keterangan Taktis:*
- `flow:established,to_server`: Hanya picu jika 3-way handshake TCP telah sukses dan paket dikirim oleh client ke server.
- `fast_pattern`: Menginstruksikan engine Hyperscan/Aho-Corasick untuk memprioritaskan pencocokan string `/api/v1/sync` sebelum memproses opsi lain.

#### B. Deteksi TLS Anomali Berbasis JA3 Hash & Domain SNI
```text
alert tls $HOME_NET any -> $EXTERNAL_NET any ( \
    msg:"ASTRA-THREAT Koneksi TLS dengan JA3 Hash Terindikasi CobaltStrike / Sliver"; \
    flow:established,to_server; \
    ja3.hash; content:"a0e9f5d64349fb13191bc781f81f42e1"; fast_pattern; \
    tls.sni; content:"pastebin.com"; nocase; \
    classtype:command-and-control; \
    sid:1000002; rev:1; \
)
```

#### C. Deteksi DNS Tunneling (Panjang Subdomain Ekstrem)
```text
alert dns $HOME_NET any -> any 53 ( \
    msg:"ASTRA-THREAT Potensi DNS Tunneling / Eksfiltrasi Data"; \
    flow:to_server; \
    dns.query; pcre:"/^[a-f0-9]{32,}\.c2domain\.internal$/i"; \
    classtype:bad-unknown; \
    sid:1000003; rev:1; \
)
```

### 3. Validasi Sintaks & Pengujian Traffic PCAP
- **Uji Integritas Aturan Baru (Syntax Check):**
  ```bash
  suricata -c /etc/suricata/suricata.yaml -T
  ```
- **Replay File PCAP untuk Memverifikasi Deteksi:**
  ```bash
  suricata -c /etc/suricata/suricata.yaml -r /opt/pcaps/malicious_traffic.pcap -l /var/log/suricata/
  ```

### 4. Parsing Telemetri EVE JSON (`eve.json`)
Setiap event yang dipicu dicatat ke dalam `/var/log/suricata/eve.json`.
- **Ekstraksi Alert Prioritas Tinggi Menggunakan `jq`:**
  ```bash
  tail -f /var/log/suricata/eve.json | jq 'select(.event_type=="alert") | {timestamp, src_ip, src_port, dest_ip, dest_port, alert: .alert.signature, severity: .alert.severity}'
  ```

- **Skrip Konsumsi Telemetri EVE Real-Time dalam Python:**
  ```python
  #!/usr/bin/env python3
  import json
  import time
  import os

  LOG_PATH = "/var/log/suricata/eve.json"

  def stream_eve_alerts():
      if not os.path.exists(LOG_PATH):
          print(f"File log {LOG_PATH} belum tersedia.")
          return

      with open(LOG_PATH, "r") as f:
          # Lompat ke akhir file untuk mode tailing real-time
          f.seek(0, os.SEEK_END)
          print("[INFO] Menunggu stream alert Suricata EVE JSON...")
          while True:
              line = f.readline()
              if not line:
                  time.sleep(0.1)
                  continue
              
              try:
                  event = json.loads(line)
                  if event.get("event_type") == "alert":
                      alert_info = event.get("alert", {})
                      print(f"[ALERT! {event.get('timestamp')}] SID:{alert_info.get('signature_id')} | "
                            f"Msg: {alert_info.get('signature')} | "
                            f"Flow: {event.get('src_ip')}:{event.get('src_port')} -> "
                            f"{event.get('dest_ip')}:{event.get('dest_port')}")
              except json.JSONDecodeError:
                  pass

  if __name__ == "__main__":
      stream_eve_alerts()
  ```

## Best Practices
- **Prioritaskan Keyword `fast_pattern`:** Letakkan `fast_pattern` pada string literal terpanjang dan paling unik di dalam rule untuk meminimalkan beban inspeksi engine.
- **Hindari PCRE Tanpa Batas (Unanchored Regex):** Regex yang tidak dijangkarkan (`pcre:"/evil/"`) sangat lambat dan rentan terhadap serangan ReDoS (*Regular Expression Denial of Service*) yang melumpuhkan IDS.
- **Konfigurasikan Runmode `workers` di `suricata.yaml`:** Pastikan setiap core prosesor dialokasikan thread capture, decoding, detection, dan output secara terisolasi tanpa inter-thread locking.
- **Kelola SID (Signature ID) Secara Terstruktur:** Gunakan rentang SID di atas `1000000` untuk aturan buatan sendiri agar tidak bertabrakan dengan ruleset resmi Emerging Threats (ET Open/Pro).

## Referensi Tools
- **Engine Inti:** `suricata`, `suricata-update` (manajemen feed ruleset otomatis).
- **Pembuatan PCAP & Testing:** `tcpreplay`, `Scapy`, `Wireshark`, `tcpdump`.
- **Manajemen & Analisis Log:** `jq`, `Elasticsearch / Kibana (Logstash)`, `Splunk`, `Grafana Loki`.
