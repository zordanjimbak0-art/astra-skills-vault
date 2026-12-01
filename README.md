# ASTRA Skills Vault

> **410 production-ready AI agent skills** — open source, cross-platform, organized in 3 token-efficient tiers.

A curated library of practical skills for AI coding agents (Antigravity / Gemini, Claude Code, Cursor, Copilot, OpenCode, Ollama). Each skill is a self-contained `SKILL.md` file with workflows, patterns, and production-ready code snippets.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Skills](https://img.shields.io/badge/Skills-410-blue)](catalog.json)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

---

## Quick Start

### Option 1: Universal Skill Activator (Recommended)

Fetch skills on demand directly into a temporary staging folder without bloating your agent's permanent context window. Works on **Windows, Linux, and macOS** with **Python 3.9+** and zero required third-party packages.

```bash
# Download the universal skill activator
curl -O https://raw.githubusercontent.com/zordanjimbak0-art/astra-skills-vault/main/skill_activator.py

# Check status and catalog count
python skill_activator.py --status

# Fetch a skill on-demand (reads from raw.githubusercontent.com, no API rate limits)
python skill_activator.py --use "fastapi"
# Windows stage: %TEMP%\astra_github_skills\<skill-name>\SKILL.md
# Linux/macOS  : /tmp/astra_github_skills/<skill-name>/SKILL.md

# Clean up staged skill after completing your task
python skill_activator.py --done

# Search available skills
python skill_activator.py --search "docker"

# Permanently install or uninstall a skill locally
python skill_activator.py --install "stripe-payments-webhooks"
python skill_activator.py --uninstall "stripe-payments-webhooks"
```

### Option 2: Manual Clone

```bash
git clone https://github.com/zordanjimbak0-art/astra-skills-vault.git
cd astra-skills-vault
```

---

## Configuration

By default, permanently installed skills live in:
- **Windows:** `%USERPROFILE%\.agents\skills`
- **Linux/macOS:** `~/.config/agents/skills`

Override with `ASTRA_SKILLS_DIR`:

**Windows (CMD / PowerShell):**
```powershell
$env:ASTRA_SKILLS_DIR = "C:\path\to\your\skills"
python skill_activator.py --use "fastapi"
```

**Linux / macOS:**
```bash
export ASTRA_SKILLS_DIR="$HOME/.agents/skills"
python skill_activator.py --use "fastapi"
```

**Requirements:** Python 3.9+ (stdlib only). Optional `gh` CLI for private forks (`ASTRA_VAULT_REPO=owner/repo`).

---

## Skill Tiers

| Tier | Location | Count | Description |
|------|----------|-------|-------------|
| **Core** | `core/` | 12 | Always-on essential workflows |
| **On-Demand** | `on-demand/` | 242 | Fetched when needed, auto-cleaned on `--done` |
| **Archived** | `archived-unused/` | 156 | Legacy/niche templates preserved in vault |
| **Total** | | **406** | Indexed in `catalog.json` |

---

## Highlights — Recent & Upgraded On-Demand Skills

### Backend, APIs & Payments
| Skill | Description |
|-------|-------------|
| `fastapi-rest-api` | FastAPI + Pydantic v2 + JWT + async SQLAlchemy |
| `nextjs-fullstack` | Next.js 14+ App Router + Prisma + NextAuth v5 |
| `supabase-backend` | Supabase RLS + Auth + Realtime + Storage |
| `graphql-api-server` | Strawberry (Python) + Apollo (JS) + DataLoader |
| `stripe-payments-webhooks` | Checkout Sessions, Subscriptions, webhook HMAC verification, idempotency |

### DevOps, Cloud & Observability
| Skill | Description |
|-------|-------------|
| `docker-compose-devops` | Multi-service stacks, health checks, multi-stage Dockerfiles |
| `github-actions-cicd` | Matrix builds, Docker GHCR push, SSH deploy |
| `aws-cloud-architect` | Well-Architected VPCs, CDK Python, Lambda, S3 boto3, IAM |
| `prometheus-grafana-observability` | Prometheus metrics, PromQL RED queries, Alertmanager, Grafana |

### Data, AI & Tooling
| Skill | Description |
|-------|-------------|
| `duckdb-polars-analytics` | High-speed local analytics with DuckDB SQL, Polars LazyFrames, Parquet |
| `python-uv-ruff-tooling` | Modern Python setup with `uv`, `ruff`, `pyproject.toml`, `pyright` |
| `langchain-rag-pipeline` | LCEL, vector stores, conversational retrieval, agents |
| `stable-diffusion-comfyui` | ComfyUI API automation, LoRA loading, SDXL workflows |
| `postgresql-advanced-sql` | CTEs, window functions, JSONB, full-text search, indexing |
| `redis-caching-patterns` | Cache-aside, pub/sub, rate limiting, streams, distributed locks |

### Mobile, Frontend & Automation
| Skill | Description |
|-------|-------------|
| `flutter-dart-mobile` | Riverpod + go_router + Dio + Hive |
| `typescript-advanced` | Generics, mapped types, conditional types, utility types |
| `python-web-scraping` | `httpx` async, Playwright, `selectolax`, anti-bot patterns |
| `selenium-browser-automation` | Playwright sync/async, Selenium, stealth, downloads |
| `telegram-bot-python` | `python-telegram-bot` v20+, FSM `ConversationHandler`, webhooks |

### Web Security Auditing, Bug Bounty & Hardening
| Skill | Description |
|-------|-------------|
| `bug-bounty-scope-and-triage` | Program scope governance, Safe Harbor, Python scope filter, triage workflow |
| `passive-osint-attack-surface` | Passive CT log (`crt.sh`), DNS posture, and OpenAPI asset inventory |
| `owasp-asvs-source-audit` | Source-code review against OWASP ASVS + Semgrep/Bandit SAST rules |
| `http-security-headers-csp` | CSP, HSTS, strict CORS allowlists, secure cookies, header auditor |
| `auth-rbac-security-review` | JWT validation hygiene, OAuth2 `state`/PKCE, object-level RBAC/BOLA review |
| `ssrf-csrf-file-upload-defense` | SSRF egress IP allowlisting, CSRF tokens, and safe file upload design |
| `web-security-owasp-audit` | OWASP Top 10 web application audit & remediation workflow |
| `api-security-auditing` | OWASP API Top 10 security audit (BOLA, mass assignment, GraphQL limits) |
| `vulnerability-disclosure-reporting` | High-signal Bug Bounty / disclosure report structure & triage checklist |

### Systems, Git & Tooling
| Skill | Description |
|-------|-------------|
| `rust-systems-programming` | Ownership, lifetimes, traits, async Tokio, `reqwest` |
| `cybersecurity-ctf-solver` | `pwntools`, format string, RSA attacks, SSTI, XOR |
| `git-advanced-workflow` | Interactive rebase, bisect, hooks, conventional commits |
| `vim-neovim-mastery` | Motions, macros, `lazy.nvim`, LSP, Telescope |

---

## Agent Integration Example

Add this 3-step lifecycle to your `AGENTS.md`, `GEMINI.md`, or `CLAUDE.md`:

```markdown
1. FETCH   : python skill_activator.py --use "<topic>"
2. EXECUTE : Follow the returned SKILL.md instructions
3. DONE    : python skill_activator.py --done
```

---

## Repository Structure

```text
astra-skills-vault/
├── skill_activator.py          # Universal cross-platform CLI (v5.1)
├── catalog.json                # Full machine-readable index (406 skills)
├── README.md                   # Documentation
├── CONTRIBUTING.md             # Contribution guidelines
├── LICENSE                     # MIT License
├── core/                       # 12 permanent core skills
├── on-demand/                  # 238 on-demand skills
└── archived-unused/            # 156 archived skills
```

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on adding or updating skills.

## License

Released under the [MIT License](LICENSE).
