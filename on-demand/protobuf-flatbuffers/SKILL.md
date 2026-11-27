---
name: protobuf-flatbuffers
description: "Serialisasi data biner efisien Protocol Buffers & FlatBuffers."
---

# 📦 Protocol Buffers & FlatBuffers Binary Serialization

Skill ini memberikan pedoman operasional dan teknis mengenai perancangan skema, kompilasi, serta implementasi serialisasi biner berkinerja tinggi menggunakan Protocol Buffers (Protobuf) dan Google FlatBuffers.

## ## Deskripsi
Serialisasi data berbasis teks seperti JSON atau XML memiliki overhead ukuran payload dan waktu parsing yang tinggi. Protocol Buffers (Protobuf) dan FlatBuffers mengatasi kendala ini dengan menyediakan encoding biner yang ringkas, cepat, dan bertipe kuat:
- **Protocol Buffers (Protobuf v3):** Format biner terstruktur berbasis varint encoding dan tag numbers. Data dikemas rapat dan membutuhkan proses unmarshalling ke objek in-memory.
- **FlatBuffers:** Format biner evolusioner yang mendukung *zero-copy deserialization*. Struktur data dapat diakses langsung dari buffer mentah tanpa overhead parsing, tanpa alokasi heap, dan tanpa memory copying tambahan.

Modul ini berfokus pada efisiensi throughput, latency-critical networking, IPC (Inter-Process Communication), dan backward/forward compatibility.

## ## Kapan Menggunakan
- Komunikasi RPC berkecepatan tinggi antar-layanan (gRPC).
- Jaringan game multiplayer real-time (sinkronisasi state pemain, snapshot koordinat, input packets).
- Penyimpanan file cache lokal, log terkompresi, atau database embedded berbasis biner.
- Aplikasi sistem berdaya rendah / embedded IoT dengan batasan memori dan daya komputasi ketat.
- Pipeline pemrosesan data biner besar (streaming telemetry, trading systems berlatensi mikrodetik).

## ## Prosedur

### 1. Perancangan Skema Protobuf (`.proto`)
- Buat file definisi menggunakan sintaks `proto3`:
  ```protobuf
  syntax = "proto3";
  package game.network;

  enum PlayerStatus {
    IDLE = 0;
    MOVING = 1;
    COMBAT = 2;
  }

  message Vector3D {
    float x = 1;
    float y = 2;
    float z = 3;
  }

  message PlayerState {
    uint64 player_id = 1;
    string username = 2;
    PlayerStatus status = 3;
    Vector3D position = 4;
    repeated uint32 inventory_item_ids = 5;
  }
  ```

### 2. Perancangan Skema FlatBuffers (`.fbs`)
- Definisikan tabel dan struct dengan memori layout terarah:
  ```fbs
  namespace Game.Network;

  struct Vec3 {
    x:float;
    y:float;
    z:float;
  }

  table PlayerData {
    id:ulong;
    name:string;
    pos:Vec3;
    hp:short = 100;
    inventory:[uint];
  }

  root_type PlayerData;
  ```

### 3. Kompilasi Skema ke Kode Target
- Kompilasi Protobuf menggunakan compiler `protoc`:
  ```bash
  protoc --python_out=./generated --cpp_out=./generated schema.proto
  ```
- Kompilasi FlatBuffers menggunakan compiler `flatc`:
  ```bash
  flatc --python --cpp -b schema.fbs
  ```

### 4. Serialisasi & Akses Data (Zero-Copy)
- **Protobuf Workflow:** Buat objek, isi field, panggil `SerializeToString()`, dan pada penerima gunakan `ParseFromString()`.
- **FlatBuffers Workflow:** Bangun buffer menggunakan `FlatBufferBuilder` (dari elemen dalam ke luar / bottom-up), lalu baca langsung via accessor tanpa alokasi memori objek baru:
  ```python
  # Akses instan tanpa deserialization overhead
  player = PlayerData.GetRootAsPlayerData(buf, 0)
  print(player.Name().decode('utf-8'), player.Pos().X())
  ```

### 5. Pengelolaan Kompatibilitas Skema (Evolusi Schema)
- Jangan pernah mengubah nomor tag (field number) yang sudah rilis.
- Jika field dihapus, tandai dengan keyword `reserved` untuk mencegah pemakaian ulang tag number secara tidak sengaja:
  ```protobuf
  message PlayerState {
    reserved 2, 5 to 8;
    reserved "old_field", "deprecated_token";
  }
  ```

## ## Best Practices
1. **Pilih Format Tepat:** Gunakan Protobuf untuk API standar, gRPC, dan kebutuhan payload sekecil mungkin. Gunakan FlatBuffers jika CPU bottleneck pada tahap deserialization atau pada visualisasi grafik/game loop.
2. **Gunakan Struct untuk Data Statis FlatBuffers:** Pada FlatBuffers, `struct` dialokasikan secara inline fixed-size (sangat cepat), sedangkan `table` fleksibel namun memiliki pointer vtable.
3. **Optimasi Rentang Tag Protobuf:** Gunakan field tags 1 s.d. 15 untuk field yang paling sering dikirim karena nomor tag tersebut di-encode hanya dalam 1 byte varint.
4. **Validasi Batasan Buffer:** Pastikan selalu memverifikasi integritas dan panjang buffer sebelum parsing untuk mencegah ancaman memory corruption pada parser native C/C++.

## ## Referensi Tools
- **`protoc`:** Google Protocol Buffers compiler resmi.
- **`flatc`:** FlatBuffers compiler untuk generasi kode multi-bahasa.
- **`buf` CLI:** Modern toolkit untuk linting, format, dan manajemen schema registry Protobuf.
- **Wireshark:** Protocol dissector terintegrasi untuk inspeksi paket Protobuf over TCP/UDP.
