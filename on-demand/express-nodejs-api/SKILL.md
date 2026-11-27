---
name: express-nodejs-api
description: "Pembuatan RESTful API dengan Express.js, middleware chain."
---

# 🌐 Express.js Robust Node.js RESTful API

Modul keahlian khusus ini membekali agen AI Antigravity dengan teknik arsitektur backend Node.js menggunakan Express.js, perancangan rantai middleware (middleware chain), proteksi keamanan, rate limiting, penanganan CORS, serta validasi skema input yang ketat.

## ## Deskripsi
Express.js adalah web framework minimalis dan fleksibel untuk ekosistem Node.js yang menjadi fondasi utama jutaan layanan API di seluruh dunia. Keahlian ini mencakup perancangan struktur proyek terorganisir (Controller-Service-Repository), manajemen siklus hidup request-response melalui middleware, pengamanan aplikasi dari kerentanan umum (Helmet, CORS, HPP), pencegahan serangan brute-force via Rate Limiting, serta validasi runtime skema menggunakan Zod atau Joi.

## ## Kapan Menggunakan
- Membangun microservices atau layanan REST API mandiri dengan ekosistem Node.js / TypeScript.
- Menyediakan gateway backend perantara untuk aplikasi web, mobile, atau integrasi webhook pihak ketiga.
- Membutuhkan kontrol penuh atas pipa middleware HTTP tanpa batasan arsitektural opini tertentu.
- Mengimplementasikan mekanisme rate limiting berbasis memori atau Redis untuk membatasi kuota konsumsi API.
- Melakukan refactoring atau penguatan keamanan pada basis kode API Express legacy.

## ## Prosedur

### 1. Inisialisasi Proyek & Struktur Modular (TypeScript)
- Siapkan proyek dengan TypeScript dan compiler modern:
  ```bash
  npm init -y
  npm install express cors helmet express-rate-limit zod dotenv pino
  npm install -D typescript @types/express @types/node @types/cors tsx
  ```
- Struktur direktori standar:
  - `src/controllers/` (menangani HTTP req/res, delegasi ke service)
  - `src/services/` (pure business logic, aturan komputasi)
  - `src/repositories/` (kueri database: Prisma, Drizzle, atau TypeORM)
  - `src/middlewares/` (auth, validation, errorHandler, rateLimiter)
  - `src/routes/` (modular routers `api/v1`)
  - `src/schemas/` (definisi schema Zod untuk validasi body/query/params)
  - `src/app.ts` & `src/server.ts` (inisialisasi aplikasi & listening port)

### 2. Konfigurasi Rantai Middleware Keamanan Inti
- Pasang middleware esensial sebelum routing bisnis:
  ```typescript
  import express from 'express';
  import helmet from 'helmet';
  import cors from 'cors';
  import rateLimit from 'express-rate-limit';

  const app = express();

  // Proteksi Header HTTP
  app.use(helmet());

  // Pengaturan Cross-Origin Resource Sharing
  app.use(cors({
    origin: process.env.ALLOWED_ORIGINS?.split(',') || 'http://localhost:3000',
    methods: ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'],
    credentials: true,
  }));

  // Body parsers dengan batasan ukuran payload
  app.use(express.json({ limit: '1mb' }));
  app.use(express.urlencoded({ extended: true, limit: '1mb' }));

  // Rate Limiting anti brute-force & DoS
  const limiter = rateLimit({
    windowMs: 15 * 60 * 1000, // 15 menit
    max: 100, // Batas 100 request per IP
    standardHeaders: true,
    legacyHeaders: false,
    message: { error: 'Terlalu banyak permintaan, coba lagi nanti.' },
  });
  app.use('/api/', limiter);
  ```

### 3. Validasi Input Terstandarisasi dengan Zod Middleware
- Buat middleware validasi reusable:
  ```typescript
  import { Request, Response, NextFunction } from 'express';
  import { AnyZodObject, ZodError } from 'zod';

  export const validateRequest = (schema: AnyZodObject) =>
    async (req: Request, res: Response, next: NextFunction) => {
      try {
        await schema.parseAsync({
          body: req.body,
          query: req.query,
          params: req.params,
        });
        return next();
      } catch (error) {
        if (error instanceof ZodError) {
          return res.status(400).json({ status: 'fail', errors: error.errors });
        }
        return next(error);
      }
    };
  ```

### 4. Penanganan Error Global & Async Wrapper
- Buat wrapper untuk menangkap promise rejection otomatis:
  ```typescript
  export const asyncHandler = (fn: Function) =>
    (req: Request, res: Response, next: NextFunction) => {
      Promise.resolve(fn(req, res, next)).catch(next);
    };
  ```
- Buat Error Handler terpusat di akhir rantai middleware:
  ```typescript
  app.use((err: any, req: Request, res: Response, next: NextFunction) => {
    const statusCode = err.statusCode || 500;
    res.status(statusCode).json({
      status: 'error',
      message: err.message || 'Internal Server Error',
      ...(process.env.NODE_ENV === 'development' && { stack: err.stack }),
    });
  });
  ```

## ## Best Practices
1. **Pemisahan App dan Server:** Ekspor instance `app` dari `app.ts` tanpa memanggil `.listen()`, lalu panggil `.listen()` di `server.ts`. Ini memudahkan pengujian integrasi dengan `supertest`.
2. **Graceful Shutdown:** Tangani sinyal OS (`SIGTERM`, `SIGINT`) untuk menutup koneksi database dan menyelesaikan request yang sedang berjalan sebelum proses mati.
3. **Structured Logging:** Ganti `console.log` dengan logger terstruktur berperforma tinggi seperti `pino` atau `winston` yang menghasilkan log berformat JSON.
4. **Hindari Menyimpan State di Memori Aplikasi:** Simpan sesi dan token revocation di shared store (Redis) agar aplikasi dapat di-scale secara horizontal via cluster atau container replicas.
5. **Gunakan HTTP Status Codes yang Sesuai:** Kembalikan 200 OK, 201 Created, 204 No Content, 400 Bad Request, 401 Unauthorized, 403 Forbidden, 404 Not Found, atau 500 Internal Server Error secara presisi.

## ## Referensi Tools
- **Framework & Libraries:** Express, `cors`, `helmet`, `express-rate-limit`, `zod`, `pino`, `jsonwebtoken`.
- **Testing:** Vitest, Jest, Supertest.
- **Process Manager & Runtime:** PM2, Node.js LTS, Docker.
