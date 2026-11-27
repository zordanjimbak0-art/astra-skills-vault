---
name: figma-ui-design
description: "Desain antarmuka pengguna Figma, auto layout, component variants."
---

# 🎨 Figma UI/UX Design & Design System Architecture

Skill ini memandu agen AI dalam merancang sistem antarmuka pengguna (UI/UX) modern di Figma dengan mematuhi prinsip Atomic Design, arsitektur Auto Layout responsif, Component Set & Variants, Figma Variables (Design Tokens), serta alur Developer Handoff yang mulus.

## ## Deskripsi
Figma adalah standar industri dalam desain UI berbasis cloud. Keberhasilan produk digital bergantung pada sistem desain yang skalabel dan dapat diterjemahkan secara langsung menjadi kode antarmuka (CSS, Tailwind, Flutter, atau React Native).

Keahlian ini mencakup:
- **Auto Layout V5:** Pemodelan layout setara CSS Flexbox (directional flow, wrap, gap, fixed vs hug vs fill container, absolute positioning dalam auto-layout).
- **Component Sets & Variants:** Pengorganisasian komponen terpadu dengan variant properties, boolean flags, instance swap, dan text properties.
- **Design Tokens & Figma Variables:** Pengelolaan token semantik untuk color palette, typography scale, spacing 8-pt grid, corner radius, dan elevation, termasuk multi-mode switching (Light vs Dark mode).
- **Dev Mode & Code Handoff:** Penataan struktur layer, anotasi spesifikasi komponen, dan ekspor aset SVG/PNG teroptimasi.

## ## Kapan Menggunakan
- Perancangan antarmuka aplikasi web dan mobile (iOS Human Interface Guidelines & Material You/M3).
- Pembangunan Design System enterprise dari fondasi (tokens) hingga komponen kompleks (organisms/templates).
- Prototyping interaktif dengan interaksi micro-animation (Smart Animate, spring dynamics, drag triggers).
- Penyerahan spesifikasi desain teknis ke tim frontend engineer untuk implementasi pixel-perfect.
- Audit aksesibilitas visual: kontras warna WCAG 2.1 AA/AAA dan touch target sizing.

## ## Prosedur

### 1. Fondasi Token Desain (Variables & Styles)
- Terapkan hierarki token 3 lapis:
  1. **Global Tokens:** Nilai mentah (contoh: `blue-500 = #3B82F6`, `spacing-16 = 16px`).
  2. **Alias / Semantic Tokens:** Konteks peran (contoh: `color-primary = {blue-500}`, `background-surface-default = {neutral-50}`).
  3. **Component Tokens:** Khusus komponen (contoh: `button-primary-bg = {color-primary}`).
- Konfigurasikan modes pada panel Variables untuk mendukung Dark Mode dan Multi-Brand Theme secara instan.

### 2. Konstruksi Auto Layout Fleksibel
- Selalu bangun komponen dengan Auto Layout (`Shift + A`):
  - Gunakan `Horizontal` atau `Vertical` layout direction.
  - Tentukan sizing behavior yang tepat:
    - **Hug contents:** Elemen membungkus konten teks di dalamnya secara dinamis.
    - **Fill container:** Elemen meregang mengisi sisa lebar/tinggi parent frame (responsif).
    - **Fixed width/height:** Hanya digunakan untuk elemen berukuran absolut tertentu seperti ikon atau avatar.
  - Terapkan padding bernilai kelipatan 4 atau 8 (`4px`, `8px`, `12px`, `16px`, `24px`, `32px`).

### 3. Matriks Component Variants & Properties
- Kelompokkan variasi komponen ke dalam satu Component Set:
  - Tentukan properti terstandar: `Type` (Primary, Secondary, Ghost, Danger), `Size` (SM, MD, LG), `State` (Default, Hover, Pressed, Disabled).
  - Tambahkan Component Properties:
    - **Boolean:** `showIconLeft` untuk menyembunyikan/menampilkan elemen ikon tanpa memecah varian baru.
    - **Text:** `label` untuk mengedit teks langsung di sidebar inspect.
    - **Instance Swap:** `iconInstance` untuk mengganti ikon vektor dari Icon Library.

### 4. Prototyping Interaktif & Micro-Interactions
- Buat interkoneksi frame di tab Prototype:
  - Pilih trigger: `On Click`, `While Hovering`, `On Drag`.
  - Pilih animasi: `Smart Animate` dengan kurva transisi `Ease Out` atau `Custom Spring` (stiffness & damping alami).
  - Gunakan `Component Interactions` agar interaksi state (misal button hover/toggle) berjalan otomatis di semua instance.

### 5. Dokumentasi Handoff Developer
- Gunakan fitur Dev Mode Figma:
  - Beri penamaan layer secara semantik (gunakan konvensi kebab-case atau BEM, hindari `Frame 4321` atau `Group 12`).
  - Tambahkan Developer Annotations yang menerangkan logic status, API data props, atau behavior saat error.
  - Pastikan asset ikon telah di-flatten dan diatur constrain-nya untuk ekspor SVG bersih.

## ## Best Practices
1. **Jangan Melakukan Detach Instance:** Memutus link instance dari master component merusak konsistensi desain sistem. Gunakan slot pattern atau props bila membutuhkan kustomisasi.
2. **Skala Spacing 8-Point Grid:** Seluruh padding, margin, dan dimensi tata letak harus mengikuti kelipatan 8 (atau 4 untuk micro-spacing) demi keharmonisan ritme visual.
3. **Patuhi Kontras Aksesibilitas:** Rasio kontras teks reguler terhadap latar belakang minimal 4.5:1 (WCAG AA). Gunakan plugin kontras untuk verifikasi.
4. **Hindari Absolute Position Sembarangan:** Hanya gunakan absolute position di dalam frame Auto Layout untuk elemen ornamen seperti badge notifikasi di sudut kartu.

## ## Referensi Tools
- **Figma Desktop & Web App:** Platform utama kolaborasi desain UI/UX.
- **Figma Dev Mode:** Lingkungan khusus pengembang untuk inspeksi CSS, Tailwind classes, dan asset download.
- **Tokens Studio (Figma Tokens):** Plugin integrasi token desain sinkron langsung ke GitHub repositori.
- **Iconify / Feather Icons Plugin:** Library ikon vektor terintegrasi dengan konsistensi stroke width.
