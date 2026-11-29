---
name: python-uv-ruff-tooling
description: Modern ultra-fast Python project setup with uv package manager, ruff linter/formatter, pyproject.toml, and pyright typing
tags: [python, uv, ruff, pyproject, pyright, linting, packaging, tooling]
tier: on-demand
version: 1.0.0
---

# Modern Python Tooling — uv + ruff + pyright

## Install uv (Standalone Binary)
```bash
# Linux / macOS
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows PowerShell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

## Project Lifecycle with uv
```bash
uv init my-service --python 3.12
cd my-service

# Add runtime & dev dependencies (resolves & locks in milliseconds)
uv add fastapi pydantic httpx
uv add --dev pytest pytest-asyncio ruff pyright

# Run commands inside managed venv automatically
uv run pytest
uv run uvicorn app.main:app --reload

# Standalone scripts with inline PEP 723 metadata (zero manual venv)
uv run --with requests script.py

# Install global CLI tools isolated
uv tool install ruff
```

## Production pyproject.toml
```toml
[project]
name = "my-service"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = [
    "fastapi>=0.115.0",
    "httpx>=0.27.0",
]

[dependency-groups]
dev = [
    "pytest>=8.3.0",
    "ruff>=0.7.0",
    "pyright>=1.1.385",
]

[tool.ruff]
target-version = "py311"
line-length = 100

[tool.ruff.lint]
select = ["E", "F", "I", "UP", "B", "SIM", "ASYNC", "RUF"]
ignore = ["E501"]

[tool.ruff.format]
quote-style = "double"
indent-style = "space"

[tool.pyright]
pythonVersion = "3.11"
typeCheckingMode = "standard"
```

## Daily Lint & Format Commands
```bash
uv run ruff check . --fix      # Lint + safe auto-fixes + import sorting
uv run ruff format .           # Black-compatible ultra-fast formatting
uv run pyright                 # Static type verification
uv lock --check                # Verify lockfile matches pyproject.toml (CI)
```

## Docker Integration with uv
```dockerfile
FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project
COPY . .
CMD ["/app/.venv/bin/uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## Tips
- Commit `uv.lock` for applications; omit lockfiles when publishing reusable PyPI libraries.
- Use `uv sync --frozen` in CI/Docker to ensure reproducible builds without network drift.
- Replace separate `black`, `isort`, `flake8`, and `pyupgrade` configs with a single `[tool.ruff]` block.
