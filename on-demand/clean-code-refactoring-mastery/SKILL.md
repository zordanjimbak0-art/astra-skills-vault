---
name: clean-code-refactoring-mastery
description: "Standar rekayasa kode bersih (Clean Code), refaktorisasi arsitektur, eliminasi code smells, penataan indentasi & estetika sintaks, penerapan prinsip SOLID/DRY/KISS, pengetikan statis (Type Annotations), optimasi performa algoritma, serta protokol audit dan dokumentasi kode kelas dunia."
---

# Clean Code & Architectural Refactoring Mastery

Modul spesialis rekayasa perangkat lunak untuk mengubah kode berantakan (*spaghetti code*), kaku, penuh duplikasi, dan sulit dibaca menjadi **kode bersih (*Clean Code*), elegan, modular, berperforma tinggi, dan berstandar industri kelas dunia** (berdasarkan prinsip Robert C. Martin / Uncle Bob, Martin Fowler, Kent Beck, dan standar Google/PEP8).

---

## 1. Filosofi & Nilai Inti Kode Bersih

1. **Readable by Humans First, Machines Second:**
   - Komputer dapat mengeksekusi kode seburuk apa pun, namun manusia yang harus merawat, mengembangkan, dan memperbaikinya. Kode yang baik membaca seperti prosa yang terstruktur.
2. **The Boy Scout Rule:**
   - *"Selalu tinggalkan basis kode dalam kondisi lebih bersih dan rapi daripada saat Anda pertama kali membukanya."*
3. **Prinsip Utama Rekayasa:**
   - **KISS (Keep It Simple, Stupid):** Solusi paling sederhana yang bekerja adalah solusi terbaik. Hindari abstraksi dini (*over-engineering*).
   - **DRY (Don't Repeat Yourself):** Logika atau formula yang muncul berulang >= 2 kali wajib diekstraksi menjadi fungsi/konstanta bersama.
   - **YAGNI (You Aren't Gonna Need It):** Jangan membuat fitur, parameter, atau fleksibilitas yang belum dibutuhkan saat ini.

---

## 2. Penerapan Prinsip SOLID dalam Praktik

| Prinsip | Definisi Teknis | Tanda Pelanggaran (*Code Smell*) | Solusi Refaktorisasi |
|---|---|---|---|
| **S - Single Responsibility (SRP)** | Sebuah fungsi atau kelas hanya boleh memiliki **satu alasan untuk berubah** (satu tanggung jawab tunggal). | Fungsi `process_order()` melakukan validasi input, kalkulasi pajak, simpan ke database, dan kirim email. | Pecah menjadi: `validate_order()`, `calculate_total()`, `OrderRepository.save()`, dan `EmailNotifier.send()`. |
| **O - Open/Closed (OCP)** | Modul harus **terbuka untuk ekstensi, namun tertutup untuk modifikasi**. | Rantai `if-elif-else` atau `switch-case` yang panjang untuk membedakan tipe format file (PDF, PPTX, CSV). | Gunakan polymorphism, strategy pattern, atau registry dictionary pemetaan fungsi. |
| **L - Liskov Substitution (LSP)** | Subkelas harus dapat menggantikan superkelas tanpa mengubah kebenaran perilaku program. | Subkelas melempar `NotImplementedError` untuk metode yang diwarisi dari parent class. | Pisahkan interface menjadi interface yang lebih kecil atau gunakan komposisi daripada pewarisan. |
| **I - Interface Segregation (ISP)** | Klien tidak boleh dipaksa bergantung pada antarmuka/metode yang tidak digunakannya. | Interface memiliki 20 metode dan kelas implementasi hanya butuh 3 metode. | Pecah antarmuka monolitik menjadi antarmuka-antarmuka peran (*role interfaces*) yang ramping. |
| **D - Dependency Inversion (DIP)** | Modul tingkat tinggi tidak boleh bergantung pada modul tingkat rendah; keduanya harus bergantung pada abstraksi. | Kelas layanan langsung menginstansiasi driver database SQL konkrit di dalam konstruktornya. | Gunakan Dependency Injection (masukkan dependensi melalui parameter konstruktor). |

---

## 3. Protokol Eliminasi Bau Kode (*Code Smells Elimination*)

### A. Arrow Anti-Pattern (Pyramid of Doom) -> Guard Clauses
Jangan membungkus kode di dalam `if` bersarang bertingkat-tingkat. Gunakan **Early Return / Guard Clauses** di awal fungsi:

❌ **Buruk (Deep Nesting 4 Level):**
```python
def process_machine_telemetry(data):
    if data is not None:
        if "voltage" in data:
            if data["voltage"] > 200:
                if not data.get("is_overheated", False):
                    return run_analysis(data)
                else:
                    return "Error: Overheated"
            else:
                return "Error: Low Voltage"
        else:
            return "Error: Missing Voltage"
    return "Error: Empty Data"
```

✅ **Bersih (Guard Clauses / Flat Hierarchy - Maksimal 1 Level):**
```python
def process_machine_telemetry(data: dict | None) -> str:
    if not data:
        return "Error: Empty Data"
    if "voltage" not in data:
        return "Error: Missing Voltage"
    if data["voltage"] <= 200:
        return "Error: Low Voltage"
    if data.get("is_overheated", False):
        return "Error: Overheated"

    return run_analysis(data)
```

---

### B. Magic Numbers & Magic Strings -> Named Constants
Dilarang menaruh angka mentah atau teks status tanpa nama di tengah logika program.

❌ **Buruk:**
```python
if cup_speed > 1200:
    temp = temp * 1.15
time.sleep(300)
```

✅ **Bersih:**
```python
MAX_OPERATIONAL_SPEED_CUP_PER_HOUR = 1200
HEAT_EXPANSION_COEFFICIENT = 1.15
MAINTENANCE_COOLDOWN_SECONDS = 300

if cup_speed > MAX_OPERATIONAL_SPEED_CUP_PER_HOUR:
    temp *= HEAT_EXPANSION_COEFFICIENT
time.sleep(MAINTENANCE_COOLDOWN_SECONDS)
```

---

### C. God Functions -> Extract Method & Micro-Services
- **Aturan Panjang Fungsi:** Fungsi ideal berukuran **10 - 25 baris**. Jika fungsi mencapai > 50 baris, fungsi tersebut hampir pasti melakukan lebih dari satu tugas.
- Pecah langkah-langkah independen menjadi fungsi pembantu (*helper functions*) yang deskriptif.

---

### D. Primitive Obsession -> Dataclasses / Typed Structures
Jangan menggunakan dictionary liar atau tuple panjang untuk melewatkan kumpulan data penting.

❌ **Buruk:**
```python
def create_report(title, nim, oee, mtbf, mttr, status, is_approved):
    ...
```

✅ **Bersih:**
```python
from dataclasses import dataclass

@dataclass(frozen=True)
class MaintenanceReport:
    title: str
    student_nim: str
    oee_score: float
    mtbf_hours: float
    mttr_hours: float
    is_approved: bool = False

def create_report(report: MaintenanceReport) -> None:
    ...
```

---

## 4. Konvensi Penamaan Presisi (*Self-Documenting Naming*)

1. **Variabel & Fungsi:**
   - Gunakan kata kerja untuk fungsi: `calculate_oee()`, `export_to_pdf()`, `verify_ground_truth()`.
   - Hindari singkatan ambigu: gunakan `database_connection` bukan `dbc`, `temporary_buffer` bukan `tmp_b`.
2. **Variabel Boolean (Predikat):**
   - Wajib diawali kata bantu kondisi: `is_active`, `has_finished`, `can_execute`, `should_render`, `was_repaired`.
3. **Kelas & Type Names:**
   - Gunakan kata benda *PascalCase*: `ScreenPrintingMachine`, `FlowchartBuilder`, `AuditLog`.
4. **Konstanta Global:**
   - Gunakan *UPPER_SNAKE_CASE*: `DEFAULT_BG_OBSIDIAN = "#070B19"`, `MAX_TOLERANCE_RUNOUT_MM = 0.05`.

---

## 5. Standar Pengetikan Statis & Dokumentasi (*Type Hints & Docstrings*)

Setiap fungsi publik wajib memiliki **Type Annotations** lengkap dan **Docstring** ringkas berformat Google/Sphinx:

```python
def calculate_oee_metric(
    availability: float, 
    performance: float, 
    quality_yield: float
) -> float:
    """Menghitung metrik Overall Equipment Effectiveness (OEE) mesin sablon.

    Args:
        availability: Rasio kesiapan mesin (rentang 0.0 s.d. 1.0).
        performance: Rasio performa laju produksi (rentang 0.0 s.d. 1.0).
        quality_yield: Rasio produk baik tanpa cacat (rentang 0.0 s.d. 1.0).

    Returns:
        Nilai persentase OEE terstandarisasi (0.0 s.d. 100.0).

    Raises:
        ValueError: Jika salah satu parameter bernilai di luar rentang [0.0, 1.0].
    """
    for param, name in [(availability, "Availability"), (performance, "Performance"), (quality_yield, "Quality")]:
        if not 0.0 <= param <= 1.0:
            raise ValueError(f"Nilai {name} ({param}) wajib berada dalam rentang 0.0 s.d. 1.0")

    return round(availability * performance * quality_yield * 100.0, 2)
```

---

## 6. Prosedur 5 Langkah Refaktorisasi Tanpa Regresi (*Zero-Regression Protocol*)

1. **Langkah 1: Audit Kode (Diagnosis Bau Kode):**
   - Identifikasi duplikasi kode, fungsi gemuk, indentasi dalam, dan variabel tanpa tipe.
2. **Langkah 2: Guard & Isolasi:**
   - Pastikan pemanggilan fungsi atau antarmuka publik tidak berubah (*backward-compatible*) agar program lain yang memanggilnya tidak rusak.
3. **Langkah 3: Restrukturisasi & De-nesting:**
   - Terapkan guard clauses, pecah god function menjadi fungsi modular, hilangkan duplikasi dengan helper.
4. **Langkah 4: Tipe Statis & Konstanta:**
   - Tambahkan Type Hints pada parameter dan return value. Ekstrak seluruh magic number ke konstanta bernama.
5. **Langkah 5: Formatting, Linting & Docstrings:**
   - Rapikan spasi sesuai standar PEP8/Google Style Guide, berikan docstrings yang menjelaskan maksud bisnis, dan uji eksekusi kode untuk memastikan output 100% identik dan bebas error.

---

## 7. Toolchain & Linters Rekomendasi
- **Python:** `ruff` (linter & formatter super cepat), `black` (opinionated formatter), `mypy` (static type checker), `isort` (import sorter).
- **JavaScript / TypeScript:** `prettier` (code formatter), `eslint` (code linter & best practices), `tsc` (type checker).
- **PowerShell:** `PSScriptAnalyzer`.
- **C / C++:** `clang-format`, `clang-tidy`.
