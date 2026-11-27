---
name: dialogue-quest-narrative-system
description: "Pohon dialog bercabang (branching dialogue trees), graf misi berbasis node (quest graph), pelacakan objektif, kondisi percabangan reputasi/item, dan event dispatcher naratif."
---

# Dialogue & Quest Narrative System

Skill ini memandu perancangan sistem narasi interaktif game, pohon percakapan bercabang (*Branching Dialogue Trees*), graf misi (*Quest State Machine & DAG*), sistem reputasi faksi, dan pemicu peristiwa (*Cutscene / Scripted Event Dispatcher*).

---

## 1. Kapan Menggunakan Skill Ini
Gunakan skill ini ketika:
- Mengembangkan game RPG, Petualangan, Visual Novel, atau Story-Driven Campaign.
- Membangun dialog NPC dengan pilihan respon ganda yang memiliki konsekuensi (moralitas, percabangan jalan cerita, atau hadiah item).
- Membutuhkan sistem pelacakan quest bertingkat (*Main Quests*, *Side Quests*, *Bounties*) dengan status (Unassigned, Active, Failed, Completed).
- Menghubungkan pembicaraan NPC dengan pemenuhan objektif (*"Kalahkan 5 penjelajah alien"*, *"Bawa 3 kristal titanium"*).

---

## 2. Arsitektur Narasi Berbasis Graf (DAG)

### A. Anatomi Node Dialog
Setiap percakapan tersusun dari simpul (*Dialogue Node*) dengan atribut:
- `nodeId`: ID unik simpul percakapan.
- `speaker`: Nama pembicara (misalnya *"Jenderal ASTRA"*, *"Pedagang Cyber"*).
- `portrait`: Ekspresi wajah atau model 3D hologram.
- `text`: Baris naskah percakapan (mendukung typewriter text effect).
- `audioVoice`: File suara atau synthesizer Web Audio blip.
- `condition`: Fungsi boolean (misalnya `player.hasItem('warp_core')`).
- `options`: Pilihan balasan pemain yang masing-masing mengarah ke `nextNodeId` berikutnya atau memicu `actionEvent`.

### B. Siklus Hidup Misi (Quest State Machine)
Setiap quest bergerak melalui urutan state:
$$\text{LOCKED} \longrightarrow \text{AVAILABLE} \longrightarrow \text{ACTIVE} \longrightarrow \begin{cases} \text{COMPLETED} \longrightarrow \text{CLAIMED} \\ \text{FAILED} \end{cases}$$

---

## 3. Implementasi Kode Nyata (JavaScript / Node-Based Engine)

```javascript
// QuestNarrativeEngine.js
class QuestObjective {
    constructor(id, description, targetAmount = 1) {
        this.id = id;
        this.description = description;
        this.targetAmount = targetAmount;
        this.currentAmount = 0;
        this.isCompleted = false;
    }

    addProgress(amount = 1) {
        this.currentAmount = Math.min(this.targetAmount, this.currentAmount + amount);
        if (this.currentAmount >= this.targetAmount) {
            this.isCompleted = true;
        }
        return this.isCompleted;
    }
}

class Quest {
    constructor(id, title, description, reward = {}) {
        this.id = id;
        this.title = title;
        this.description = description;
        this.reward = reward; // { exp: 500, gold: 200, item: 'plasma_blade' }
        this.state = 'LOCKED'; // AVAILABLE, ACTIVE, COMPLETED, FAILED
        this.objectives = [];
    }

    addObjective(objective) {
        this.objectives.push(objective);
    }

    checkCompletion() {
        const allDone = this.objectives.every(obj => obj.isCompleted);
        if (allDone && this.state === 'ACTIVE') {
            this.state = 'COMPLETED';
            console.log(`[QUEST COMPLETED] Misi selesai: ${this.title}!`);
            return true;
        }
        return false;
    }
}

class DialogueManager {
    constructor() {
        this.dialogueGraph = {};
        this.currentNode = null;
        this.globalVariables = {}; // State dunia, faksi, item
    }

    registerDialogue(nodesArray) {
        nodesArray.forEach(node => {
            this.dialogueGraph[node.id] = node;
        });
    }

    startDialogue(startNodeId, uiCallback) {
        this.currentNode = this.dialogueGraph[startNodeId];
        this.renderNode(uiCallback);
    }

    chooseOption(optionIndex, uiCallback) {
        if (!this.currentNode || !this.currentNode.options[optionIndex]) return;

        const opt = this.currentNode.options[optionIndex];

        // Eksekusi aksi jika ada
        if (opt.action) {
            opt.action(this.globalVariables);
        }

        // Pindah ke node berikutnya atau selesai
        if (opt.nextId && this.dialogueGraph[opt.nextId]) {
            this.currentNode = this.dialogueGraph[opt.nextId];
            this.renderNode(uiCallback);
        } else {
            // Akhir dialog
            this.currentNode = null;
            uiCallback({ endOfDialogue: true });
        }
    }

    renderNode(uiCallback) {
        if (!this.currentNode) return;

        // Filter opsi berdasarkan syarat kondisi
        const visibleOptions = this.currentNode.options.filter(opt => {
            if (!opt.condition) return true;
            return opt.condition(this.globalVariables);
        });

        uiCallback({
            speaker: this.currentNode.speaker,
            text: this.currentNode.text,
            options: visibleOptions.map((o, idx) => ({ text: o.text, originalIndex: idx }))
        });
    }
}

// Contoh Data Percakapan
const starbaseDialogue = [
    {
        id: "NODE_START",
        speaker: "Komodor Anton (ASTRA Command)",
        text: "Salam hormat, Komandan DAFFA. Sektor Prometheus sedang diserang armada Alien Dreadnought.",
        options: [
            { text: "Siapkan Starfighter MK-V, saya akan musnahkan mereka.", nextId: "NODE_ACCEPT" },
            { text: "Apa imbalan yang disediakan Komando Tinggi?", nextId: "NODE_REWARD" },
            { text: "Beri saya waktu bersiap.", nextId: "NODE_LEAVE" }
        ]
    },
    {
        id: "NODE_REWARD",
        speaker: "Komodor Anton",
        text: "Komando menyediakan 10.000 Kredit Galaktik dan Modul Railgun Overdrive untuk pesawat tempur Anda.",
        options: [
            { text: "Tawaran diterima. Misi saya ambil!", nextId: "NODE_ACCEPT" },
            { text: "Saya perlu pertimbangkan lagi.", nextId: "NODE_LEAVE" }
        ]
    },
    {
        id: "NODE_ACCEPT",
        speaker: "Komodor Anton",
        text: "Bagus! Sistem peluncuran hanggar telah dibuka. Semoga bintang memandu kemenangan Komandan!",
        options: [
            {
                text: "Meluncur sekarang! [Mulai Misi]",
                nextId: null,
                action: (vars) => { vars['quest_started'] = true; }
            }
        ]
    },
    {
        id: "NODE_LEAVE",
        speaker: "Komodor Anton",
        text: "Jangan terlalu lama, Komandan. Waktu adalah kemewahan yang tidak kita miliki.",
        options: [
            { text: "[Tutup Komunikasi]", nextId: null }
        ]
    }
];
```

---

## 4. Panduan Optimasi Workstation Komandan
- **Typewriter Effect Ringan:**
  - Efek teks mengetik huruf per huruf (*typewriter animation*) harus menggunakan `requestAnimationFrame` atau akumulator delta time, bukan ratusan `setTimeout` terpisah yang dapat membebani thread JavaScript.
- **Keyboard 60% Navigation:**
  - Dukung pemilihan respon dialog dengan tombol angka `1`, `2`, `3`, `4` (baris angka atas) atau tombol panah/WASD + `Enter` / `Spasi`. Tanpa numpad.
