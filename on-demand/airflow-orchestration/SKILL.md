---
name: airflow-orchestration
description: "Orkestrasi workflow data Apache Airflow, DAG scheduling."
---

# Apache Airflow Workflow Orchestration

Modul keahlian orkestrasi alur kerja (*data pipeline workflow orchestration*) menggunakan Apache Airflow modern berbasis TaskFlow API (`@dag`, `@task`), penjadwalan DAG berkeandalan tinggi, sensor pemicu, dynamic task mapping, dan penanganan kegagalan otomatis.

## Deskripsi
Keahlian ini mencakup perancangan arsitektur Directed Acyclic Graphs (DAG) yang tangguh, modular, dan idempotent. Fokus meliputi manajemen dependensi antar-tugas (*task dependencies*), mekanisme pertukaran data ringan (*XComs*), sensor pemantau ketersediaan file/data eksternal, konfigurasi retry backoff dinamis, isolasi lingkungan eksekusi (Docker/Kubernetes Operator), serta notifikasi terpusat ketika terjadi anomali pipeline.

## Kapan Menggunakan
- **Penjadwalan Pipeline Batch Reguler:** Menjalankan pipeline ETL/ELT harian, mingguan, atau tiap interval waktu tertentu dengan presisi cron ekspresi.
- **Koordinasi Multi-Sistem Kompleks:** Mengatur eksekusi berurutan antara ekstraksi API, transformasi dbt, komputasi PySpark, dan pemuatan akhir ke Data Warehouse.
- **Manajemen Ketergantungan Data:** Memastikan task analitik hilir (*downstream*) hanya dieksekusi setelah file data mentah hulu (*upstream*) selesai diunggah dan lolos verifikasi sensor.
- **Alerting & Pemantauan SLA:** Mengirimkan sinyal notifikasi insiden via Discord/Slack webhook saat tugas gagal atau melewati batas Service Level Agreement (SLA).

## Prosedur Standar Eksekusi

### 1. Struktur Standar Repositori Airflow
Kelola kode Airflow dengan pemisahan direktori terstruktur:
```
airflow_home/
├── dags/
│   ├── telemetry_etl_dag.py
│   └── maintenance_cleanup_dag.py
├── plugins/
│   └── hooks/
├── include/
│   └── sql/
└── config/
```

### 2. Penulisan DAG Menggunakan TaskFlow API Modern
Gunakan decorator `@dag` dan `@task` untuk sintaks Pythonik yang bersih dan transfer data XCom otomatis:
```python
from datetime import datetime, timedelta
from airflow.decorators import dag, task
from airflow.operators.bash import BashOperator

default_args = {
    "owner": "astra_daffa",
    "depends_on_past": False,
    "email_on_failure": False,
    "retries": 3,
    "retry_delay": timedelta(minutes=5),
    "retry_exponential_backoff": True,
}

@dag(
    dag_id="game_telemetry_orchestration",
    default_args=default_args,
    description="Pipeline ingest telemetri game, validasi sensor, dan agregasi data mart",
    schedule="0 2 * * *", # Berjalan setiap hari jam 02:00 UTC
    start_date=datetime(2026, 9, 1),
    catchup=False,
    max_active_runs=1,
    tags=["telemetry", "etl", "game_analytics"]
)
def game_telemetry_pipeline():

    @task
    def extract_telemetry_logs() -> str:
        """Ekstraksi log raw dari server game dan kembalikan staging path."""
        staging_file = "/opt/airflow/data/staging/telemetry_latest.json"
        # Logika ekstraksi data
        return staging_file

    @task
    def validate_and_transform(file_path: str) -> dict:
        """Validasi integritas schema file dan jalankan pembersihan data."""
        import json
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        total_records = len(data)
        return {"status": "SUCCESS", "record_count": total_records}

    # Task berbasis BashOperator untuk mengeksekusi script eksternal
    run_dbt_models = BashOperator(
        task_id="run_dbt_transformations",
        bash_command="dbt run --select marts.telemetry --profiles-dir /opt/airflow/dbt/"
    )

    @task
    def notify_completion(metrics: dict):
        """Kirim notifikasi status keberhasilan pipeline."""
        print(f"Pipeline selesai sukses! Total diproses: {metrics['record_count']} baris.")

    # Alur dependensi tugas (Task Dependency Graph)
    raw_file = extract_telemetry_logs()
    transform_metrics = validate_and_transform(raw_file)
    raw_file >> transform_metrics >> run_dbt_models >> notify_completion(transform_metrics)

dag_instance = game_telemetry_pipeline()
```

### 3. Pemanfaatan Sensor untuk Pengecekan Kondisi Eksternal
Tunggu ketersediaan file atau partisi database sebelum melanjutkan:
```python
from airflow.sensors.filesystem import FileSensor

wait_for_raw_dump = FileSensor(
    task_id="wait_for_raw_dump",
    filepath="/opt/airflow/data/incoming/ready.flag",
    fs_conn_id="fs_default",
    poke_interval=60, # Periksa setiap 60 detik
    timeout=3600,     # Batas waktu maksimal 1 jam
    mode="reschedule" # Mode 'reschedule' melepaskan slot worker saat menunggu
)
```

### 4. Dynamic Task Mapping (Pemetaan Tugas Dinamis)
Proses batch file secara paralel berdasarkan daftar partisi dinamis:
```python
@task
def get_partitions() -> list[str]:
    return ["partition_2026_09_10", "partition_2026_09_11", "partition_2026_09_12"]

@task
def process_partition(partition_name: str):
    print(f"Memproses partisi paralel: {partition_name}")

# Airflow 2.x Dynamic Task Mapping menggunakan .expand()
partitions = get_partitions()
process_partition.expand(partition_name=partitions)
```

### 5. Validasi & Pengujian Sintaks DAG Sebelum Deployment
Lakukan uji parsing Python dan simulasi eksekusi tanpa menunggu penjadwal:
```bash
# Validasi sintaks dan runtime parsing DAG
python airflow_home/dags/game_telemetry_dag.py

# Uji eksekusi tugas tertentu secara mandiri (Airflow CLI test)
airflow tasks test game_telemetry_orchestration extract_telemetry_logs 2026-09-13
```

## Best Practices
- **Jaga File DAG Tetap Ringan (*Top-Level Code Minimization*):** Jangan pernah menaruh koneksi database, komputasi berat, atau panggilan HTTP di luar fungsi task (`@task`). Airflow scheduler mem-parsing seluruh file DAG setiap beberapa detik; kode lambat di level global akan melumpuhkan scheduler.
- **Gunakan Mode `reschedule` pada Sensor:** Selalu set `mode='reschedule'` alih-alih default `mode='poke'` untuk sensor berdurasi panjang, agar slot worker tidak terblokir saat menunggu ketersediaan file atau event.
- **Pastikan Tugas Bersifat Idempotent:** Desain setiap task agar saat di-restart atau di-rerun berulang kali pada rentang tanggal yang sama (*backfill*), hasil data akhir tetap konsisten dan tidak menghasilkan duplikasi baris.
- **Matikan `catchup` Kecuali Sangat Dibutuhkan:** Set `catchup=False` pada DAG baru untuk mencegah Airflow secara otomatis mengeksekusi ratusan run dari `start_date` di masa lampau secara serempak.

## Referensi Tools
- **Platform Inti:** `apache-airflow`, CeleryExecutor / KubernetesExecutor
- **Integrasi Provider:** `apache-airflow-providers-postgres`, `apache-airflow-providers-docker`, `apache-airflow-providers-slack`
- **Development Tooling:** Astro CLI (`astro dev`), Docker Compose
