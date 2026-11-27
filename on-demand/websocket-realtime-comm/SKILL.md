---
name: websocket-realtime-comm
description: "Implementasi komunikasi real-time WebSocket."
---

# WebSocket & Real-Time Communication Architecture

Modul keahlian khusus untuk merancang, mengimplementasikan, dan mengoptimalkan sistem komunikasi dua arah (bi-directional) berlatensi ultra-rendah menggunakan protokol WebSocket murni (`ws`) dan abstraksi tingkat tinggi (`Socket.IO`).

## Deskripsi
Keahlian ini mencakup perancangan protokol real-time full-duplex melalui single TCP connection, handshake HTTP upgrade, framing data biner/teks, reconnection resilience, heartbeat/ping-pong health check, serta penskalaan horizontal klaster WebSocket multi-node menggunakan Redis Pub/Sub adapter atau message broker. Digunakan untuk aplikasi pesan instan, sistem notifikasi interaktif, live financial tickers, papan kolaboratif multi-user, dan game networking.

## Kapan Menggunakan
- Membangun aplikasi obrolan (chat), sistem kolaborasi live document, atau multiplayer networking berbasis web.
- Mengalirkan feed data kontinu seperti crypto/stock live quotes, log sistem telemetry, atau status IoT.
- Menggantikan teknik HTTP long-polling yang boros bandwidth dan header overhead dengan koneksi presisten.
- Mendesain arsitektur broadcasting pesan ke grup tertentu (rooms / channels / topics).
- Mengatasi masalah load balancing koneksi berstatus (stateful connection) dan reverse proxy WebSocket pada Nginx / Envoy / HAProxy.

## Prosedur
1. **Pemilihan Stack & Inisialisasi Server:**
   - Pilih implementasi: pustaka `ws` (Node.js) untuk latensi ultra-cepat dan minimal overhead, atau `Socket.IO` untuk fitur bawaan auto-reconnect, fallback polling, dan room multiplexing.
   - Konfigurasi HTTP server dengan handler upgrade WebSocket (`server.on('upgrade', ...)`).
2. **Implementasi Handshake & Otentikasi Keamanan:**
   - Validasi origin header untuk mencegah Cross-Site WebSocket Hijacking (CSWSH).
   - Ekstraksi token autentikasi (JWT) pada query string handshake atau header HTTP sebelum mengonfirmasi koneksi `101 Switching Protocols`.
3. **Manajemen Lifecycle Koneksi:**
   - Implementasikan interval Ping/Pong: server mengirim ping periodik (misal setiap 30 detik), dan memutuskan koneksi jika tidak ada pong dalam batas timeout.
   - Tangani graceful shutdown dengan mengirim sinyal close frame (`code: 1000/1001`) ke seluruh klien yang terhubung.
4. **Penskalaan Horizontal dengan Redis Pub/Sub:**
   - Untuk klaster multi-server, gunakan Redis Streams atau Redis Pub/Sub (`@socket.io/redis-adapter`) agar pesan yang di-broadcast dari satu node server dapat diterima oleh klien yang terhubung di node server lain.
5. **Penanganan Klien & Reconnection Strategy:**
   - Di sisi frontend/klien, terapkan algoritma Exponential Backoff with Jitter saat koneksi terputus untuk mencegah Thundering Herd Problem pada server.

## Best Practices
- **Backpressure Handling:** Monitor kapasitas buffer socket klien (`socket.bufferedAmount`). Jangan membanjiri klien yang koneksinya lambat dengan data streaming yang melebihi daya serapnya.
- **Payload Sanitization & Throttling:** Terapkan rate limiting per socket ID untuk mencegah DoS/spam banjir pesan real-time. Validasi skema setiap payload masuk menggunakan Zod atau Joi.
- **Reverse Proxy Headers:** Pastikan reverse proxy (seperti Nginx) meneruskan header upgrade dengan benar:
  ```nginx
  proxy_set_header Upgrade $http_upgrade;
  proxy_set_header Connection "upgrade";
  proxy_read_timeout 3600s;
  ```
- **Binary Protocols:** Gunakan serialisasi biner seperti Protocol Buffers (Protobuf) atau MessagePack jika bandwidth atau latensi sangat kritis dibandingkan JSON biasa.
- **Sticky Sessions:** Jika menggunakan fallback long-polling pada Socket.IO, wajib aktifkan sticky session berbasis IP atau cookie di load balancer.

## Referensi Tools
- **ws & Socket.IO:** Pustaka standar de facto untuk ekosistem Node.js/TypeScript.
- **wscat / websocat:** Utilitas CLI untuk testing dan debugging koneksi WebSocket via terminal.
- **Postman / Insomnia:** Tool pengujian request WebSocket secara visual dan terstruktur.
- **Autobahn Testsuite:** Standar suite pengujian kepatuhan protokol RFC 6455 untuk implementasi WebSocket.
- **Redis Pub/Sub:** Broker pesan memori terdistribusi untuk sinkronisasi antar-node WebSocket.
