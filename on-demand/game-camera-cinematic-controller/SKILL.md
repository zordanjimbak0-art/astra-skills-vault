---
name: game-camera-cinematic-controller
description: "Pengontrol kamera 3D canggih (third-person chase, cockpit, orbit, lock-on framing), pegas inersia lerp, pencegahan tabrakan dinding geometri (occlusion raycast), FOV kick dinamis, dan screen shake multi-frekuensi."
---

# Game Camera & Cinematic Controller

Skill ini memandu perancangan dan rekayasa pengontrol kamera 3D (*Camera Controller*) sinematik berstandar industri game aksi/kendaraan modern (seperti Ace Combat, Dark Souls, God of War, dan GTA).

---

## 1. Kapan Menggunakan Skill Ini
Gunakan skill ini ketika:
- Membangun kamera *Third-Person Chase* yang mengikuti karakter/kendaraan dengan peredam pegas inersia (*spring-damper lerp*).
- Menghindari masalah kamera menembus dinding (*camera clipping / geometry occlusion* via sphere-casting atau raycasting).
- Menerapkan *Lock-On Targeting Framing* (kamera otomatis menjaga pemain dan musuh tetap berada di dalam frame layar secara dramatis).
- Menghadirkan efek sinematik kecepatan tinggi: *Dynamic FOV Kick* saat berakselerasi/boost dan getaran kamera (*Trauma-based Screen Shake*).
- Transisi halus antar mode kamera (Kamera Punggung, Kokpit/FPS, Kamera Bebas/Orbit).

---

## 2. Rumus Matematika Kamera Game

### A. Damped Spring Lerp (Kamera Elastis)
Untuk mencegah kamera kaku dan patah-patah:
$$\vec{C}_{\text{current}} = \operatorname{lerp}(\vec{C}_{\text{current}}, \vec{C}_{\text{target}}, 1 - e^{-\lambda \cdot \Delta t})$$
Di mana $\lambda$ adalah koefisien ketahanan pegas.

### B. Trauma-Based Screen Shake
Sistem getaran kamera modern tidak menggunakan angka random murni yang kasar, melainkan nilai *Trauma* $T \in [0, 1]$ yang dipangkatkan dan dikalikan dengan Simplex/Perlin Noise:
$$\text{Offset}_X = \text{MaxAngle} \times T^2 \times \operatorname{Noise}(t \times \text{freq})$$
$$\text{Offset}_Y = \text{MaxAngle} \times T^2 \times \operatorname{Noise}(t \times \text{freq} + 100)$$

---

## 3. Implementasi Kode Nyata (Three.js / JavaScript)

```javascript
// CinematicCameraController.js - AAA 3D Camera Rig
class CinematicCameraRig {
    constructor(camera, targetEntity, scene) {
        this.camera = camera;
        this.target = targetEntity; // Objek yang diikuti (misal: Pesawat Komandan)
        this.scene = scene;

        // Mode Kamera: 'CHASE', 'COCKPIT', 'LOCK_ON'
        this.mode = 'CHASE';

        // Offset Posisi (Relatif terhadap Target)
        this.chaseOffset = new THREE.Vector3(0, 3.8, 16.5); // Atas 3.8, Mundur 16.5
        this.cockpitOffset = new THREE.Vector3(0, 0.7, -0.3);

        // Dynamic Field of View
        this.baseFov = 60.0;
        this.currentFov = 60.0;

        // Trauma Screen Shake System
        this.trauma = 0.0;
        this.traumaDecay = 0.92;
        this.shakeFrequency = 24.0;

        // Raycaster untuk Anti-Clipping Dinding
        this.raycaster = new THREE.Raycaster();
        this.collisionObjects = []; // Objek lingkungan / asteroid
    }

    addTrauma(amount) {
        this.trauma = Math.min(1.0, this.trauma + amount);
    }

    update(dt = 0.016, speedFactor = 0, lockOnTargetPos = null) {
        // 1. Decay Screen Shake Trauma
        this.trauma = Math.max(0, this.trauma * this.traumaDecay);
        const shakeIntensity = this.trauma * this.trauma; // Pangkat 2 untuk kurva dramatis
        const time = Date.now() * 0.001 * this.shakeFrequency;

        const shakeX = (Math.sin(time) + Math.sin(time * 2.3)) * 0.5 * shakeIntensity * 0.7;
        const shakeY = (Math.cos(time * 1.5) + Math.cos(time * 3.1)) * 0.5 * shakeIntensity * 0.7;

        // 2. Kalkulasi Posisi Berdasarkan Mode
        if (this.mode === 'CHASE') {
            // Posisi ideal di belakang target
            const idealPos = this.target.position.clone();
            const rotMatrix = new THREE.Matrix4().extractRotation(this.target.matrixWorld);
            const rotatedOffset = this.chaseOffset.clone().applyMatrix4(rotMatrix);
            idealPos.add(rotatedOffset);

            // Deteksi Tabrakan Kamera (Anti-Clipping Raycast)
            if (this.collisionObjects.length > 0) {
                const targetCenter = this.target.position.clone();
                const camDir = new THREE.Vector3().subVectors(idealPos, targetCenter).normalize();
                const dist = this.target.position.distanceTo(idealPos);

                this.raycaster.set(targetCenter, camDir);
                const hits = this.raycaster.intersectObjects(this.collisionObjects, false);

                if (hits.length > 0 && hits[0].distance < dist) {
                    // Pindahkan kamera maju di depan objek penghalang
                    idealPos.copy(hits[0].point).sub(camDir.clone().multiplyScalar(0.5));
                }
            }

            // Damped Spring Smoothing (Lerp)
            this.camera.position.lerp(idealPos, 0.14);

            // Titik Pandang (Look-At)
            if (lockOnTargetPos && this.mode === 'LOCK_ON') {
                // Kamera membidik titik tengah antara pemain dan sasaran
                const midPoint = new THREE.Vector3().addVectors(this.target.position, lockOnTargetPos).multiplyScalar(0.5);
                this.camera.lookAt(midPoint);
            } else {
                const lookTarget = this.target.position.clone();
                // Antisipasi moncong kapal
                const forwardOffset = new THREE.Vector3(0, 0.5, -45).applyMatrix4(rotMatrix);
                lookTarget.add(forwardOffset);
                this.camera.lookAt(lookTarget);
            }

            // Dynamic FOV Warp (Sensasi Kecepatan)
            const targetFov = this.baseFov + speedFactor * 12.0;
            this.currentFov += (targetFov - this.currentFov) * 0.1;
            this.camera.fov = this.currentFov;
            this.camera.updateProjectionMatrix();

        } else if (this.mode === 'COCKPIT') {
            // Kamera menempel tepat di kokpit
            const rotMatrix = new THREE.Matrix4().extractRotation(this.target.matrixWorld);
            const pos = this.target.position.clone().add(this.cockpitOffset.clone().applyMatrix4(rotMatrix));
            this.camera.position.copy(pos);

            const look = this.target.position.clone().add(new THREE.Vector3(0, 0, -80).applyMatrix4(rotMatrix));
            this.camera.lookAt(look);
        }

        // Terapkan Offset Screen Shake
        this.camera.position.x += shakeX;
        this.camera.position.y += shakeY;
    }
}
```

---

## 4. Panduan Optimasi Workstation Komandan
- **Raycast Layering:** Jangan menjalankan raycaster kamera ke seluruh polygon di scene. Batasi raycast hanya ke grup *Collision Geometry / Occluders* untuk menjaga beban CPU Ryzen 5 5600 tetap < 0.1 milidetik per frame.
- **Keyboard 60% Integration:**
  - Gunakan tombol tunggal `C` untuk siklus mode kamera (Chase $\to$ Cockpit $\to$ Cinematic Orbit) dan `V` untuk memusatkan kembali kamera (*Center Reset*).
