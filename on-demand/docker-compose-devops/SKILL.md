---
name: docker-compose-devops
description: Docker Compose production stacks with health checks, multi-stage Dockerfiles, secrets
tags: [docker, docker-compose, devops, production, containers, health-checks]
tier: on-demand
version: 1.0.0
---

# Docker Compose — Production DevOps

## Multi-Stage Dockerfile (Python)
```dockerfile
FROM python:3.12-slim AS builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.12-slim AS runtime
WORKDIR /app
COPY --from=builder /install /usr/local
COPY . .
RUN adduser --disabled-password --gecos '' appuser && chown -R appuser /app
USER appuser
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

## Production docker-compose.yml
```yaml
name: myapp
services:
  api:
    build: { context: ./backend, target: runtime }
    restart: unless-stopped
    env_file: .env
    ports: ['8000:8000']
    depends_on:
      db: { condition: service_healthy }
    networks: [internal, external]
    healthcheck:
      test: ['CMD', 'curl', '-f', 'http://localhost:8000/health']
      interval: 30s
      timeout: 10s
      retries: 3
  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: appdb
      POSTGRES_PASSWORD: '${DB_PASSWORD}'
    volumes: [pgdata:/var/lib/postgresql/data]
    networks: [internal]
    healthcheck:
      test: ['CMD-SHELL', 'pg_isready -U postgres']
      interval: 10s
      retries: 5
  redis:
    image: redis:7-alpine
    command: redis-server --requirepass '${REDIS_PASSWORD}' --maxmemory 256mb
    networks: [internal]
networks:
  internal: { internal: true }
  external:
volumes:
  pgdata:
```

## Essential Commands
```bash
docker compose up -d --build
docker compose logs -f api
docker compose exec api bash
docker compose down -v
docker stats
docker system prune -af --volumes
```

## Tips
- Never put secrets directly in compose — use .env or Docker Secrets
- Use condition: service_healthy for startup ordering
- Always set memory limits to prevent OOM kills
- Use named volumes in production for better I/O