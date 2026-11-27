---
name: automated-testing-tdd-pytest
description: "Modul pengujian perangkat lunak otomatis, Test-Driven Development (TDD Red-Green-Refactor), arsitektur PyTest & Unittest kelas dunia, mocking & dependency isolation, property-based testing, dan uji regresi zero-flakiness."
---

# Automated Testing & TDD Mastery (PyTest Standard)

Modul spesialis pengujian perangkat lunak otomatis untuk menjamin **keandalan kode 100%, bebas bug regresi, bebas uji acak (*zero flakiness*), dan mematuhi metodologi Test-Driven Development (TDD)**.

---

## 1. Siklus Hidup TDD (Red - Green - Refactor)

```
   ┌───────────────┐
   │   1. RED      │ ──► Buat unit test yang GAGAL sebelum menulis kode implementasi.
   └───────┬───────┘
           │
           ▼
   ┌───────────────┐
   │   2. GREEN    │ ──► Tulis kode MINIMAL yang penting lolos tes (pass).
   └───────┬───────┘
           │
           ▼
   ┌───────────────┐
   │  3. REFACTOR  │ ──► Bersihkan kode, hilangkan duplikasi, dengan jaminan tes tetap hijau.
   └───────┬───────┘
           │
           └────────────► Ulangi siklus untuk fitur berikutnya.
```

---

## 2. Pola Penulisan Uji Baku (The AAA Pattern)

Setiap fungsi tes **WAJIB** terbagi secara eksplisit ke dalam 3 blok:
1. **Arrange:** Siapkan data input, kondisi awal, dan mock dependencies.
2. **Act:** Eksekusi fungsi atau metode yang diuji.
3. **Assert:** Verifikasi hasil output, exception, atau state akhir secara deterministik.

```python
import pytest
from oee_calculator import calculate_oee_metric

def test_calculate_oee_metric_returns_accurate_percentage():
    # 1. Arrange
    availability = 0.928
    performance = 0.954
    quality = 0.986
    expected_oee = 87.3

    # 2. Act
    actual_oee = calculate_oee_metric(availability, performance, quality)

    # 3. Assert
    assert actual_oee == pytest.approx(expected_oee, rel=1e-2)
```

---

## 3. Pengujian Batas & Kondisi Ekstrem (*Boundary & Exception Testing*)

Tes yang baik tidak hanya menguji skenario sukses (*happy path*), namun wajib memvalidasi respon sistem saat diberi input salah atau destruktif:

```python
def test_calculate_oee_metric_raises_value_error_on_invalid_range():
    # Arrange
    invalid_availability = 1.5  # Di atas 100%

    # Act & Assert
    with pytest.raises(ValueError) as exc_info:
        calculate_oee_metric(invalid_availability, 0.95, 0.98)
    
    assert "Availability" in str(exc_info.value)
```

---

## 4. Parameterized Testing (Uji Variasi Data Skala Besar)

Gunakan `@pytest.mark.parametrize` untuk menguji puluhan kombinasi kasus tanpa menduplikasi kode tes:

```python
@pytest.mark.parametrize("avail,perf,qual,expected", [
    (1.0, 1.0, 1.0, 100.0),
    (0.8, 0.8, 0.8, 51.2),
    (0.0, 1.0, 1.0, 0.0),
    (0.928, 0.954, 0.986, 87.3),
])
def test_oee_calculations(avail, perf, qual, expected):
    assert calculate_oee_metric(avail, perf, qual) == pytest.approx(expected, rel=1e-2)
```

---

## 5. Isolasi Ketergantungan via Mocking (`unittest.mock`)

Jangan biarkan unit test bergantung pada koneksi internet, database nyata, atau file sistem fisik:

```python
from unittest.mock import MagicMock, patch

def test_fetch_telemetry_handles_network_timeout():
    # Mocking library requests agar tidak memanggil internet sungguhan
    with patch("requests.get") as mock_get:
        mock_get.side_effect = TimeoutError("Connection timed out")
        
        result = fetch_machine_status("http://192.168.1.50/api")
        
        assert result.is_success is False
        assert "timed out" in result.error_message
```

---

## 6. Standar Coverage & Metrik Mutu
- **Target Line Coverage:** Minimal **85%** pada modul logika bisnis utama.
- **Zero Flakiness:** Tes harus memberikan hasil yang sama 100 dari 100 kali eksekusi (deterministik murni).
