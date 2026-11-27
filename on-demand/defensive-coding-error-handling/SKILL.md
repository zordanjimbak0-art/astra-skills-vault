---
name: defensive-coding-error-handling
description: "Standar rekayasa kode defensif (Defensive Programming), pencegahan crash total, penanganan eksepsi bertarget (Specific Exception Handling), validasi input ketat (Pydantic / Guard Clauses), fail-safe default, dan sistem audit logging terstruktur."
---

# Defensive Coding & Robust Error Handling Mastery

Modul spesialis rekayasa perangkat lunak defensif (*Defensive Programming*) untuk membangun aplikasi yang **kebal terhadap kegagalan mendadak (*crash-resilient*), tahan terhadap input berbahaya/rusak, membersihkan sumber daya secara otomatis, dan memiliki jejak audit (*logging*) yang transparan**.

---

## 1. Kaidah Utama Pemrograman Defensif

1. **Never Assume, Always Validate (Jangan Asumsi Input Benar):**
   - Perlakukan semua input dari pengguna, file eksternal, dan API sebagai data yang berpotensi rusak atau jahat (*malformed*).
2. **Never Swallow Exceptions (Dilarang Menelan Error Diam-diam):**
   - Blok `except Exception: pass` adalah **kejahatan arsitektural terbesar**. Selalu catat error atau lakukan mitigasi eksplisit.
3. **Fail-Fast, Fail-Safe:**
   - Deteksi kesalahan sedini mungkin di perbatasan (*boundary*) sistem, lalu jatuh ke kondisi aman (*graceful fallback*).

---

## 2. Penanganan Eksepsi Bertarget (*Specific Exception Handling*)

❌ **Buruk & Berbahaya (Catch-All Anti-Pattern):**
```python
try:
    with open("config.json") as f:
        data = json.load(f)
    result = data["port"] + 10
except:
    # Menelan KeyboardInterrupt, SystemExit, MemoryError, dan KeyError tanpa jejak
    result = 8080
```

✅ **Bersih & Defensif (Explicit Exception Handling):**
```python
import json
import logging
from typing import Final

DEFAULT_FALLBACK_PORT: Final[int] = 8080
logger = logging.getLogger(__name__)

def load_server_port(config_path: str) -> int:
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return int(data["port"])
    except FileNotFoundError:
        logger.warning(f"File konfigurasi {config_path} tidak ditemukan. Menggunakan port fallback: {DEFAULT_FALLBACK_PORT}")
        return DEFAULT_FALLBACK_PORT
    except (json.JSONDecodeError, KeyError, ValueError) as err:
        logger.error(f"Format konfigurasi di {config_path} korup: {err}. Menggunakan port fallback: {DEFAULT_FALLBACK_PORT}")
        return DEFAULT_FALLBACK_PORT
```

---

## 3. Manajemen Sumber Daya Otomatis (Zero Resource Leak)

Selalu gunakan **Context Manager (`with` statement)** untuk file, socket, database, dan COM objects agar tidak terkunci saat terjadi error:

```python
from contextlib import contextmanager

@contextmanager
def safe_powerpoint_session():
    import win32com.client
    ppt = win32com.client.Dispatch("PowerPoint.Application")
    try:
        yield ppt
    finally:
        try:
            ppt.Quit()
        except Exception as e:
            logger.error(f"Gagal menutup proses PowerPoint: {e}")
```

---

## 4. Validasi Skema Ketat Menggunakan Pydantic / Data Guards

Pastikan tipe dan rentang nilai terverifikasi di pintu masuk sistem:

```python
from pydantic import BaseModel, Field, field_validator

class MachineTelemetryPayload(BaseModel):
    machine_id: str = Field(..., min_length=3, max_length=50)
    voltage_volt: float = Field(..., ge=180.0, le=260.0)
    motor_temp_celsius: float = Field(..., ge=0.0, le=120.0)
    cycle_count_per_hour: int = Field(..., ge=0, le=3000)

    @field_validator("machine_id")
    @classmethod
    def id_must_be_alphanumeric(cls, v: str) -> str:
        if not v.replace("-", "").isalnum():
            raise ValueError("machine_id hanya boleh mengandung huruf, angka, dan tanda hubung")
        return v
```

---

## 5. Pola Ketahanan Sistem (*Resilience Patterns*)

### Exponential Backoff Retry untuk Operasi I/O
```python
import time
from typing import Callable, Any

def execute_with_retry(
    operation: Callable[[], Any], 
    max_retries: int = 3, 
    base_delay_seconds: float = 1.0
) -> Any:
    for attempt in range(1, max_retries + 1):
        try:
            return operation()
        except Exception as err:
            if attempt == max_retries:
                logger.critical(f"Operasi gagal permanen setelah {max_retries} percobaan: {err}")
                raise
            delay = base_delay_seconds * (2 ** (attempt - 1))
            logger.warning(f"Percobaan ke-{attempt} gagal ({err}). Mencoba ulang dalam {delay:.1f} detik...")
            time.sleep(delay)
```
