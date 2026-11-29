---
name: postgresql-advanced-sql
description: Advanced PostgreSQL CTEs, window functions, JSONB, full-text search, EXPLAIN, indexing
tags: [postgresql, sql, advanced, window-functions, jsonb, full-text-search, indexing]
tier: on-demand
version: 1.0.0
---

# PostgreSQL Advanced SQL

## CTEs
```sql
WITH active AS (
  SELECT id, name FROM users WHERE last_login > NOW() - INTERVAL '30 days'
),
stats AS (
  SELECT user_id, COUNT(*) AS posts FROM posts GROUP BY user_id
)
SELECT a.name, s.posts FROM active a LEFT JOIN stats s ON s.user_id = a.id;

-- Recursive (tree)
WITH RECURSIVE tree AS (
  SELECT id, name, parent_id, 1 AS depth FROM categories WHERE parent_id IS NULL
  UNION ALL
  SELECT c.id, c.name, c.parent_id, t.depth + 1
  FROM categories c JOIN tree t ON t.id = c.parent_id
)
SELECT * FROM tree ORDER BY depth;
```

## Window Functions
```sql
SELECT name, city, order_count,
  RANK() OVER (PARTITION BY city ORDER BY order_count DESC) AS city_rank,
  NTILE(4) OVER (ORDER BY order_count DESC) AS quartile,
  LAG(order_count) OVER (ORDER BY created_at) AS prev_count,
  SUM(order_count) OVER (PARTITION BY city) AS city_total
FROM user_stats;
```

## JSONB
```sql
-- Query
SELECT data->>'name', data->'address'->>'city' FROM profiles;

-- Filter
SELECT * FROM products WHERE metadata @> '{"featured": true}';

-- Non-destructive update
UPDATE profiles SET data = data || '{"verified": true}'::jsonb WHERE id = 1;

-- Index
CREATE INDEX idx_meta ON products USING GIN(metadata);
```

## Full-Text Search
```sql
ALTER TABLE articles ADD COLUMN search_vector tsvector;
UPDATE articles SET search_vector =
  to_tsvector('english', coalesce(title,'') || ' ' || coalesce(body,''));
CREATE INDEX idx_fts ON articles USING GIN(search_vector);

SELECT title, ts_rank(search_vector, query) AS rank
FROM articles, to_tsquery('english', 'postgresql & advanced') AS query
WHERE search_vector @@ query ORDER BY rank DESC LIMIT 20;
```

## EXPLAIN ANALYZE
```sql
EXPLAIN (ANALYZE, BUFFERS, FORMAT TEXT)
SELECT * FROM orders WHERE user_id = 123 AND status = 'pending';
-- Seq Scan on large table = missing index
-- Actual rows >> Estimated = run VACUUM ANALYZE
VACUUM ANALYZE orders;
```

## Indexing
```sql
CREATE INDEX idx_pending ON orders(user_id) WHERE status = 'pending';
CREATE INDEX idx_covering ON posts(user_id) INCLUDE (title, created_at);
CREATE INDEX idx_lower_email ON users(LOWER(email));

-- Find unused indexes
SELECT indexname, idx_scan FROM pg_stat_user_indexes WHERE idx_scan = 0;
```