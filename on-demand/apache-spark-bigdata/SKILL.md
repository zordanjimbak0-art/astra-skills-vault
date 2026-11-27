---
name: apache-spark-bigdata
description: "Pemrosesan data besar Apache Spark, RDD transformations, Spark SQL."
---

# Apache Spark & Big Data Engineering

Modul keahlian pemrosesan data besar terdistribusi (*distributed big data processing*) menggunakan Apache Spark dan PySpark: optimasi engine Catalyst Optimizer, transformasi RDD/DataFrame, query Spark SQL analitik skala besar, streaming terstruktur (*Structured Streaming*), dan pipeline MLlib.

## Deskripsi
Keahlian ini mencakup arsitektur komputasi kluster Spark terdistribusi (Driver, Executor, Master, Workers) untuk menangani volume data terabyte hingga petabyte. Meliputi pengelolaan partisi data (*partitioning*, *repartition*, *coalesce*), eliminasi bottleneck *data skew*, optimasi join (*Broadcast Hash Join* vs *Sort Merge Join*), interaksi dengan format kolumnar (Apache Parquet, ORC, Delta Lake), serta pengolahan deret data real-time (*micro-batching*).

## Kapan Menggunakan
- **Volume Data Skala Masif:** Mengolah log telemetri gameplay, audit jejak transaksi, atau rekaman clickstream berukuran puluhan gigabyte hingga ratusan terabyte yang melampaui batas kapasitas RAM single-node.
- **Pipeline ETL Data Lake:** Membaca, mentransformasikan, dan menulis jutaan file Parquet/Delta Lake terkompresi Snappy di penyimpanan terdistribusi (HDFS, MinIO, AWS S3, Azure Blob).
- **Streaming Telemetri Real-Time:** Mengonsumsi pesan dari Apache Kafka dengan latensi sub-detik (*end-to-end exactly-once processing*).
- **Machine Learning Skala Besar:** Melatih algoritma klasifikasi, regresi, atau Collaborative Filtering (ALS recommender) pada dataset berskala ratusan juta entri menggunakan Spark MLlib.

## Prosedur Standar Eksekusi

### 1. Inisialisasi SparkSession dengan Konfigurasi Teroptimasi
Buat sesi Spark dengan tuning alokasi memori, shuffle partitions, dan serializer Kryo:
```python
from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.window import Window

spark = SparkSession.builder \
    .appName("ASTRA_BigData_TelemetryProcessor") \
    .master("local[*]") \
    .config("spark.driver.memory", "8g") \
    .config("spark.executor.memory", "16g") \
    .config("spark.sql.shuffle.partitions", "200") \
    .config("spark.sql.execution.arrow.pyspark.enabled", "true") \
    .config("spark.serializer", "org.apache.spark.serializer.KryoSerializer") \
    .getOrCreate()
```

### 2. Ingestion Parquet & Skema Eksplisit
Hindari *schema inference* yang memicu pemindaian seluruh file:
```python
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, TimestampType, DoubleType

telemetry_schema = StructType([
    StructField("session_id", StringType(), False),
    StructField("user_id", StringType(), False),
    StructField("event_type", StringType(), False),
    StructField("fps_rate", DoubleType(), True),
    StructField("ping_ms", IntegerType(), True),
    StructField("event_time", TimestampType(), False)
])

df = spark.read \
    .schema(telemetry_schema) \
    .parquet("data/lake/telemetry/*.parquet")
```

### 3. Transformasi DataFrame Terdistribusi & Window Functions
Lakukan agregasi bergerak dan perankingan tanpa memicu pertukaran (*shuffle*) data berlebih:
```python
# Window spec dipartisi per user diurutkan waktu
user_window = Window.partitionBy("user_id").orderBy("event_time")

# Hitung moving average latensi dan deteksi lagging berturut-turut
processed_df = df.filter(F.col("fps_rate").isNotNull()) \
    .withColumn("avg_fps_5min", F.avg("fps_rate").over(user_window.rowsBetween(-5, 0))) \
    .withColumn("is_stuttering", F.when(F.col("fps_rate") < 30.0, 1).otherwise(0)) \
    .withColumn("event_date", F.to_date("event_time"))

# Broadcast Hash Join untuk tabel dimensi referensi kecil
player_profiles = spark.read.parquet("data/lake/dim_players.parquet")
enriched_df = processed_df.join(
    F.broadcast(player_profiles),
    on="user_id",
    how="inner"
)
```

### 4. Menulis Output Terpartisi (Parquet / Delta Lake)
Simpan hasil dengan partisi kolom tanggal agar query analitik cepat:
```python
enriched_df.write \
    .mode("overwrite") \
    .partitionBy("event_date") \
    .option("compression", "snappy") \
    .parquet("data/warehouse/mart_user_experience/")
```

### 5. Structured Streaming dari Kafka
Eksekusi pemrosesan aliran data real-time:
```python
streaming_df = spark.readStream \
    .format("kafka") \
    .option("kafka.bootstrap.servers", "localhost:9092") \
    .option("subscribe", "game_events") \
    .load()

parsed_stream = streaming_df.selectExpr("CAST(value AS STRING) as json_payload") \
    .select(F.from_json("json_payload", telemetry_schema).alias("data")) \
    .select("data.*")

query = parsed_stream.writeStream \
    .format("parquet") \
    .option("path", "data/lake/streaming_sink/") \
    .option("checkpointLocation", "data/lake/checkpoints/") \
    .trigger(processingTime="10 seconds") \
    .start()
```

## Best Practices
- **Gunakan Broadcast Join untuk Tabel Kecil:** Jika menggabungkan dataset besar dengan tabel lookup dimensi (< 100MB), bungkus tabel kecil dengan `F.broadcast()` untuk menghindari pertukaran data masif antar node (*shuffle stage*).
- **Hindari Panggilan `.collect()`:** Jangan pernah memanggil `df.collect()` pada dataset berskala besar ke node driver; gunakan `.take(n)`, `.head(n)`, atau aggregasi `df.count()` untuk mencegah *OutOfMemoryError* pada Driver.
- **Kendalikan Jumlah Partisi Shuffle:** Standar default `spark.sql.shuffle.partitions` adalah 200. Jika memproses data kecil di mesin lokal, perkecil menjadi `4` atau `8`. Sebaliknya, naikkan jika memproses terabyte data untuk menghindari spill ke disk.
- **Pahami Perbedaan `repartition()` vs `coalesce()`:** Gunakan `coalesce(n)` saat memperkecil partisi tanpa shuffling penuh jaringan; gunakan `repartition(n)` hanya jika ingin mendistribusikan data secara merata atau meningkatkan jumlah partisi.

## Referensi Tools
- **Pustaka Inti:** `pyspark`, `delta-spark`
- **Dashboard & Diagnostik:** Spark Web UI (port 4040/18080), Ganglia
- **Format Penyimpanan:** Apache Parquet, Apache ORC, Delta Lake, Iceberg
