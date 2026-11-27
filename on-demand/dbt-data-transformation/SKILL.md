---
name: dbt-data-transformation
description: "Transformasi data warehouse menggunakan dbt (data build tool)."
---

# dbt (Data Build Tool) Warehouse Transformation

Modul keahlian standardisasi rekayasa analitik (*analytics engineering*) dan transformasi data warehouse menggunakan dbt (data build tool): modulasi SQL, materialisasi bertingkat (*view*, *table*, *incremental*), pengujian kualitas data otomatis, Jinja templating, dan dokumentasi silsilah data (*data lineage*).

## Deskripsi
Keahlian ini mencakup penerapan prinsip software engineering pada transformasi SQL di dalam cloud data warehouse maupun engine OLAP lokal (DuckDB, PostgreSQL, ClickHouse, BigQuery, Snowflake). Meliputi arsitektur pemodelan dimensional modular (Staging, Intermediate, Marts), pengelolaan dependensi dinamis via fungsi `ref()` dan `source()`, penanganan pembaruan data inkremental, assertion testing skema data, serta pembuatan dokumentasi visual interaktif.

## Kapan Menggunakan
- **Transformasi Data Warehouse (ELT):** Mengubah data mentah (*raw data*) yang telah dimuat di warehouse menjadi tabel fakta (*fact tables*) dan tabel dimensi (*dimension tables*) yang bersih dan siap dianalisis.
- **Strategi Materialisasi Inkremental:** Memperbarui tabel fakta berukuran masif (jutaan baris) hanya dengan memproses record baru atau yang mengalami modifikasi sejak eksekusi terakhir.
- **Validasi Kualitas Data Otomatis:** Memastikan tidak ada nilai null pada primary key, menjamin keunikan ID, serta menguji integritas referensial antar-tabel secara otomatis dalam CI/CD pipeline.
- **Dokumentasi & Silsilah Data (Lineage Graph):** Melacak jejak asal-usul setiap kolom metrik dari source mentah hingga laporan dashboard BI.

## Prosedur Standar Eksekusi

### 1. Struktur Arsitektur Layer Proyek dbt
Susun direktori model sesuai hierarki standar industri:
```
dbt_project/
├── dbt_project.yml
├── profiles.yml
├── models/
│   ├── staging/          # stg_<source>__<entities>.sql (1:1 dengan raw, pembersihan tipe data)
│   │   ├── _sources.yml
│   │   └── stg_game_events.sql
│   ├── intermediate/     # int_<business_concept>.sql (Join & logika bisnis kompleks)
│   │   └── int_player_sessions.sql
│   └── marts/            # fct_<name>.sql & dim_<name>.sql (Model siap konsumsi BI)
│       └── fct_player_retention.sql
└── tests/
```

### 2. Definisi Source & Data Testing Skema (`_sources.yml`)
Deklarasikan tabel sumber mentah beserta uji validasi integritas:
```yaml
version: 2

sources:
  - name: raw_telemetry
    database: analytics_db
    schema: raw
    tables:
      - name: telemetry_events
        description: "Log event mentah langsung dari backend game cluster."
        columns:
          - name: event_id
            description: "Kunci primer unik setiap event."
            tests:
              - unique
              - not_null
          - name: player_id
            tests:
              - not_null
          - name: platform
            tests:
              - accepted_values:
                  values: ['PC', 'PlayStation', 'Xbox', 'Mobile']
```

### 3. Pemodelan Staging (`stg_game_events.sql`)
Lakukan type-casting eksplisit dan standardisasi penamaan kolom:
```sql
with source_data as (
    select * from {{ source('raw_telemetry', 'telemetry_events') }}
),

renamed_and_cleaned as (
    select
        cast(event_id as varchar(64)) as event_id,
        cast(player_id as varchar(64)) as player_id,
        lower(trim(event_name)) as event_name,
        cast(latency_ms as integer) as latency_ms,
        cast(created_at as timestamp) as event_at
    from source_data
)

select * from renamed_and_cleaned
```

### 4. Materialisasi Inkremental pada Marts (`fct_player_events.sql`)
Gunakan strategi `incremental` dengan filter `is_incremental()` untuk performa tinggi pada dataset besar:
```sql
{{
    config(
        materialized='incremental',
        unique_key='event_id',
        on_schema_change='sync_all_columns',
        incremental_strategy='merge'
    )
}}

with stage_events as (
    select * from {{ ref('stg_game_events') }}
)

select
    event_id,
    player_id,
    event_name,
    latency_ms,
    event_at,
    current_timestamp as dbt_updated_at
from stage_events

{% if is_incremental() %}
    -- Filter hanya baris baru sejak eksekusi run terakhir
    where event_at > (select max(event_at) from {{ this }})
{% endif %}
```

### 5. Eksekusi Model, Pengujian, dan Pembangkitan Dokumentasi
Jalankan perintah dbt CLI untuk orkestrasi transformasi:
```bash
# Uji koneksi ke database warehouse
dbt debug

# Kompilasi dan jalankan transformasi model spesifik
dbt run --select marts.fct_player_events

# Jalankan seluruh test validasi (schema & custom tests)
dbt test

# Buat katalog dokumentasi lineage graph dan sajikan secara lokal
dbt docs generate
dbt docs serve --port 8080
```

## Best Practices
- **Gunakan Fungsi `ref()` dan `source()` Secara Konsisten:** Jangan pernah menuliskan nama tabel database statis secara *hardcoded* (seperti `FROM analytics_db.raw.users`). Gunakan sintaks Jinja `{{ source(...) }}` dan `{{ ref(...) }}` agar dbt dapat secara otomatis membangun *Directed Acyclic Graph (DAG)* silsilah data.
- **Terapkan Model Inkremental untuk Dataset Raksasa:** Gunakan konfigurasi `materialized='incremental'` dengan `unique_key` terdefinisi pada tabel fakta berukuran jutaan entri untuk memangkas waktu proses dari hitungan jam menjadi hitungan detik.
- **Patuhi Arsitektur Medallion / Staging-Intermediate-Marts:** Jaga agar model staging bersifat ringan dan hanya melakukan pembersihan tipe data, kumpulkan logika bisnis kompleks pada intermediate, dan sajikan bentuk Star Schema pada marts.
- **Sertakan Dokumentasi dan Assertion Test Sejak Awal:** Selalu tambahkan minimal uji `unique` dan `not_null` pada setiap kolom ID di file `.yml` untuk mencegah kerusakan data merembes ke dashboard analitik.

## Referensi Tools
- **Pustaka Inti:** `dbt-core`
- **Adapter Driver Warehouse:** `dbt-duckdb`, `dbt-postgres`, `dbt-snowflake`, `dbt-bigquery`, `dbt-clickhouse`
- **Utility & Akselerator:** `dbt-codegen`, `dbt-expectations`, SQLFluff (SQL linter)
