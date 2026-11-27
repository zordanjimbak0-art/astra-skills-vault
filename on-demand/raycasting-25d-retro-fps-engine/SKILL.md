---
name: raycasting-25d-retro-fps-engine
description: "Pembuatan engine game pseudo-3D 2.5D retro (gaya DOOM dan Wolfenstein 3D) berbasis algoritma DDA raycasting, perataan distorsi mata ikan (fisheye correction), tekstur dinding, dan sprite billboarding."
---

# 2.5D Raycasting Retro FPS Engine

Skill ini memandu perancangan engine game pseudo-3D klasik berbasis perangkat lunak (*Software Raycasting Engine*) seperti era legendaris Wolfenstein 3D dan DOOM, menggunakan algoritma **DDA (Digital Differential Analyzer)** yang sangat cepat dan murni berjalan pada komputasi CPU/Canvas.

---

## 1. Kapan Menggunakan Skill Ini
Gunakan skill ini ketika:
- Membangun game FPS retro bernuansa 90-an tanpa memerlukan pustaka 3D berat seperti Three.js atau OpenGL.
- Membutuhkan performa rendering yang dapat berjalan ribuan FPS di perangkat apapun.
- Mengimplementasikan manipulasi pixel mentah (*Raw Pixel Buffer ImageData manipulation*).
- Menghadirkan *Sprite Billboarding* (objek musuh, proyektil, dan item 2D yang selalu menghadap kamera).

---

## 2. Inti Matematis Algoritma Raycasting DDA

### A. Vektor Kamera & Sinar (*Rays*)
Pemain memiliki posisi $(P_x, P_y)$, vektor arah $\vec{D} = (D_x, D_y)$, dan bidang kamera $\vec{C} = (C_x, C_y)$ yang tegak lurus dengan $\vec{D}$.
Untuk setiap kolom layar vertikal $x \in [0, \text{Width}-1]$:
$$\text{cameraX} = \frac{2x}{\text{Width}} - 1$$
$$\vec{R}_{\text{dir}} = \vec{D} + \vec{C} \times \text{cameraX}$$

### B. Koreksi Distorsi Mata Ikan (*Fisheye Correction*)
Jarak tegak lurus (*Perpendicular Wall Distance*) digunakan untuk mencegah distorsi lengkung di tepi layar:
$$\text{perpWallDist} = \begin{cases} \frac{\text{mapX} - P_x + \frac{1 - \text{stepX}}{2}}{R_{\text{dirX}}} & \text{jika menabrak dinding X} \\ \frac{\text{mapY} - P_y + \frac{1 - \text{stepY}}{2}}{R_{\text{dirY}}} & \text{jika menabrak dinding Y} \end{cases}$$
Tinggi garis dinding di layar:
$$\text{lineHeight} = \frac{\text{Height}}{\text{perpWallDist}}$$

---

## 3. Implementasi Kode Nyata (Murni HTML5 Canvas 2D / JavaScript)

```javascript
// RetroRaycasterEngine.js - Wolfenstein 3D Style Engine
class RetroRaycaster {
    constructor(canvas, mapData, mapWidth, mapHeight) {
        this.canvas = canvas;
        this.ctx = canvas.getContext('2d');
        this.w = canvas.width;
        this.h = canvas.height;
        this.map = mapData; // Array 1D atau 2D (0: Kosong, 1: Dinding Batu, 2: Pintu)
        this.mw = mapWidth;
        this.mh = mapHeight;

        // Status Pemain
        this.px = 4.5;
        this.py = 4.5;
        this.dirX = -1.0;
        this.dirY = 0.0;
        this.planeX = 0.0;
        this.planeY = 0.66; // Rasio FOV 66 derajat
        this.moveSpeed = 0.06;
        this.rotSpeed = 0.04;
    }

    render() {
        // 1. Gambar Langit-langit dan Lantai
        this.ctx.fillStyle = '#1e293b';
        this.ctx.fillRect(0, 0, this.w, this.h / 2); // Langit
        this.ctx.fillStyle = '#0f172a';
        this.ctx.fillRect(0, 0, this.w, this.h); // Lantai

        // 2. Loop Sinar untuk Setiap Kolom Layar
        for (let x = 0; x < this.w; x++) {
            const cameraX = (2 * x / this.w) - 1;
            const rayDirX = this.dirX + this.planeX * cameraX;
            const rayDirY = this.dirY + this.planeY * cameraX;

            let mapX = Math.floor(this.px);
            let mapY = Math.floor(this.py);

            // Panjang sinar dari satu sisi x/y ke sisi x/y berikutnya
            const deltaDistX = Math.abs(1 / rayDirX);
            const deltaDistY = Math.abs(1 / rayDirY);

            let stepX, stepY;
            let sideDistX, sideDistY;

            if (rayDirX < 0) {
                stepX = -1;
                sideDistX = (this.px - mapX) * deltaDistX;
            } else {
                stepX = 1;
                sideDistX = (mapX + 1.0 - this.px) * deltaDistX;
            }

            if (rayDirY < 0) {
                stepY = -1;
                sideDistY = (this.py - mapY) * deltaDistY;
            } else {
                stepY = 1;
                sideDistY = (mapY + 1.0 - this.py) * deltaDistY;
            }

            // Algoritma DDA Step
            let hit = 0;
            let side = 0; // 0: Dinding X, 1: Dinding Y
            while (hit === 0) {
                if (sideDistX < sideDistY) {
                    sideDistX += deltaDistX;
                    mapX += stepX;
                    side = 0;
                } else {
                    sideDistY += deltaDistY;
                    mapY += stepY;
                    side = 1;
                }
                if (this.map[mapY * this.mw + mapX] > 0) hit = 1;
            }

            // Jarak Tegak Lurus Bebas Distorsi Fisheye
            let perpWallDist;
            if (side === 0) {
                perpWallDist = (mapX - this.px + (1 - stepX) / 2) / rayDirX;
            } else {
                perpWallDist = (mapY - this.py + (1 - stepY) / 2) / rayDirY;
            }

            // Hitung Tinggi Garis
            const lineHeight = Math.floor(this.h / perpWallDist);
            let drawStart = Math.floor(-lineHeight / 2 + this.h / 2);
            if (drawStart < 0) drawStart = 0;
            let drawEnd = Math.floor(lineHeight / 2 + this.h / 2);
            if (drawEnd >= this.h) drawEnd = this.h - 1;

            // Shading: Dinding samping Y dibuat lebih gelap untuk kedalaman visual
            const baseColor = (side === 1) ? 180 : 255;
            // Kabut Jarak Jauh (Distance Fog)
            const fogFactor = Math.max(0.15, Math.min(1.0, 1.0 - perpWallDist / 16.0));
            const shade = Math.floor(baseColor * fogFactor);

            this.ctx.strokeStyle = `rgb(${shade * 0.2}, ${shade * 0.7}, ${shade})`;
            this.ctx.beginPath();
            this.ctx.moveTo(x, drawStart);
            this.ctx.lineTo(x, drawEnd);
            this.ctx.stroke();
        }
    }
}
```

---

## 4. Panduan Optimasi Workstation Komandan
- **Resolusi Internal & Skala Kanvas:**
  - Render raycasting pada buffer internal kecil (misal: $320 \times 200$ atau $640 \times 400$) lalu lakukan upscaling menggunakan CSS `image-rendering: pixelated`. Ini menghemat siklus instruksi CPU hingga 8x lipat dan menghasilkan estetika piksel retro yang autentik!
- **Keyboard 60% Friendly:**
  - `W` / `S`: Maju / Mundur.
  - `A` / `D`: Strafe Kiri / Kanan.
  - `Mouse Gerak`: Rotasi sudut pandang secara mulus (*Mouse-Look*).
