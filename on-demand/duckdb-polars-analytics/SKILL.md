---
name: duckdb-polars-analytics
description: High-speed local analytics and ETL pipelines with DuckDB SQL, Polars LazyFrames, and partitioned Parquet files
tags: [duckdb, polars, parquet, python, sql, analytics, etl, data-engineering]
tier: on-demand
version: 1.0.0
---

# DuckDB & Polars — Fast Local Analytics

## Install
```bash
pip install duckdb polars pyarrow
```

## Polars LazyFrame Pipeline (Out-of-Core Streaming)
```python
import polars as pl

# Scan CSV/Parquet lazily — predicate & projection pushdown skip unused columns/rows
q = (
    pl.scan_parquet("data/events/*.parquet")
    .filter(pl.col("status") == "completed")
    .with_columns([
        pl.col("timestamp").str.to_datetime().alias("ts"),
        (pl.col("qty") * pl.col("unit_price")).alias("revenue"),
    ])
    .group_by([pl.col("ts").dt.truncate("1d").alias("day"), "category"])
    .agg([
        pl.len().alias("orders"),
        pl.col("revenue").sum().alias("total_revenue"),
        pl.col("revenue").quantile(0.95).alias("p95_revenue"),
    ])
    .sort(["day", "total_revenue"], descending=[False, True])
)

# Streaming execution handles larger-than-RAM datasets
df = q.collect(engine="streaming")
df.write_parquet("output/daily_summary.parquet", compression="zstd")
```

## DuckDB SQL Directly on Parquet / CSV / Polars
```python
import duckdb

con = duckdb.connect()  # In-memory analytical engine

# Query remote or local Parquet/CSV/JSON with zero import step
res = con.execute("""
    SELECT
        category,
        COUNT(*) AS tx_count,
        ROUND(SUM(qty * unit_price), 2) AS revenue,
        APPROX_QUANTILE(qty * unit_price, 0.99) AS p99_order
    FROM read_parquet('data/events/*.parquet')
    WHERE event_date >= DATE '2026-01-01'
    GROUP BY category
    ORDER BY revenue DESC
""").pl()  # Zero-copy return directly as Polars DataFrame

print(res)
```

## Partitioned Export & CSV Conversion
```python
# Convert huge messy CSV to compressed, partitioned Parquet via DuckDB
con.execute("""
    COPY (
        SELECT *, strftime(created_at, '%Y-%m') AS ym
        FROM read_csv('raw_dump.csv', ignore_errors=true, auto_detect=true)
    )
    TO 'lake/events' (FORMAT PARQUET, PARTITION_BY (ym), COMPRESSION ZSTD);
""")
```

## Zero-Copy Interop (DuckDB <-> Polars)
```python
pl_df = pl.DataFrame({"id": [1, 2, 3], "val": [10.5, 20.0, 15.2]})
# DuckDB reads Python variable `pl_df` directly via Apache Arrow without copying
top = duckdb.sql("SELECT * FROM pl_df WHERE val > 12 ORDER BY val DESC").pl()
```

## Performance Tips
- Always prefer `pl.scan_parquet` / `LazyFrame` over `pl.read_parquet` for multi-GB datasets.
- Use `ZSTD` compression on Parquet for great compression ratio and fast decompression.
- Partition large datasets by `year/month` so queries with date filters skip entire directories.
- Avoid Python `.map_elements()` in Polars; express logic with native `pl.*` expressions for vectorized Rust speed.
