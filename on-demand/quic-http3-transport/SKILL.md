---
name: quic-http3-transport
description: "Protokol transport QUIC UDP, HTTP/3 0-RTT handshake, dan multiplexing stream."
---

# Protokol Transport QUIC & Arsitektur HTTP/3 High-Performance

Modul keahlian tingkat lanjut ini membekali agen AI ASTRA dan Komandan DAFFA dengan pemahaman arsitektural dan implementasi praktis protokol transport **QUIC (RFC 9000)** berbasis UDP dan protokol aplikasi **HTTP/3 (RFC 9114)**, mencakup koneksi **0-RTT/1-RTT**, mitigasi *Head-of-Line (HoL) Blocking*, serta *stream multiplexing*.

## Deskripsi
QUIC adalah protokol transport lapisan transport modern yang distandarisasi oleh IETF untuk menggantikan kombinasi TCP + TLS. QUIC beroperasi di atas User Datagram Protocol (UDP) dan mengintegrasikan enkripsi TLS 1.3 langsung ke dalam paket transport. Inovasi kunci QUIC meliputi:
1. **Eliminasi Head-of-Line (HoL) Blocking:** Pada TCP, jika satu paket hilang dalam aliran data, seluruh stream harus menunggu transmisi ulang. Pada QUIC, setiap stream bersifat independen; hilangnya paket pada Stream A tidak memblokir pembacaan data pada Stream B.
2. **Konektivitas Cepat (Fast Handshake):** Menggabungkan negosiasi transport dan cryptographic handshake ke dalam 1 round-trip time (1-RTT), bahkan mendukung 0-RTT (*Early Data*) untuk sesi berulang.
3. **Connection Migration:** Koneksi QUIC tidak diidentifikasi oleh 4-tuple IP dan Port, melainkan oleh *Connection ID (CID)* 64-bit unik. Perangkat mobile yang berpindah dari Wi-Fi ke jaringan seluler 4G/5G dapat melanjutkan transmisi tanpa memutus koneksi TCP.

## Kapan Menggunakan
- **Aplikasi Web Latensi Ultra-Rendah:** Mengoptimalkan waktu *Time-to-First-Byte (TTFB)* pada CDN dan portal web interaktif global.
- **Streaming Media & Game Netcode:** Menyalurkan video streaming real-time dan sinkronisasi state multiplayer melalui jaringan yang memiliki packet loss tinggi.
- **Koneksi Seluler / Lingkungan Bergerak:** Menjaga kestabilan sesi komunikasi saat alamat IP klien sering berganti akibat handover BTS.
- **Microservices Terdistribusi Throughput Tinggi:** Mengurangi overhead latensi RPC antar-cluster data center.

## Prosedur

### 1. Perbandingan Handshake QUIC vs TCP+TLS
```text
TCP + TLS 1.3 (2-RTT):
Client                           Server
  | ----- SYN --------------------> | (RTT 1: TCP Handshake)
  | <---- SYN-ACK ----------------- |
  | ----- ACK + TLS ClientHello --> | (RTT 2: TLS Handshake)
  | <---- TLS ServerHello + Cert -- |
  | ===== Data Terenkripsi (HTTP) = |

QUIC 1-RTT Handshake:
Client                           Server
  | ----- Initial [TLS ClientHello] ------> | (RTT 1: QUIC + TLS 1.3)
  | <---- Handshake [ServerHello + Cert] -- |
  | ===== 1-RTT Protected Application Data  |

QUIC 0-RTT (Resumption):
Client                           Server
  | ----- 0-RTT Data [ClientHello + Payload] -> | (0-RTT: Data langsung dikirim!)
  | <---- 1-RTT Handshake Done + Response ----- |
```

### 2. Implementasi Server QUIC / HTTP/3 Berkinerja Tinggi dalam Go (`quic-go`)
Berikut adalah implementasi server QUIC native di Golang yang menangani multiplexing stream bidirectional:

```go
package main

import (
	"context"
	"crypto/rand"
	"crypto/rsa"
	"crypto/tls"
	"crypto/x509"
	"encoding/pem"
	"fmt"
	"io"
	"log"
	"math/big"

	"github.com/quic-go/quic-go"
)

const listenAddr = "0.0.0.0:4242"

// Membuat sertifikat TLS self-signed in-memory untuk pengujian QUIC
func generateTLSConfig() *tls.Config {
	key, _ := rsa.GenerateKey(rand.Reader, 2048)
	template := x509.Certificate{SerialNumber: big.NewInt(1)}
	certDER, _ := x509.CreateCertificate(rand.Reader, &template, &template, &key.PublicKey, key)
	keyPEM := pem.EncodeToMemory(&pem.Block{Type: "RSA PRIVATE KEY", Bytes: x509.MarshalPKCS1PrivateKey(key)})
	certPEM := pem.EncodeToMemory(&pem.Block{Type: "CERTIFICATE", Bytes: certDER})

	tlsCert, _ := tls.X509KeyPair(certPEM, keyPEM)
	return &tls.Config{
		Certificates: []tls.Certificate{tlsCert},
		NextProtos:   []string{"astra-quic-demo"}, // ALPN identifier
	}
}

func main() {
	tlsConfig := generateTLSConfig()
	quicConfig := &quic.Config{
		EnableDatagrams: true,
		MaxIncomingStreams: 1000,
	}

	listener, err := quic.ListenAddr(listenAddr, tlsConfig, quicConfig)
	if err != nil {
		log.Fatalf("Gagal menginisialisasi listener QUIC: %v", err)
	}
	defer listener.Close()

	fmt.Printf("[SERVER] QUIC UDP Listener aktif pada %s\n", listenAddr)

	for {
		// Menerima koneksi baru dari client (setelah handshake selesai)
		conn, err := listener.Accept(context.Background())
		if err != nil {
			log.Printf("Gagal menerima koneksi: %v", err)
			continue
		}

		go handleQuicConnection(conn)
	}
}

func handleQuicConnection(conn quic.Connection) {
	fmt.Printf("[INFO] Sesi QUIC baru terhubung dari: %s\n", conn.RemoteAddr())
	for {
		// Menerima stream bidirectional independen dari client
		stream, err := conn.AcceptStream(context.Background())
		if err != nil {
			return // Koneksi ditutup
		}

		go func(s quic.Stream) {
			defer s.Close()
			buf := make([]byte, 1024)
			n, err := s.Read(buf)
			if err != nil && err != io.EOF {
				return
			}

			fmt.Printf("[STREAM ID: %d] Pesan diterima: %s\n", s.StreamID(), string(buf[:n]))

			// Balas stream secara asinkron tanpa memblokir stream lain
			response := fmt.Sprintf("ACK dari Server untuk Stream %d", s.StreamID())
			s.Write([]byte(response))
		}(stream)
	}
}
```

### 3. Implementasi Client QUIC dengan Eksekusi Stream Paralel
```go
package main

import (
	"context"
	"crypto/tls"
	"fmt"
	"log"
	"sync"

	"github.com/quic-go/quic-go"
)

func main() {
	tlsConf := &tls.Config{
		InsecureSkipVerify: true,
		NextProtos:         []string{"astra-quic-demo"},
	}

	conn, err := quic.DialAddr(context.Background(), "localhost:4242", tlsConf, nil)
	if err != nil {
		log.Fatalf("Gagal terhubung ke server QUIC: %v", err)
	}
	defer conn.CloseWithError(0, "Client shutdown")

	var wg sync.WaitGroup
	// Membuka 5 stream simultan tanpa Head-of-Line Blocking
	for i := 1; i <= 5; i++ {
		wg.Add(1)
		go func(streamIndex int) {
			defer wg.Done()
			stream, err := conn.OpenStreamSync(context.Background())
			if err != nil {
				log.Printf("Gagal membuka stream: %v", err)
				return
			}
			defer stream.Close()

			payload := fmt.Sprintf("Payload paralel #%d", streamIndex)
			stream.Write([]byte(payload))

			respBuf := make([]byte, 256)
			n, _ := stream.Read(respBuf)
			fmt.Printf("[CLIENT RESPONSE] %s\n", string(respBuf[:n]))
		}(i)
	}

	wg.Wait()
}
```

### 4. Konfigurasi NGINX & Buffer Kernel Linux untuk HTTP/3
- **Optimasi Buffer UDP Socket Kernel Linux (`/etc/sysctl.conf`):**
  ```bash
  # Menghindari packet drop pada throughput tinggi QUIC UDP
  sysctl -w net.core.rmem_max=2500000
  sysctl -w net.core.wmem_max=2500000
  ```
- **Blok Konfigurasi NGINX HTTP/3:**
  ```nginx
  server {
      # Port HTTPS standar TCP dan HTTP/3 UDP
      listen 443 ssl;
      listen 443 quic reuseport;
      http2 on;
      http3 on;

      server_name api.astra.internal;
      ssl_certificate /etc/ssl/certs/bundle.crt;
      ssl_certificate_key /etc/ssl/private/privkey.pem;
      ssl_protocols TLSv1.3;

      # Menginstruksikan browser untuk beralih ke HTTP/3 via UDP port 443
      add_header Alt-Svc 'h3=":443"; ma=86400';
      add_header QUIC-Status $http3;

      location / {
          proxy_pass http://upstream_backend;
      }
  }
  ```

## Best Practices
- **Mitigasi Serangan Replay pada 0-RTT:** Jangan pernah mengizinkan mutasi state (seperti transaksi POST/PUT HTTP) dalam data 0-RTT. Batasi 0-RTT hanya untuk query idempoten (GET).
- **Gunakan Path MTU Discovery (DPLPMTUD):** Fragmentasi paket UDP di tingkat router IP dapat menghancurkan performa QUIC. Konfigurasikan probing ukuran paket otomatis.
- **Implementasi Fallback Graceful:** Sebagian firewall korporat memblokir trafik keluar UDP port 443. Pastikan arsitektur klien selalu memiliki fallback otomatis ke HTTPS (TCP/TLS 1.3).
- **Audit Connection ID (CID) Tracking:** Pastikan rotasi Connection ID diatur dengan baik untuk mencegah pelacakan identitas pengguna oleh pihak ketiga saat berpindah jaringan (*privacy leakage*).

## Referensi Tools
- **Library & Implementasi:** `quic-go` (Golang), `MsQuic` (C/C++ Microsoft), `quiche` (Rust / Cloudflare), `aioquic` (Python).
- **Inspeksi & Diagnostik Jaringan:** `Wireshark` (dengan file `SSLKEYLOGFILE` untuk dekripsi paket), `qlog` / `qvis` (visualisasi alur paket QUIC), `curl --http3`.
- **Server HTTP/3:** NGINX 1.25+, Caddy Server, HAProxy 2.6+.
