---
name: svelte-sveltekit
description: "Framework web reaktif Svelte & SvelteKit, compile-time optimization."
---

# ⚡ Svelte & SvelteKit High-Performance Web Architecture

Modul keahlian khusus ini membekali agen AI Antigravity dengan pengetahuan arsitektur mendalam untuk membangun aplikasi web modern ultra-cepat menggunakan Svelte dan meta-framework SvelteKit, berfokus pada optimasi compile-time tanpa overhead Virtual DOM.

## ## Deskripsi
Svelte merevolusi pengembangan antarmuka web dengan menggeser pekerjaan render ke tahap kompilasi (compile-time), menghasilkan kode vanilla JavaScript yang sangat ramping dan responsif. SvelteKit menyediakan infrastruktur full-stack komprehensif yang mencakup routing berbasis sistem berkas, Server-Side Rendering (SSR), Static Site Generation (SSG), endpoints API terintegrasi, serta Form Actions dengan progressive enhancement secara native.

## ## Kapan Menggunakan
- Membangun aplikasi web interaktif dengan metrik Core Web Vitals optimal dan bundle size minimal.
- Mengembangkan web portal dengan kebutuhan kombinasi SSR dinamis dan SSG statis.
- Mengimplementasikan alur pengiriman formulir web tanpa JavaScript berat menggunakan pola Form Actions bawaan SvelteKit.
- Mengembangkan aplikasi realtime, dashboard analitik data, atau antarmuka interaktif yang membutuhkan reaktivitas instan.
- Migrasi proyek dari framework berbasis Virtual DOM (React/Vue) untuk efisiensi CPU dan memori browser.

## ## Prosedur

### 1. Inisialisasi Proyek & Struktur File Routing
- Inisialisasi proyek resmi menggunakan `npm create svelte@latest nama-proyek`.
- Konfigurasi TypeScript, ESLint, Prettier, dan Tailwind CSS.
- Struktur hierarki rute di dalam direktori `src/routes/`:
  - `+page.svelte`: Komponen tampilan halaman web.
  - `+page.ts` / `+page.server.ts`: Fungsi pemuatan data (`load()`) di browser atau eksklusif server.
  - `+layout.svelte`: Shell pembungkus layout induk dan slot anak (`<slot />` atau `{@render children()}`).
  - `+layout.server.ts`: Pemuatan data bersama untuk seluruh sub-rute (misal sesi autentikasi).
  - `+server.ts`: Endpoint API HTTP murni (GET, POST, PUT, DELETE).
  - `+error.svelte`: Tampilan penanganan kegagalan kontekstual.

### 2. Paradigma Reaktivitas (Svelte 5 Runes & Stores)
- **Svelte 5 Runes:**
  - Deklarasikan state menggunakan `$state()`:
    ```svelte
    <script lang="ts">
      let counter = $state(0);
      let doubled = $derived(counter * 2);
      $effect(() => {
        console.log('Nilai counter diperbarui:', counter);
      });
    </script>
    <button onclick={() => counter++}>Klik: {counter} (2x: {doubled})</button>
    ```
  - Gunakan `$props()` untuk input properti komponen dengan validasi tipe statis.
- **Svelte 4 / Legacy Stores:**
  - Manfaatkan `writable`, `readable`, dan `derived` stores jika bekerja pada codebase yang ada, dengan auto-subscription menggunakan prefix `$storeName`.

### 3. Pemuatan Data & Form Actions
- **Data Loading (`+page.server.ts`):**
  ```typescript
  import type { PageServerLoad } from './$types';
  export const load: PageServerLoad = async ({ fetch, locals }) => {
    const data = await fetch('/api/stats').then(r => r.json());
    return { stats: data, user: locals.user };
  };
  ```
- **Form Actions dengan Progressive Enhancement:**
  ```typescript
  import type { Actions } from './$types';
  import { fail } from '@sveltejs/kit';

  export const actions: Actions = {
    default: async ({ request }) => {
      const form = await request.formData();
      const title = form.get('title');
      if (!title) return fail(400, { missing: true });
      // Lakukan simpan data
      return { success: true };
    }
  };
  ```
  Di dalam `+page.svelte`: gunakan `use:enhance` dari `$app/forms` agar form bekerja dengan lancar baik ketika JavaScript aktif maupun non-aktif.

### 4. Strategi Rendering & Adaptasi Deployment
- Konfigurasikan adapter yang tepat di `svelte.config.js`:
  - `@sveltejs/adapter-node` untuk server standalone containerized / Docker.
  - `@sveltejs/adapter-static` untuk hosting JAMstack murni / SSG.
  - `@sveltejs/adapter-cloudflare` / `@sveltejs/adapter-vercel` untuk edge runtime.
- Tetapkan opsi rute granular (`export const prerender = true;`, `export const ssr = false;`).

## ## Best Practices
1. **Keamanan Server-Only:** Jangan pernah mengimpor secret key atau kredensial database di dalam file `+page.ts` atau `.svelte`. Selalu gunakan `$env/static/private` di file `.server.ts`.
2. **Progressive Enhancement:** Selalu gunakan Form Actions native sebelum memutuskan membuat handler `fetch` custom di browser.
3. **Hindari Mutasi State Tersembunyi:** Di Svelte 4, penugasan variabel (`x = x`) memicu reaktivitas; di Svelte 5, manfaatkan `$state()` dan mutating method yang didukung secara eksplisit.
4. **Optimasi Asset:** Letakkan asset statis di `static/`, manfaatkan modul `$app/environment` (`browser`, `dev`) untuk membatasi eksekusi kode browser-only seperti `localStorage` atau `window`.
5. **Accessibility (a11y) First:** Perhatikan peringatan linting a11y bawaan compiler Svelte untuk atribut aria, alt image, dan autofocus.

## ## Referensi Tools
- **CLI & Tooling:** Vite, SvelteKit CLI, `svelte-check` untuk type checking template.
- **State & UI Ecosystem:** Bits UI, Melt UI, Skeleton UI, Shadcn-Svelte, Svelte-Motion.
- **Testing:** Vitest untuk unit tests, Playwright untuk end-to-end tests integrasi SvelteKit.
