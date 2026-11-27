---
name: game-ai-behavior-tree-fsm
description: "Perancangan kecerdasan buatan AI musuh game, Finite State Machine (FSM), Behavior Tree, deteksi target cone, dan logika bos bertahap."
---

# 🤖 Game AI: Behavior Trees, Hierarchical FSM & Combat Logic

Modul keahlian komprehensif ini membekali agen AI arsitektur **DAFFA AI / ASTRA** dengan kapasitas rekayasa kecerdasan buatan (Game AI) untuk agen musuh, skuadron tempur antariksa, dan bos bertahap (*multi-phase bosses*). Memadukan keandalan hierarki *Behavior Tree (BT)* untuk pengambilan keputusan taktis dan *Finite State Machine (FSM)* untuk kontrol makro tingkat tinggi.

---

## 1. Deskripsi
Game AI yang baik bukanlah sekadar algoritma pencari rute optimal, melainkan sistem peniru perilaku cerdas yang responsif, menantang, dan menghibur bagi pemain:
- **Hierarchical Finite State Machine (HFSM):** Mengatur kondisi makro entitas (`PATROL`, `ALERT`, `COMBAT_ENGAGE`, `FLEE_COVER`, `BOSS_BERSERK`).
- **Behavior Tree Architecture:** Menjalankan evaluasi percabangan modular menggunakan simpul komposit (*Selector, Sequence, Parallel*), dekorator (*Inverter, Cooldown*), dan daun aksi/kondisi (*Action, Condition*) dengan status `SUCCESS`, `FAILURE`, dan `RUNNING`.
- **Target Detection & Sensory Cones:** Kalkulasi matematis bidang pandang kerucut (*Field of View / FOV Cone*) menggunakan dot product vektor orientasi dan raycast *Line of Sight (LoS)*.
- **Dynamic Difficulty & Combat Token System:** Pengendali antrean serangan kolektif agar musuh tidak mengeroyok pemain sekaligus tanpa jeda reaksi.

---

## 2. Kapan Menggunakan
- Mengembangkan perilaku tempur musuh drone, mech sci-fi, atau alien raider yang dapat mencari perlindungan, mengapit (*flanking*), dan menembak proyektil.
- Mendesain pertarungan bos multi-tahap (contoh: Fase 1 perisai energi aktif, Fase 2 badai misil membabi buta, Fase 3 pertarungan jarak dekat).
- Mengontrol perilaku formasi skuadron kapal (*flocking / boids behavior*) di luar angkasa.
- Menggantikan logika `if-else` bercabang rumit (*spaghetti code*) menjadi struktur pohon pohon perilaku modular yang mudah diuji dan diperluas.

---

## 3. Prosedur & Alur Kerja
1. **Perancangan Blackboard Shared Memory:**
   - Siapkan objek `Blackboard` bersama untuk setiap agen yang menyimpan data: `targetEntity`, `lastKnownTargetPosition`, `healthRatio`, `ammoCount`, `distanceToTarget`.
2. **Kalkulasi Sensorik Sudut Pandang (Vision Cone Sensor):**
   - Vektor dari AI ke target: $\vec{D} = \vec{P}_{\text{target}} - \vec{P}_{\text{ai}}$.
   - Periksa jarak: $\|\vec{D}\| \le \text{VisionRadius}$.
   - Periksa sudut pandang: $\cos(\theta) = \frac{\vec{F}_{\text{ai}} \cdot \vec{D}}{\|\vec{D}\|} \ge \cos(\frac{\text{FOV}}{2})$.
3. **Penyusunan Pohon Perilaku (BT Execution Loop):**
   - Node `Selector` (Fallback): Mencoba anak pertama; jika sukses, berhenti. Digunakan untuk prioritas (cth: Coba Sembuh $\to$ Coba Serang $\to$ Patroli).
   - Node `Sequence`: Menjalankan semua anak berurutan; jika salah satu gagal, seluruh urutan gagal (cth: Lihat Musuh $\to$ Dekati $\to$ Tembak).
4. **Integrasi Sistem Token Tempur (Combat Tokens):**
   - AI Coordinator membagikan sejumlah token terbatas (misal: 2 token menembak). Agen AI hanya boleh meluncurkan serangan jika berhasil mengklaim token.
5. **Steering Behaviors & Kinematika:**
   - Kombinasikan gaya kemudi *Seek*, *Flee*, *Arrive*, dan *Obstacle Avoidance* untuk pergerakan halus tanpa tersangkut di dinding.

---

## 4. Implementasi Kode Nyata (Complete Behavior Tree & Enemy Combat Controller in JavaScript)

Berikut implementasi modular Behavior Tree lengkap dan AI Controller musuh sci-fi siap pakai:

```javascript
// --- 1. CORE BEHAVIOR TREE ENGINE ---
export const NodeStatus = {
  SUCCESS: 'SUCCESS',
  FAILURE: 'FAILURE',
  RUNNING: 'RUNNING'
};

export class BTNode {
  tick(blackboard) {
    throw new Error('tick() must be implemented');
  }
}

// Composite: Selector (OR Logic - Prioritas Pertama yang Berhasil)
export class SelectorNode extends BTNode {
  constructor(children = []) {
    super();
    this.children = children;
  }
  tick(blackboard) {
    for (const child of this.children) {
      const status = child.tick(blackboard);
      if (status !== NodeStatus.FAILURE) {
        return status;
      }
    }
    return NodeStatus.FAILURE;
  }
}

// Composite: Sequence (AND Logic - Jalankan Berurutan Hingga Akhir)
export class SequenceNode extends BTNode {
  constructor(children = []) {
    super();
    this.children = children;
  }
  tick(blackboard) {
    for (const child of this.children) {
      const status = child.tick(blackboard);
      if (status !== NodeStatus.SUCCESS) {
        return status;
      }
    }
    return NodeStatus.SUCCESS;
  }
}

// Leaf: Condition (Pemeriksaan Boolean Logika)
export class ConditionNode extends BTNode {
  constructor(predicateFn) {
    super();
    this.predicateFn = predicateFn;
  }
  tick(blackboard) {
    return this.predicateFn(blackboard) ? NodeStatus.SUCCESS : NodeStatus.FAILURE;
  }
}

// Leaf: Action (Eksekusi Perilaku Fisik / Gameplay)
export class ActionNode extends BTNode {
  constructor(actionFn) {
    super();
    this.actionFn = actionFn;
  }
  tick(blackboard) {
    return this.actionFn(blackboard);
  }
}

// --- 2. ENEMY SCI-FI COMBAT CONTROLLER ---
export class SciFiEnemyAI {
  constructor(mesh, playerTarget) {
    this.mesh = mesh; // Objek 3D (Three.js Object3D)
    this.player = playerTarget;
    this.attackCooldown = 0.0;
    this.visionRadius = 25.0;
    this.visionAngleCos = Math.cos(THREE.MathUtils.degToRad(60.0)); // 120 derajat FOV

    // Blackboard Context Data
    this.bb = {
      ai: this,
      target: playerTarget,
      isTargetVisible: false,
      distToTarget: 999,
      canAttack: false
    };

    this.tree = this.buildBehaviorTree();
  }

  buildBehaviorTree() {
    // Tree:
    // Root (Selector)
    // ├── Sequence (Combat Attack)
    // │   ├── Condition: Target Terdeteksi di FOV
    // │   ├── Condition: Dalam Jangkauan Tembak (< 18 unit)
    // │   └── Action: Menembak Senjata Plasma
    // ├── Sequence (Kejar Target)
    // │   ├── Condition: Target Terdeteksi di FOV
    // │   └── Action: Maju Menuju Target
    // └── Action: Patroli Waspada (Idle Look Around)
    return new SelectorNode([
      new SequenceNode([
        new ConditionNode((bb) => bb.isTargetVisible),
        new ConditionNode((bb) => bb.distToTarget <= 18.0 && bb.ai.attackCooldown <= 0.0),
        new ActionNode((bb) => {
          bb.ai.firePlasmaWeapon();
          bb.ai.attackCooldown = 1.5; // Reset cooldown 1.5s
          return NodeStatus.SUCCESS;
        })
      ]),
      new SequenceNode([
        new ConditionNode((bb) => bb.isTargetVisible),
        new ActionNode((bb) => {
          bb.ai.steerTowards(bb.target.position, 0.08);
          return NodeStatus.RUNNING;
        })
      ]),
      new ActionNode((bb) => {
        bb.ai.mesh.rotation.y += 0.01; // Rotasi radar patroli
        return NodeStatus.SUCCESS;
      })
    ]);
  }

  updateSensors() {
    const aiPos = this.mesh.position;
    const targetPos = this.player.position;

    const dirX = targetPos.x - aiPos.x;
    const dirZ = targetPos.z - aiPos.z;
    this.bb.distToTarget = Math.sqrt(dirX * dirX + dirZ * dirZ);

    if (this.bb.distToTarget > this.visionRadius) {
      this.bb.isTargetVisible = false;
      return;
    }

    // Normalisasi vektor arah ke target
    const normDirX = dirX / this.bb.distToTarget;
    const normDirZ = dirZ / this.bb.distToTarget;

    // Vektor orientasi hadap depan AI
    const forwardX = -Math.sin(this.mesh.rotation.y);
    const forwardZ = -Math.cos(this.mesh.rotation.y);

    // Dot product untuk menentukan apakah target berada dalam kerucut sudut pandang (FOV)
    const dot = (forwardX * normDirX) + (forwardZ * normDirZ);
    this.bb.isTargetVisible = dot >= this.visionAngleCos;
  }

  steerTowards(targetPos, speed) {
    const angle = Math.atan2(targetPos.x - this.mesh.position.x, targetPos.z - this.mesh.position.z);
    this.mesh.rotation.y = angle;
    this.mesh.position.x += Math.sin(angle) * speed;
    this.mesh.position.z += Math.cos(angle) * speed;
  }

  firePlasmaWeapon() {
    console.log(`[AI Combat] Enemy ${this.mesh.id} FIRED PLASMA at target!`);
  }

  update(delta) {
    if (this.attackCooldown > 0) {
      this.attackCooldown -= delta;
    }
    this.updateSensors();
    this.tree.tick(this.bb);
  }
}
```

---

## 5. Panduan Optimasi untuk Komandan DAFFA (Hardware: Ryzen 5 5600 + RX 580 4GB)

### Pemanfaatan Multi-Threading & Time-Slicing pada Ryzen 5 5600:
- **AI Tick Interleaving (Staggered Scheduling):** Jangan mengeksekusi `tree.tick()` dan raycast pandangan untuk seluruh 100 musuh di setiap frame (60 FPS).
- Terapkan **Time-Slicing 10–20 Hz**: Bagi pasukan musuh ke dalam 4 grup rotasi (`if (frame % 4 === enemy.id % 4)`). Mata manusia tidak dapat membedakan jeda reaksi AI antara 16ms dan 50ms, namun teknik ini memangkas beban CPU Ryzen 5 5600 hingga **75%**.
- **Pemanfaatan Web Worker / Multi-Core:** Pindahkan kalkulasi jalur (*A* Pathfinding / Navmesh search*) ke Web Worker terpisah memanfaatkan 12 thread prosesor Ryzen 5 5600 agar main render loop tetap mengunci 144 FPS pada GPU RX 580.

### Frustum AI Culling & Level of Detail (AI LOD):
- Jika agen musuh berada di luar frustum kamera dan berjarak lebih dari 80 unit dari pemain, beralihlah ke **Low-Detail Mode**: Nonaktifkan raycast Line-of-Sight dan Behavior Tree kompleks; cukup update posisi interpolasi kasaran.
- Ini membebaskan GPU RX 580 dari render instruksi berlebih dan menjaga kestabilan *frame pacing* (menghilangkan stutter 1% low FPS).

---

## 6. Best Practices
1. **Telegraphing Attack Intent:** Selalu sediakan status peringatan visual atau audio (misal: garis laser bidik berubah merah selama 0.5 detik atau suara *charging hum*) sebelum AI menembak. Ini memberikan jendela waktu taktis bagi pemain untuk menghindar atau mengaktifkan perisai energi.
2. **Dynamic Combat Coordinator:** Batasi jumlah musuh penyerang simultan maksimal 2–3 agen pada satu waktu. Musuh lain yang mengepung harus berpura-pura mengancam atau mengambil posisi mengapit (*flank positioning*) tanpa menembak.
3. **Pemberian Toleransi Sudut Pandang:** Berikan jeda waktu reaksi 0.2–0.4 detik saat pemain pertama kali masuk ke kerucut pandangan musuh sebelum musuh menyadari keberadaan pemain (*Alert Reaction Delay*).

---

## 7. Referensi Tools
- **BehaviorTree.CPP:** Pustaka standar industri untuk arsitektur Behavior Tree modern.
- **Yarn Spinner / Fungus:** Perancangan dialog dan alur naratif dinamis.
- **Recast & Detour:** Engine pembuatan Navigation Mesh (NavMesh) otomatis untuk navigasi 3D.
- **Three.js Yuka Game AI Engine:** Pustaka steering behaviors dan fsm terintegrasi WebGL.
