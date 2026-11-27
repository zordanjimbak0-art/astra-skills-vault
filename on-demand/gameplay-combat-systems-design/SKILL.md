---
name: gameplay-combat-systems-design
description: "Perancangan sistem pertarungan aksi game, hitbox/hurtbox presisi, combo chains, frame data, invulnerability frames (i-frames), poise/stagger, parry timing, dan dampak visual audio (hitstop)."
---

# Gameplay Combat Systems Design

Skill ini memandu perancangan dan implementasi sistem pertarungan aksi (*action combat system*) real-time berstandar industri untuk game 2D, 2.5D, maupun 3D (genre Hack & Slash, Souls-like, Brawler, atau Space Combat).

---

## 1. Kapan Menggunakan Skill Ini
Gunakan skill ini ketika:
- Merancang mekanika pertempuran jarak dekat (*melee combat*) atau jarak jauh (*ranged combat*).
- Membangun deteksi benturan berbasis volume fisik (*hitbox* vs *hurtbox*), bukan sekadar raycast sederhana.
- Menyusun sistem combo bercabang (*combo branch tree*), input buffering, dan animasi cancel.
- Mengatur jendela parry, tangkisan (*block*), daya tahan henti (*poise/stagger*), dan *invulnerability frames* (i-frames) saat menghindar (*dodge roll*).
- Menghadirkan feedback dampak benturan yang memuaskan (*game feel*): *hitstop/freeze frame*, *screen shake*, partikel percikan, dan audio *crunch*.

---

## 2. Komponen Inti Arsitektur Pertarungan

### A. Anatomi Frame Data Tempur
Setiap gerakan serangan dibagi menjadi 3 fase mutlak:
1. **Startup (Antisipasi):** Frame awal sebelum serangan aktif. Pemain dapat di-interrupt atau melakukan feint.
2. **Active (Jendela Kerusakan):** Frame di mana hitbox menghasilkan kerusakan saat bertabrakan dengan hurtbox lawan.
3. **Recovery (Pemulihan):** Frame pasca-serangan sebelum karakter kembali ke status *Idle*. Pemain rentan terhadap counter-attack, kecuali melakukan *dash cancel* atau melanjutkan ke serangan combo berikutnya.

### B. Hitbox vs Hurtbox
- **Hurtbox:** Volume pendeteksi tubuh karakter yang siap menerima kerusakan. Biasanya mengikuti tulang rig karakter.
- **Hitbox:** Volume senjata/proyektil yang hanya aktif selama fase *Active*. Wajib memiliki ID unik per serangan agar tidak menghasilkan *multi-hit* tak terduga pada musuh yang sama dalam 1 ayunan.

### C. Hitstop & Camera Impact (Juice / Game Feel)
- **Hitstop (Freeze Frame):** Menghentikan animasi penyerang dan korban selama 2–6 frame saat benturan terjadi. Ini memberikan bobot benturan yang nyata.
- **Directional Pushback:** Mendorong korban menjauh searah vektor serangan.

---

## 3. Implementasi Kode Nyata (JavaScript / Three.js / WebGL)

```javascript
// CombatSystem.js - Production-Ready Melee & Combat Engine
class AttackDefinition {
    constructor(config) {
        this.name = config.name || "Slash_Light";
        this.damage = config.damage || 25;
        this.poiseDamage = config.poiseDamage || 15;
        this.startupFrames = config.startupFrames || 6;
        this.activeFrames = config.activeFrames || 4;
        this.recoveryFrames = config.recoveryFrames || 10;
        this.hitstopDuration = config.hitstopDuration || 4; // Frames
        this.cameraShake = config.cameraShake || 0.25;
        this.comboNext = config.comboNext || null;
    }
}

class CombatEntity {
    constructor(mesh, maxHp = 100, maxPoise = 50) {
        this.mesh = mesh;
        this.maxHp = maxHp;
        this.hp = maxHp;
        this.maxPoise = maxPoise;
        this.poise = maxPoise;
        this.state = 'IDLE'; // IDLE, ATTACKING, ROLLING, STAGGERED, DEAD
        this.currentAttack = null;
        this.attackFrame = 0;
        this.inputBuffer = null;
        this.iFrames = 0;
        this.hitstopTimer = 0;
        this.hitTargets = new Set(); // Mencegah multi-hit pada serangan yang sama
    }

    triggerAttack(attackDef) {
        if (this.state === 'ROLLING' || this.state === 'STAGGERED' || this.state === 'DEAD') return;
        
        // Membuka combo chain jika sedang di fase recovery
        if (this.state === 'ATTACKING') {
            const isRecovery = this.attackFrame > (this.currentAttack.startupFrames + this.currentAttack.activeFrames);
            if (isRecovery && this.currentAttack.comboNext) {
                this.inputBuffer = this.currentAttack.comboNext;
            }
            return;
        }

        this.state = 'ATTACKING';
        this.currentAttack = attackDef;
        this.attackFrame = 0;
        this.hitTargets.clear();
    }

    triggerDodgeRoll() {
        if (this.state === 'DEAD' || this.state === 'STAGGERED') return;
        this.state = 'ROLLING';
        this.iFrames = 12; // 12 frame kebal (i-frame) pada 60 FPS (~0.2 detik)
        setTimeout(() => {
            if (this.state === 'ROLLING') this.state = 'IDLE';
        }, 350);
    }

    takeDamage(attacker, attackDef, hitPos) {
        // Cek i-frames
        if (this.iFrames > 0) {
            console.log("[COMBAT] Serangan dihindari via i-Frames!");
            return false;
        }

        // Terapkan damage & poise
        this.hp = Math.max(0, this.hp - attackDef.damage);
        this.poise -= attackDef.poiseDamage;

        // Picu Hitstop pada kedua belah pihak
        attacker.hitstopTimer = attackDef.hitstopDuration;
        this.hitstopTimer = attackDef.hitstopDuration;

        // Cek Stagger
        if (this.poise <= 0) {
            this.state = 'STAGGERED';
            this.poise = this.maxPoise;
            setTimeout(() => {
                if (this.state === 'STAGGERED') this.state = 'IDLE';
            }, 800); // 0.8 detik stun
        }

        if (this.hp <= 0) {
            this.state = 'DEAD';
        }

        return true;
    }

    update(targetEntities = [], onHitCallback = null) {
        if (this.iFrames > 0) this.iFrames--;
        
        // Tangani Hitstop (jika aktif, lewati update animasi frame ini)
        if (this.hitstopTimer > 0) {
            this.hitstopTimer--;
            return;
        }

        if (this.state === 'ATTACKING' && this.currentAttack) {
            this.attackFrame++;
            const startActive = this.currentAttack.startupFrames;
            const endActive = startActive + this.currentAttack.activeFrames;
            const total = endActive + this.currentAttack.recoveryFrames;

            // Fase Aktif: Uji tabrakan Hitbox
            if (this.attackFrame >= startActive && this.attackFrame <= endActive) {
                targetEntities.forEach(target => {
                    if (target !== this && !this.hitTargets.has(target) && target.state !== 'DEAD') {
                        const dist = this.mesh.position.distanceTo(target.mesh.position);
                        if (dist < 3.2) { // Jarak jangkauan serang
                            this.hitTargets.add(target);
                            const wasHit = target.takeDamage(this, this.currentAttack, target.mesh.position);
                            if (wasHit && onHitCallback) {
                                onHitCallback(target, this.currentAttack);
                            }
                        }
                    }
                });
            }

            // Transisi combo dari input buffer saat masuk recovery
            if (this.attackFrame > endActive && this.inputBuffer) {
                const nextAtk = this.inputBuffer;
                this.inputBuffer = null;
                this.triggerAttack(nextAtk);
                return;
            }

            // Selesai seluruh fase serangan
            if (this.attackFrame >= total) {
                this.state = 'IDLE';
                this.currentAttack = null;
                this.attackFrame = 0;
            }
        }
    }
}
```

---

## 4. Panduan Optimasi Workstation Komandan
- **Hardware (Ryzen 5 5600 + RX 580):**
  - Hitbox detection sebaiknya menggunakan *Broadphase* (AABB / Bounding Sphere) sebelum melakukan uji geometri rinci OBB (*Oriented Bounding Box*). Ini memastikan performa stabil 144+ FPS bahkan saat melawan 100+ entitas sekaligus.
- **Keyboard 60% Ergonomic Mapping:**
  - Jauhkan kontrol tempur dari F1-F12 dan numpad.
  - Gunakan `Mouse Kiri` (Light Attack), `Mouse Kanan` (Heavy / Special Attack), `Spasi` (Dodge Roll / i-Frame), dan `Q` / `E` / `F` (Parry / Ability) yang nyaman dijangkau tangan kiri Komandan.
