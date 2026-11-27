---
name: game-ui-hud-ux-design
description: "Perancangan antarmuka visual UI/HUD game responsif, bilah darah/energi dinamis, teks kerusakan mengambang (floating combat numbers), kompas/radar taktis, menu radial, dan batching render UI performa tinggi."
---

# Game UI & HUD UX Design

Skill ini memandu perancangan sistem antarmuka pengguna (*User Interface* / UI) dan tampilan data real-time (*Heads-Up Display* / HUD) yang imersif, estetis, responsif, dan hemat sumber daya untuk game PC modern.

---

## 1. Kapan Menggunakan Skill Ini
Gunakan skill ini ketika:
- Merancang instrumen tempur sci-fi atau fantasi (bilah nyawa, perisai energi, stamina, amunisi, radar taktis).
- Membangun sistem angka kerusakan melayang (*Floating Combat Numbers / Popups*) dengan animasi pop-out dan pembagian warna (Kritis, Biasa, Kebal).
- Mengimplementasikan *Radial Weapon Wheel* untuk pergantian senjata kilat tanpa menghentikan tempo permainan.
- Memastikan UI tidak menimbulkan lag akibat re-layout/reflow DOM atau draw calls kanvas berlebihan.

---

## 2. Prinsip Ergonomi & Hirarki Informasi (UX Game)

### A. Tiga Zona Penglihatan Layar
1. **Zona Utama (Tengah Layar):** Hanya untuk Crosshair, indikator sasaran (*Target Lock*), dan sinyal bahaya sesaat (*Critical Warning*). Jangan menaruh teks tebal di sini karena akan menghalangi pandangan pertempuran.
2. **Zona Sekunder (Sudut Layar):** Status vital (kiri atas), minimap/radar (kanan bawah atau kanan atas), amunisi (kanan bawah).
3. **Zona Tepi (Perimeter):** Indikator arah kerusakan (*Damage Direction Indicator*) dan vignette darurat.

### B. Game Feel pada UI
- **Damage Ghosting:** Saat bar darah berkurang, jangan langsung memotong grafis bar secara mendadak. Gunakan bar putih di belakangnya yang tertinggal selama 0.3 detik lalu menyusut perlahan (*delayed catch-up bar*) untuk memberikan sensasi hantaman yang jelas.

---

## 3. Implementasi Kode Nyata (High-Performance Canvas / CSS)

```javascript
// FloatingCombatText.js - Zero-Allocation Floating Numbers
class DamagePopupManager {
    constructor(containerElement) {
        this.container = containerElement;
        this.pool = [];
        this.activePopups = [];

        // Pre-allocate 40 elemen DOM untuk mencegah Garbage Collection stutter
        for (let i = 0; i < 40; i++) {
            const el = document.createElement('div');
            el.className = 'damage-number';
            el.style.position = 'absolute';
            el.style.pointerEvents = 'none';
            el.style.fontWeight = '900';
            el.style.fontFamily = 'Impact, sans-serif';
            el.style.display = 'none';
            el.style.zIndex = '100';
            el.style.transform = 'translate(-50%, -50%)';
            this.container.appendChild(el);
            this.pool.push(el);
        }
    }

    spawn(damage, screenX, screenY, isCrit = false) {
        let el = this.pool.pop();
        if (!el) {
            // Re-use popup tertua jika pool habis
            const oldest = this.activePopups.shift();
            el = oldest.el;
        }

        el.innerText = Math.round(damage) + (isCrit ? "!" : "");
        el.style.color = isCrit ? '#fbbf24' : '#f8fafc';
        el.style.fontSize = isCrit ? '28px' : '18px';
        el.style.textShadow = isCrit ? '0 0 10px rgba(251, 191, 36, 0.8)' : '0 0 6px rgba(0,0,0,0.9)';
        el.style.display = 'block';
        el.style.opacity = '1';

        this.activePopups.push({
            el: el,
            x: screenX + (Math.random() - 0.5) * 20,
            y: screenY,
            vy: -2.8, // Melayang ke atas
            life: 45, // Frames (~0.75 detik)
            maxLife: 45,
            scale: isCrit ? 1.4 : 1.0
        });
    }

    update() {
        for (let i = this.activePopups.length - 1; i >= 0; i--) {
            const p = this.activePopups[i];
            p.life--;
            p.y += p.vy;
            p.vy *= 0.94; // Gravitasi/friksi udara

            const progress = p.life / p.maxLife;
            p.el.style.left = `${p.x}px`;
            p.el.style.top = `${p.y}px`;
            p.el.style.opacity = `${progress}`;
            p.el.style.transform = `translate(-50%, -50%) scale(${p.scale * (0.8 + progress * 0.2)})`;

            if (p.life <= 0) {
                p.el.style.display = 'none';
                this.pool.push(p.el);
                this.activePopups.splice(i, 1);
            }
        }
    }
}
```

---

## 4. Panduan Optimasi Workstation Komandan
- **GPU Canvas vs DOM Reflow:**
  - Untuk elemen yang sering diperbarui (seperti radar taktis 60 FPS dan posisi 3D brackets), gunakan `<canvas>` 2D terpisah dengan `ctx.clearRect()`. Jangan menggerakkan ratusan elemen `<div>` HTML menggunakan koordinat absolut yang memicu *Browser Layout Thrashing*.
- **Full Support Keyboard 60%:**
  - Menu jeda dan pengaturan wajib dapat dinavigasi sepenuhnya menggunakan `WASD` / tombol panah + `Spasi` / `Enter` + `Esc`.
