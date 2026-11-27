---
name: crystal-high-perf
description: "Bahasa Crystal dengan sintaks Ruby dan performa C, type inference."
---

# Crystal High Performance Engineering

Panduan operasional dan arsitektur untuk bahasa pemrograman Crystal. Skill ini mencakup pemanfaatan sintaks elegan ala Ruby yang dikompilasi langsung ke kode mesin melalui LLVM backend, sistem inferensi tipe statis yang ketat tanpa deklarasi eksplisit yang berlebihan, model konkurensi berbasis Fiber (Event loop CSP), serta pengembangan HTTP server bervolume tinggi.

## Deskripsi
Crystal adalah bahasa pemrograman yang menggabungkan keindahan dan produktivitas sintaks Ruby dengan kecepatan, efisiensi memori, dan keamanan tipe dari bahasa C/C++. Seluruh kode dikompilasi statis menjadi biner native menggunakan LLVM. Sistem tipe Crystal mendeteksi potensi null reference (`nil`) pada saat kompilasi tanpa mengorbankan fleksibilitas kode. Model konkurensinya didasarkan pada fiber ringan dan channel pesan terisolasi (Communicating Sequential Processes / CSP).

Skill ini dirancang untuk agen ASTRA AI guna memandu Komandan DAFFA dalam:
- Mengembangkan web server dan API gateway dengan latensi sub-milidetik.
- Menerapkan inferensi tipe cerdas untuk menjaga kode tetap bersih tanpa mengorbankan *type safety*.
- Mengelola ribuan koneksi konkuren menggunakan Fiber dan Channel bawaan.
- Mengintegrasikan pustaka native C secara langsung menggunakan blok `lib`.
- Mengelola dependensi aplikasi menggunakan manajer paket `shards`.

## Kapan Menggunakan
- Saat menginginkan kenyamanan dan keanggunan sintaksis Ruby tetapi membutuhkan performa biner native sekelas C atau Go.
- Ketika membangun RESTful backend atau microservice dengan throughput I/O tinggi dan beban komputasi intensif.
- Saat membutuhkan deteksi dini bug null pointer exception sebelum kode masuk ke tahap pengujian atau produksi.
- Ketika ingin mengonsumsi library C (seperti SQLite, libcurl, OpenSSL) dengan binding satu baris sintaks tanpa wrapper C tambahan.
- Saat membuat utilitas CLI berkecepatan tinggi yang dikompilasi menjadi satu biner mandiri.

## Prosedur

### 1. Inisialisasi Proyek dan Pengaturan Shards
Gunakan alat `shards` untuk inisialisasi dan dependensi:
```bash
# Membuat struktur template proyek aplikasi
crystal init app microservice_core

# Memasang dependensi dari shards.yml
shards install

# Mengompilasi kode dalam mode rilis maksimal
crystal build src/microservice_core.cr --release --no-debug
```

### 2. Membangun HTTP Server Berkecepatan Tinggi
Crystal menyediakan server HTTP bawaan non-blocking yang sangat cepat:
```crystal
require "http/server"
require "json"

server = HTTP::Server.new do |context|
  context.response.content_type = "application/json"
  
  case context.request.path
  when "/"
    context.response.print({status: "ACTIVE", engine: "Crystal LLVM"}.to_json)
  when "/health"
    context.response.print({uptime: "99.99%", fibers_running: 1}.to_json)
  else
    context.response.status = HTTP::Status::NOT_FOUND
    context.response.print({error: "Endpoint tidak ditemukan"}.to_json)
  end
end

address = "127.0.0.1"
port = 8080
puts "Server Crystal mendengarkan di http://#{address}:#{port}"
server.bind_tcp(address, port)
server.listen
```

### 3. Konkurensi Ringan Menggunakan Fiber & Channel
Model CSP Crystal memungkinkan komunikasi aman antar-fiber:
```crystal
channel = Channel(String).new

# Spawn fiber konkuren
5.times do |i|
  spawn do
    # Pekerjaan asinkronus
    channel.send("Tugas ##{i} selesai dikerjakan oleh fiber")
  end
end

# Mengumpulkan hasil dari setiap fiber
5.times do
  pesan = channel.receive
  puts "[INFO FIBER] #{pesan}"
end
```

### 4. Sistem Tipe Statis & Pencegahan Nil Dereference
Inferensi tipe Crystal memastikan variabel yang berpotensi `nil` wajib ditangani secara eksplisit:
```crystal
def proses_nama(nama : String?)
  if nama
    puts "Halo, #{nama.upcase}!"
  else
    puts "Nama tidak diisi (Nil terdeteksi dengan aman)"
  end
end

proses_nama("Daffa")
proses_nama(nil)
```

### 5. Interoperabilitas C Langsung via `lib`
Mengakses fungsi standar C secara langsung tanpa build step perantara:
```crystal
lib LibC
  fun puts(str : UInt8*) : Int32
end

LibC.puts("Panggilan native C puts langsung dari Crystal\n".to_unsafe)
```

## Best Practices
1. **Gunakan Flag `--release` untuk Produksi:** Kompilasi normal Crystal memprioritaskan kecepatan compile untuk dev loop. Gunakan `--release` untuk mengaktifkan seluruh optimasi LLVM (inlining, vectorization, DCE).
2. **Hindari Alokasi Heap yang Tidak Perlu:** Manfaatkan `struct` (alokasi stack) untuk tipe data kecil bernilai tetap (value types) daripada `class` (alokasi heap).
3. **Manfaatkan Macro untuk DRY Code:** Gunakan sistem makro Crystal untuk menghasilkan kode boilerplate (seperti JSON serialisasi otomatis via `JSON::Serializable`).
4. **Waspadai Multi-threading (`-Dpreview_mt`):** Jika menjalankan Crystal dalam mode multi-thread paralel, pastikan struktur data yang diakses lintas thread dilindungi oleh Mutex.
5. **Format Kode Secara Konsisten:** Jalankan `crystal tool format` secara otomatis sebelum commit kode ke repositori.

## Referensi Tools
- **Compiler CLI:** `crystal` (`crystal run`, `crystal build`, `crystal spec`, `crystal tool format`)
- **Package Manager:** `shards`
- **Testing Framework:** `spec` (bawaan Crystal, sintaks serupa RSpec)
- **Language Server:** `crystalline` / `scry`
- **Benchmarking Module:** `Benchmark.bm` bawaan standard library
