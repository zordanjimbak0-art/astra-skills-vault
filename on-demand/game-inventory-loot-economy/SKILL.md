---
name: game-inventory-loot-economy
description: "Sistem inventaris grid (Diablo/Resident Evil), tingkatan kelangkaan item (rarity tiers), tabel drop berbobot, slot perlengkapan, pembuatan modifikasi affix/prefix, dan penyeimbangan ekonomi game."
---

# Game Inventory, Loot & Economy System

Skill ini memandu arsitektur pembuatan sistem inventaris, penjarahan (*loot drop tables*), tingkatan kelangkaan (*item rarity tiers*), sistem slot perlengkapan (*equipment paperdoll*), dan balancing ekonomi dalam game RPG, Survival, Roguelike, dan Shooter.

---

## 1. Kapan Menggunakan Skill Ini
Gunakan skill ini ketika:
- Membangun sistem inventaris berbasis slot kuantitas (Minecraft) atau grid dimensional multisel $W \times H$ (Diablo, Resident Evil, Escape from Tarkov).
- Membutuhkan sistem loot acak berbobot (*weighted random loot drop*) dengan tingkat kelangkaan (Common, Rare, Epic, Legendary).
- Menerapkan modifier affixes (Prefix + Suffix) pada senjata (seperti *"Blazing Broadsword of the Titan"*).
- Menyeimbangkan mata uang game (*gold sink*, inflasi merchant, biaya perbaikan, dan harga crafting).

---

## 2. Struktur Data & Arsitektur

### A. Item Data Definition (Schema)
Setiap item dalam game direpresentasikan oleh blueprint data terstruktur:
- `id`: Identifier unik string (`item_plasma_cannon_mk2`).
- `name`: Nama tampilan.
- `rarity`: COMMON (Putih), UNCOMMON (Hijau), RARE (Biru), EPIC (Ungu), LEGENDARY (Oranye).
- `slotType`: WEAPON, HEAD, CHEST, SHIELD, ACCESSORY, CONSUMABLE.
- `width`, `height`: Dimensi grid (untuk inventaris Tetris-style).
- `stats`: Kamus nilai atribut (Damage, Armor, FireRate, CritChance).
- `affixes`: Daftar modifier atribut prosedural.

### B. Weighted Loot Table Algorithm
Menentukan item yang dijatuhkan musuh berdasarkan bobot probabilitas:
$$\text{P}(item_i) = \frac{\text{Weight}_i}{\sum_{k} \text{Weight}_k}$$

---

## 3. Implementasi Kode Nyata (JavaScript / ES6 Modern)

```javascript
// InventoryEconomySystem.js
const Rarity = {
    COMMON: { name: 'Biasa', color: '#94a3b8', mult: 1.0, weight: 600 },
    RARE: { name: 'Langka', color: '#38bdf8', mult: 1.4, weight: 250 },
    EPIC: { name: 'Epik', color: '#c084fc', mult: 1.9, weight: 110 },
    LEGENDARY: { name: 'Legendaris', color: '#fbbf24', mult: 2.8, weight: 40 }
};

class Item {
    constructor(baseConfig, rarity = Rarity.COMMON) {
        this.id = baseConfig.id + "_" + Math.random().toString(36).substr(2, 6);
        this.name = baseConfig.name;
        this.type = baseConfig.type; // 'WEAPON', 'SHIELD', 'CONSUMABLE'
        this.w = baseConfig.w || 1;
        this.h = baseConfig.h || 1;
        this.rarity = rarity;
        this.value = Math.round(baseConfig.baseValue * rarity.mult);
        this.stats = {};

        for (let stat in baseConfig.baseStats) {
            this.stats[stat] = Math.round(baseConfig.baseStats[stat] * rarity.mult);
        }
    }
}

class InventoryGrid {
    constructor(cols = 8, rows = 5) {
        this.cols = cols;
        this.rows = rows;
        this.grid = Array(rows).fill(null).map(() => Array(cols).fill(null));
        this.items = []; // List of { item, x, y }
    }

    canPlace(item, startX, startY) {
        if (startX < 0 || startY < 0 || startX + item.w > this.cols || startY + item.h > this.rows) {
            return false;
        }
        for (let r = startY; r < startY + item.h; r++) {
            for (let c = startX; c < startX + item.w; c++) {
                if (this.grid[r][c] !== null) return false;
            }
        }
        return true;
    }

    addItem(item, targetX = null, targetY = null) {
        // Jika koordinat spesifik ditentukan
        if (targetX !== null && targetY !== null) {
            if (this.canPlace(item, targetX, targetY)) {
                this.occupy(item, targetX, targetY);
                return true;
            }
            return false;
        }

        // Auto-placement: Cari ruang kosong pertama
        for (let r = 0; r <= this.rows - item.h; r++) {
            for (let c = 0; c <= this.cols - item.w; c++) {
                if (this.canPlace(item, c, r)) {
                    this.occupy(item, c, r);
                    return true;
                }
            }
        }
        return false; // Inventaris penuh
    }

    occupy(item, x, y) {
        for (let r = y; r < y + item.h; r++) {
            for (let c = x; c < x + item.w; c++) {
                this.grid[r][c] = item.id;
            }
        }
        this.items.push({ item, x, y });
    }

    removeItem(itemId) {
        const idx = this.items.findIndex(entry => entry.item.id === itemId);
        if (idx === -1) return null;

        const { item, x, y } = this.items[idx];
        for (let r = y; r < y + item.h; r++) {
            for (let c = x; c < x + item.w; c++) {
                this.grid[r][c] = null;
            }
        }
        this.items.splice(idx, 1);
        return item;
    }
}

// Loot Drop Engine
class LootTable {
    constructor() {
        this.entries = [];
    }

    addEntry(baseItemConfig, weight) {
        this.entries.push({ baseItemConfig, weight });
    }

    rollDrop(magicFindMultiplier = 1.0) {
        // 1. Tentukan Item Dasar
        const totalItemWeight = this.entries.reduce((sum, e) => sum + e.weight, 0);
        let roll = Math.random() * totalItemWeight;
        let selectedBase = this.entries[0].baseItemConfig;

        for (let entry of this.entries) {
            if (roll <= entry.weight) {
                selectedBase = entry.baseItemConfig;
                break;
            }
            roll -= entry.weight;
        }

        // 2. Tentukan Rarity
        const rarities = [Rarity.LEGENDARY, Rarity.EPIC, Rarity.RARE, Rarity.COMMON];
        let totalRarityWeight = 0;
        const adjustedWeights = rarities.map(r => {
            let w = r.weight;
            if (r !== Rarity.COMMON) w *= magicFindMultiplier;
            totalRarityWeight += w;
            return { rarity: r, weight: w };
        });

        let rRoll = Math.random() * totalRarityWeight;
        let selectedRarity = Rarity.COMMON;
        for (let aw of adjustedWeights) {
            if (rRoll <= aw.weight) {
                selectedRarity = aw.rarity;
                break;
            }
            rRoll -= aw.weight;
        }

        return new Item(selectedBase, selectedRarity);
    }
}
```

---

## 4. Panduan Optimasi Workstation Komandan
- **UI Serialization (Save File):**
  - Simpan hanya array ringkas JSON: `[{id: "laser_mk1", x: 0, y: 0, r: "EPIC"}]`. Hindari menyimpan seluruh object graph ke LocalStorage/disk untuk mencegah memori membengkak.
- **Keyboard 60% Friendly:**
  - Sediakan shortcut cepat: Tekan `Tab` untuk Buka/Tutup Inventaris, `E` untuk Pakai/Lengkapi (*Quick Equip*), dan `X` untuk Buang (*Drop*). Tanpa tombol numpad atau fungsi F1-F12.
