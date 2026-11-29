---
name: github-actions-cicd
description: GitHub Actions CI/CD with matrix builds, Docker GHCR push, SSH deploy, caching
tags: [github-actions, cicd, docker, devops, automation, deployment]
tier: on-demand
version: 1.0.0
---

# GitHub Actions CI/CD — Production Workflows

## Full Pipeline (.github/workflows/ci-cd.yml)
```yaml
name: CI/CD
on:
  push: { branches: [main, develop] }
  pull_request: { branches: [main] }

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix: { python-version: ['3.11', '3.12'] }
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: '${{ matrix.python-version }}', cache: pip }
      - run: pip install -r requirements-dev.txt
      - run: pytest --cov=app --cov-report=xml -x

  build-push:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    permissions: { contents: read, packages: write }
    steps:
      - uses: actions/checkout@v4
      - uses: docker/setup-buildx-action@v3
      - uses: docker/login-action@v3
        with: { registry: ghcr.io, username: '${{ github.actor }}', password: '${{ secrets.GITHUB_TOKEN }}' }
      - uses: docker/build-push-action@v5
        with:
          context: .
          push: true
          tags: ghcr.io/${{ github.repository }}:latest
          cache-from: type=gha
          cache-to: type=gha,mode=max

  deploy:
    needs: build-push
    runs-on: ubuntu-latest
    environment: production
    steps:
      - uses: appleboy/ssh-action@v1
        with:
          host: '${{ secrets.SERVER_HOST }}'
          username: '${{ secrets.SERVER_USER }}'
          key: '${{ secrets.SSH_PRIVATE_KEY }}'
          script: |
            docker pull ghcr.io/${{ github.repository }}:latest
            docker stop myapp || true && docker rm myapp || true
            docker run -d --name myapp --restart unless-stopped -p 8000:8000 ghcr.io/${{ github.repository }}:latest
```

## Tips
- Use environment: production for manual approval gates
- workflow_dispatch for manual triggers with inputs
- Use concurrency to cancel in-progress runs on new push
- Artifact upload: actions/upload-artifact@v4 for test reports