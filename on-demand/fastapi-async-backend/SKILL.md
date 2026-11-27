---
name: fastapi-async-backend
description: "Backend API Python ultra-cepat dengan FastAPI, async/await."
---

# 🚀 FastAPI Asynchronous High-Performance Backend

Modul keahlian khusus ini membekali agen AI Antigravity dengan kapabilitas arsitektur backend Python asinkron berperforma tinggi menggunakan FastAPI, validasi skema Pydantic v2, sistem Dependency Injection terintegrasi, dan pembuatan dokumentasi OpenAPI/Swagger otomatis.

## ## Deskripsi
FastAPI adalah framework modern berbasis ASGI (Starlette) dan validasi data Pydantic yang menawarkan kecepatan eksekusi mendekati NodeJS dan Go. Keahlian ini mencakup perancangan struktur API modular (`APIRouter`), pemanfaatan `async`/`await` untuk non-blocking I/O database dan network call, enkapsulasi keamanan berbasis OAuth2/JWT, serta pengujian terotomatisasi dengan `pytest-asyncio` dan `httpx`.

## ## Kapan Menggunakan
- Membangun microservices atau monolit API backend Python yang membutuhkan throughput tinggi dan latensi rendah.
- Mengembangkan endpoint integrasi Machine Learning / LLM yang melayani request inferensi asinkron atau Server-Sent Events (SSE) / WebSockets.
- Memerlukan validasi payload ketat, serialisasi data cepat, dan dokumentasi interaktif (Swagger UI `/docs` & ReDoc `/redoc`) secara out-of-the-box.
- Menghubungkan database relasional secara asinkron dengan SQLAlchemy 2.0 Async Session atau NoSQL (Motor/Redis).
- Membangun arsitektur microservices berbasis event-driven menggunakan background tasks atau message broker.

## ## Prosedur

### 1. Inisialisasi & Tata Kelola Struktur Proyek
- Siapkan dependensi: `pip install "fastapi[standard]" pydantic pydantic-settings sqlalchemy asyncpg alembic`.
- Terapkan struktur folder berbasis layer:
  - `app/core/` (config.py via `BaseSettings`, database.py async engine, security.py)
  - `app/api/v1/` (router agregator, endpoints: auth, users, items)
  - `app/models/` (SQLAlchemy async declarative models)
  - `app/schemas/` (Pydantic v2 validation models: create, update, response)
  - `app/services/` (business logic)
  - `app/main.py` (FastAPI app factory & lifespan event handler)

### 2. Validasi & Serialisasi dengan Pydantic v2
- Buat skema dengan `BaseModel` dan type hint ketat:
  ```python
  from pydantic import BaseModel, EmailStr, Field, ConfigDict

  class UserCreate(BaseModel):
      email: EmailStr
      username: str = Field(min_length=3, max_length=50)
      password: str = Field(min_length=8)

  class UserResponse(BaseModel):
      id: int
      email: EmailStr
      username: str
      is_active: bool

      model_config = ConfigDict(from_attributes=True)
  ```

### 3. Asynchronous Database Engine (SQLAlchemy 2.0)
- Inisialisasi engine async dan session maker:
  ```python
  from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
  from app.core.config import settings

  engine = create_async_engine(settings.DATABASE_URL, pool_size=20, max_overflow=10)
  AsyncSessionFactory = async_sessionmaker(engine, expire_on_commit=False)

  async def get_db() -> AsyncSession:
      async with AsyncSessionFactory() as session:
          yield session
  ```

### 4. Dependency Injection & Proteksi Endpoint
- Manfaatkan sistem `Depends` untuk database session, current user, dan otorisasi:
  ```python
  from fastapi import APIRouter, Depends, HTTPException, status
  from sqlalchemy.ext.asyncio import AsyncSession
  from app.core.database import get_db
  from app.core.security import get_current_user

  router = APIRouter(prefix="/users", tags=["Users"])

  @router.get("/me", response_model=UserResponse)
  async def read_user_me(
      current_user: User = Depends(get_current_user),
      db: AsyncSession = Depends(get_db)
  ):
      return current_user
  ```

### 5. Lifespan Events & Background Tasks
- Gunakan context manager `lifespan` pada instance FastAPI untuk inisialisasi connection pool (Redis/DB) saat startup dan cleanup saat shutdown:
  ```python
  from contextlib import asynccontextmanager
  from fastapi import FastAPI

  @asynccontextmanager
  async def lifespan(app: FastAPI):
      # Startup: Inisialisasi client redis / DB pool
      yield
      # Shutdown: Tutup koneksi secara graceful
      await engine.dispose()

  app = FastAPI(lifespan=lifespan)
  ```

## ## Best Practices
1. **Jangan Blokir Event Loop:** Hindari pemanggilan library sinkron penghasil blocking I/O (seperti `time.sleep()`, `requests.get()`, pustaka file sync) di dalam fungsi `async def`. Gunakan `asyncio.sleep()`, `httpx.AsyncClient`, `aiofiles`, atau bungkus di `run_in_threadpool`.
2. **Gunakan Response Model:** Selalu definisikan `response_model` untuk mencegah kebocoran data sensitif (seperti password hash) dan mengaktifkan optimasi serialisasi Pydantic.
3. **Penyusunan Exception Global:** Buat custom HTTPException handler terpusat untuk mengembalikan struktur respons JSON error yang konsisten bagi client API.
4. **Konfigurasi CORS & Security Middleware:** Batasi `allow_origins` secara ketat di production dan pasang header keamanan melalui `CORSMiddleware`.
5. **Connection Pooling Sizing:** Sesuaikan `pool_size` dan `max_overflow` engine SQLAlchemy dengan batas koneksi PostgreSQL dan jumlah worker Uvicorn.

## ## Referensi Tools
- **ASGI Servers:** Uvicorn (`uvicorn app.main:app --reload --workers 4`), Gunicorn dengan worker class UvicornWorker.
- **Testing & DB:** `pytest`, `pytest-asyncio`, `httpx`, `alembic` (database schema migrations).
- **Security & Utilities:** `passlib[bcrypt]`, `python-jose` / `pyjwt`, `python-multipart`.
