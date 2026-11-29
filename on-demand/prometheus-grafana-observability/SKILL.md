---
name: prometheus-grafana-observability
description: Observability stack with Prometheus metrics, PromQL queries, Alertmanager rules, Grafana dashboards, and FastAPI/Node instrumentation
tags: [prometheus, grafana, observability, monitoring, promql, alerting, docker]
tier: on-demand
version: 1.0.0
---

# Prometheus & Grafana Observability

## Docker Compose Stack
```yaml
services:
  prometheus:
    image: prom/prometheus:v2.54.1
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml:ro
      - ./alerts.yml:/etc/prometheus/alerts.yml:ro
      - prom_data:/prometheus
    command:
      - "--config.file=/etc/prometheus/prometheus.yml"
      - "--storage.tsdb.retention.time=15d"
    ports: ["9090:9090"]

  grafana:
    image: grafana/grafana:11.2.0
    environment:
      GF_SECURITY_ADMIN_PASSWORD: "${GRAFANA_PASSWORD:-admin}"
    volumes:
      - grafana_data:/var/lib/grafana
    ports: ["3000:3000"]

volumes:
  prom_data:
  grafana_data:
```

## prometheus.yml
```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

rule_files:
  - /etc/prometheus/alerts.yml

scrape_configs:
  - job_name: "api"
    metrics_path: /metrics
    static_configs:
      - targets: ["api:8000"]
```

## FastAPI Instrumentation
```python
import time
from fastapi import FastAPI, Request, Response
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

HTTP_REQUESTS = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "route", "status"],
)
HTTP_LATENCY = Histogram(
    "http_request_duration_seconds",
    "Request latency in seconds",
    ["method", "route"],
    buckets=(0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0),
)

app = FastAPI()

@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    route = request.scope.get("route")
    route_path = route.path if route else request.url.path
    HTTP_REQUESTS.labels(request.method, route_path, response.status_code).inc()
    HTTP_LATENCY.labels(request.method, route_path).observe(time.perf_counter() - start)
    return response

@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
```

## Essential PromQL Queries (RED Method)
```promql
# Request Rate (req/s)
sum(rate(http_requests_total[5m])) by (route)

# Error Ratio (5xx %)
sum(rate(http_requests_total{status=~"5.."}[5m]))
/ sum(rate(http_requests_total[5m])) * 100

# P95 Latency
histogram_quantile(0.95, sum(rate(http_request_duration_seconds_bucket[5m])) by (le, route))
```

## Alert Rules (alerts.yml)
```yaml
groups:
  - name: api-alerts
    rules:
      - alert: HighErrorRate
        expr: sum(rate(http_requests_total{status=~"5.."}[5m])) / sum(rate(http_requests_total[5m])) > 0.05
        for: 5m
        labels: { severity: critical }
        annotations:
          summary: "5xx error rate above 5% for 5 minutes"
```

## Best Practices
- Avoid high-cardinality labels (never put `user_id`, `email`, or full raw URLs with IDs in metric labels).
- Use `request.scope["route"].path` (template `/users/{id}`) instead of concrete paths.
- Apply the RED method for services (Rate, Errors, Duration) and USE method for infrastructure (Utilization, Saturation, Errors).
