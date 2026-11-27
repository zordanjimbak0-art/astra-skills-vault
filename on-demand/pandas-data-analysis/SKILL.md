---
name: pandas-data-analysis
description: "Manipulasi dan analisis data tabular Python Pandas."
---

# Pandas Data Analysis & Exploration

Modul keahlian komprehensif untuk manipulasi, pembersihan, agregasi data tabular berkecepatan tinggi, dan analisis data eksploratif (EDA) menggunakan pustaka Python Pandas yang terintegrasi dengan Matplotlib dan Seaborn.

## Deskripsi
Keahlian ini mencakup penguasaan struktur data dua dimensi (`DataFrame`) dan satu dimensi (`Series`), operasi pengindeksan berbasis label (`.loc`) maupun posisi integer (`.iloc`), pembersihan data hilang (*missing values*), deduplikasi, penggabungan relasional (*merge*, *join*, *concat*), agregasi multi-level (*GroupBy*, *Pivot Table*, *Crosstab*), pemrosesan deret waktu (*time-series*), serta visualisasi statistik untuk ekstraksi *actionable insights*.

## Kapan Menggunakan
- **Eksplorasi Dataset:** Menganalisis ringkasan statistik, distribusi nilai, korelasi, dan anomali dataset tabular (CSV, Parquet, Excel, SQLite, PostgreSQL).
- **Data Wrangling & Cleaning:** Normalisasi format kolom, perbaikan tipe data, imputasi nilai kosong (`NaN`), dan parsing format tanggal/waktu.
- **Transformasi & Agregasi Fitur:** Membuat pivot table, agregasi metrik performa (KPI, gameplay telemetry, transaksi finansial), dan reshaping data (`melt`, `pivot`, `unstack`).
- **Persiapan Data Pipeline Machine Learning:** Feature engineering sebelum diteruskan ke model Scikit-learn atau deep learning framework.

## Prosedur Standar Eksekusi

### 1. Ingestion Data & Inspeksi Profiling Awal
Muat data dengan tipe kompresi optimal dan periksa konsumsi memori serta integritas tipe:
```python
import pandas as pd
import numpy as np

# Baca data dengan backend PyArrow untuk efisiensi RAM dan kecepatan
df = pd.read_parquet("telemetry_data.parquet")
# Atau CSV dengan tipe eksplisit
# df = pd.read_csv("data.csv", dtype={"user_id": "int64", "level": "int32"})

print("Dimensi:", df.shape)
print("Tipe & Memori:\n", df.info(memory_usage="deep"))
print("Statistik Deskriptif:\n", df.describe(include="all"))
```

### 2. Pembersihan & Normalisasi Data
Lakukan imputasi nilai hilang, filtering outlier, dan normalisasi tipe data:
```python
# Hapus duplikat berdasarkan kunci unik
df = df.drop_duplicates(subset=["session_id", "timestamp"])

# Konversi kolom waktu menjadi datetime berindeks UTC
df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)

# Optimasi tipe kategorikal untuk menghemat penggunaan RAM
df["game_mode"] = df["game_mode"].astype("category")

# Penanganan missing values terarah
df["score"] = df["score"].fillna(0)
df["latency_ms"] = df["latency_ms"].fillna(df["latency_ms"].median())
```

### 3. Querying & Manipulasi Tingkat Lanjut
Gunakan ekspresi boolean efisien atau engine `.query()`:
```python
# Filtering multi-kondisi berkecepatan tinggi
filtered_df = df.query("latency_ms < 150 and score >= 1000")

# Conditional feature creation dengan np.select
conditions = [
    (filtered_df["score"] >= 5000),
    (filtered_df["score"] >= 2000),
]
choices = ["Gold", "Silver"]
filtered_df["tier"] = np.select(conditions, choices, default="Bronze")
```

### 4. Agregasi & Reshaping (GroupBy & Pivot Tables)
```python
# Agregasi multi-kolom dengan nama kustom
agg_summary = df.groupby(["game_mode", "tier"], observed=False).agg(
    total_players=("player_id", "nunique"),
    avg_score=("score", "mean"),
    max_score=("score", "max"),
    p95_latency=("latency_ms", lambda x: np.percentile(x.dropna(), 95))
).reset_index()

# Pivot table untuk matriks komparasi
pivot_matrix = pd.pivot_table(
    df,
    values="score",
    index="game_mode",
    columns="tier",
    aggfunc="mean",
    fill_value=0
)
```

### 5. Visualisasi Statistik
Integrasikan dengan Seaborn dan Matplotlib untuk menghasilkan grafik informatif:
```python
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")
fig, ax = plt.subplots(1, 2, figsize=(14, 5))

# Distribusi latensi berdasarkan tier
sns.boxplot(data=df, x="tier", y="latency_ms", ax=ax[0], palette="Set2")
ax[0].set_title("Distribusi Latensi per Tier")

# Heatmap korelasi
numeric_cols = df.select_dtypes(include=[np.number]).columns
sns.heatmap(df[numeric_cols].corr(), annot=True, cmap="Blues", fmt=".2f", ax=ax[1])
ax[1].set_title("Matriks Korelasi Numerik")

plt.tight_layout()
plt.savefig("eda_summary.png", dpi=300)
plt.close()
```

## Best Practices
- **Prioritaskan Vektorisasi:** Hindari iterasi baris manual seperti `for index, row in df.iterrows():`. Gunakan operasi kolom tervektorisasi (*vectorized operations*) atau NumPy array untuk kecepatan hingga ribuan kali lipat.
- **Downcasting Tipe Data:** Konversi `int64` ke `int32`/`int16` dan `float64` ke `float32` jika rentang nilai memungkinkan, serta manfaatkan tipe `category` untuk string dengan kardinalitas rendah guna memangkas konsumsi RAM hingga 80%.
- **Gunakan Format Parquet/Feather:** Untuk dataset besar, hindari penyimpanan berulang dalam format CSV mentah; gunakan Apache Parquet yang memiliki kompresi kolom bawaan dan skema tipe ketat.
- **Hindari SettingWithCopyWarning:** Selalu gunakan `.loc[row_indexer, col_indexer] = value` saat memodifikasi subset data atau panggil `.copy()` secara eksplisit sebelum melakukan mutasi.

## Referensi Tools
- **Pustaka Utama:** `pandas`, `numpy`, `pyarrow`, `fastparquet`
- **Visualisasi:** `matplotlib`, `seaborn`, `plotly`
- **Profiling Cepat:** `ydata-profiling`
