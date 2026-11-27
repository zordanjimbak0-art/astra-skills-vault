---
name: procedural-dungeon-world-generation
description: "Pembangkitan level prosedural (PCG), pembagian ruang BSP tree, cellular automata untuk gua alami, Voronoi noise biomes, deterministic seed, dan tilemap autotiling."
---

# Procedural Dungeon & World Generation

Skill ini memandu perancangan sistem pembangkitan dunia dan tata letak dungeon prosedural (*Procedural Content Generation* / PCG) deterministik untuk game Roguelike, Action RPG, Dungeon Crawler, dan Open-World.

---

## 1. Kapan Menggunakan Skill Ini
Gunakan skill ini ketika:
- Membutuhkan level tak terbatas yang dibuat secara otomatis dengan variasi tanpa akhir.
- Membangun labirin kamar bertingkat (*rooms & corridors*) menggunakan partisi ruang biner (BSP - *Binary Space Partitioning*).
- Menghasilkan gua organik atau permukaan planet alami menggunakan *Cellular Automata* (aturan Conway).
- Memetakan bioma (*biomes*) besar menggunakan *Perlin/Simplex Noise* dan diagram Voronoi.
- Membutuhkan sistem *Seed* (umpan angka deterministik) agar pemain dapat berbagi peta dungeon yang sama.

---

## 2. Metodologi Algoritma Pembangkitan

### A. Binary Space Partitioning (BSP) untuk Dungeon Terstruktur
1. Mulai dari satu area persegi besar (*root*).
2. Potong area secara rekursif menjadi dua anak (horizontal atau vertikal secara acak) hingga kedalaman tertentu.
3. Di dalam setiap daun pohon (*leaf*), letakkan sebuah kamar (*room*) dengan ukuran acak yang masih muat di dalam batas daun.
4. Hubungkan kamar-kamar yang bersebelahan dengan lorong lurus (*corridors*) berbentuk Z atau L dari daun anak ke daun induk.

### B. Cellular Automata untuk Gua Organik
1. Inisialisasi grid 2D di mana setiap petak memiliki peluang ~45% menjadi dinding batu dan 55% ruang kosong.
2. Terapkan aturan 4-5 Conway selama 4–5 iterasi:
   - Jika petak dikelilingi oleh $\ge 5$ dinding tetangga (radius 1), petak menjadi dinding.
   - Jika kurang dari 4, petak menjadi kosong.
3. Hasilnya berupa lekukan dinding gua yang sangat mulus dan menyerupai alam nyata.

---

## 3. Implementasi Kode Nyata (JavaScript / Canvas / Grid Map)

```javascript
// ProceduralDungeonGenerator.js - BSP Dungeon Engine
class Rect {
    constructor(x, y, w, h) {
        this.x = x; this.y = y; this.w = w; this.h = h;
    }
}

class BSPNode {
    constructor(rect) {
        this.rect = rect;
        this.left = null;
        this.right = null;
        this.room = null;
    }

    split(minSize = 10) {
        if (this.left || this.right) return false;

        // Tentukan arah potong: horizontal atau vertikal
        let splitH = Math.random() > 0.5;
        if (this.rect.w > this.rect.h && this.rect.w / this.rect.h >= 1.25) splitH = false;
        else if (this.rect.h > this.rect.w && this.rect.h / this.rect.w >= 1.25) splitH = true;

        const max = (splitH ? this.rect.h : this.rect.w) - minSize;
        if (max <= minSize) return false;

        const splitAt = Math.floor(minSize + Math.random() * (max - minSize));

        if (splitH) {
            this.left = new BSPNode(new Rect(this.rect.x, this.rect.y, this.rect.w, splitAt));
            this.right = new BSPNode(new Rect(this.rect.x, this.rect.y + splitAt, this.rect.w, this.rect.h - splitAt));
        } else {
            this.left = new BSPNode(new Rect(this.rect.x, this.rect.y, splitAt, this.rect.h));
            this.right = new BSPNode(new Rect(this.rect.x + splitAt, this.rect.y, this.rect.w - splitAt, this.rect.h));
        }
        return true;
    }

    createRooms() {
        if (this.left || this.right) {
            if (this.left) this.left.createRooms();
            if (this.right) this.right.createRooms();
        } else {
            // Daun pohon: Buat kamar di dalam batas
            const rw = Math.floor(Math.max(4, this.rect.w - 2 - Math.random() * 4));
            const rh = Math.floor(Math.max(4, this.rect.h - 2 - Math.random() * 4));
            const rx = this.rect.x + Math.floor(1 + Math.random() * (this.rect.w - rw - 1));
            const ry = this.rect.y + Math.floor(1 + Math.random() * (this.rect.h - rh - 1));
            this.room = new Rect(rx, ry, rw, rh);
        }
    }

    getRoom() {
        if (this.room) return this.room;
        let lRoom = null, rRoom = null;
        if (this.left) lRoom = this.left.getRoom();
        if (this.right) rRoom = this.right.getRoom();
        if (!lRoom && !rRoom) return null;
        if (!lRoom) return rRoom;
        if (!rRoom) return lRoom;
        return Math.random() > 0.5 ? lRoom : rRoom;
    }
}

class DungeonMap {
    constructor(width, height) {
        this.width = width;
        this.height = height;
        // 0: Kosong/Lantai, 1: Dinding
        this.tiles = Array(height).fill(null).map(() => Array(width).fill(1));
    }

    carveRoom(room) {
        for (let y = room.y; y < room.y + room.h; y++) {
            for (let x = room.x; x < room.x + room.w; x++) {
                if (x >= 0 && x < this.width && y >= 0 && y < this.height) {
                    this.tiles[y][x] = 0;
                }
            }
        }
    }

    carveCorridor(x1, y1, x2, y2) {
        let cx = x1, cy = y1;
        while (cx !== x2) {
            if (cx >= 0 && cx < this.width && cy >= 0 && cy < this.height) this.tiles[cy][cx] = 0;
            cx += (x2 > cx) ? 1 : -1;
        }
        while (cy !== y2) {
            if (cx >= 0 && cx < this.width && cy >= 0 && cy < this.height) this.tiles[cy][cx] = 0;
            cy += (y2 > cy) ? 1 : -1;
        }
    }

    buildCorridors(node) {
        if (!node.left || !node.right) return;
        this.buildCorridors(node.left);
        this.buildCorridors(node.right);

        const r1 = node.left.getRoom();
        const r2 = node.right.getRoom();
        if (r1 && r2) {
            const c1x = Math.floor(r1.x + r1.w / 2);
            const c1y = Math.floor(r1.y + r1.h / 2);
            const c2x = Math.floor(r2.x + r2.w / 2);
            const c2y = Math.floor(r2.y + r2.h / 2);
            this.carveCorridor(c1x, c1y, c2x, c2y);
        }
    }
}

// Menjalankan Generator
function generateDungeon(width = 60, height = 40, iterations = 4) {
    const root = new BSPNode(new Rect(1, 1, width - 2, height - 2));
    const nodes = [root];

    for (let i = 0; i < iterations; i++) {
        const count = nodes.length;
        for (let j = 0; j < count; j++) {
            const n = nodes[j];
            if (!n.left && !n.right) {
                if (n.split(7)) {
                    nodes.push(n.left);
                    nodes.push(n.right);
                }
            }
        }
    }

    root.createRooms();
    const dungeon = new DungeonMap(width, height);

    function carveAllRooms(node) {
        if (node.room) dungeon.carveRoom(node.room);
        if (node.left) carveAllRooms(node.left);
        if (node.right) carveAllRooms(node.right);
    }
    carveAllRooms(root);
    dungeon.buildCorridors(root);

    return dungeon;
}
```

---

## 4. Panduan Optimasi Workstation Komandan (Ryzen 5 5600 + RX 580)
- **InstancedMesh 3D Render:** Ketika mengonversi grid dungeon 2D ke blok dinding 3D di Three.js / WebGL, **JANGAN** membuat ratusan objek `THREE.Mesh` terpisah (akan membakar CPU draw calls). Selalu gunakan `THREE.InstancedMesh(wallGeometry, wallMaterial, totalWalls)` untuk merender ribuan blok batu hanya dalam 1 Draw Call GPU!
- **Deterministic Seed PRNG:** Gunakan algoritma *Mulberry32* atau *SplitMix32* untuk menghasilkan bilangan acak dari seed string sehingga performa komputasi seed instan (< 5 milidetik).
