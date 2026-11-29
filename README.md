# 🚀 ASTRA Skills Vault

> **396 production-ready AI agent skills** — open source, community usable, organized in 3 tiers.

A curated library of expert-level skills for AI coding agents (Gemini, Claude, GPT, Cursor, Copilot, etc.). Each skill is a `SKILL.md` file with best practices, code patterns, and production-ready snippets.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Skills](https://img.shields.io/badge/Skills-396-blue)](catalog.json)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

---

## 📦 Quick Start

### Option 1: Automated (Recommended)

```bash
# Download the universal skill activator
curl -O https://raw.githubusercontent.com/zordanjimbak0-art/astra-skills-vault/main/skill_activator.py

# Use a skill (fetches from GitHub on-demand, zero bloat)
python skill_activator.py --use "fastapi"
# → Fetches the most relevant skill to %TEMP%/astra_github_skills/

# After completing your task, turn it off
python skill_activator.py --done

# Search available skills
python skill_activator.py --search "docker"

# List all skills
python skill_activator.py --list
```

### Option 2: Manual Clone

```bash
git clone https://github.com/zordanjimbak0-art/astra-skills-vault.git
cd astra-skills-vault
# Point your agent to the SKILL.md files
```

---

## ⚙️ Configuration

The activator uses `ASTRA_SKILLS_DIR` env var or defaults to `~/.agents/skills`.

**Windows:**
```cmd
set ASTRA_SKILLS_DIR=C:\Users\YourName\.agents\skills
python skill_activator.py --use "fastapi"
```

**Linux/Mac:**
```bash
export ASTRA_SKILLS_DIR=~/.agents/skills
python skill_activator.py --use "fastapi"
```

**Requirements:** Python 3.9+. No external dependencies for core usage. Optionally `gh` CLI for private forks.

---

## 📂 Skill Tiers

| Tier | Location | Count | Description |
|------|----------|-------|-------------|
| **Core** | `core/` | ~12 | Always-on permanent skills |
| **On-Demand** | `on-demand/` | ~200+ | Fetched when needed, auto-unloaded |
| **Archived** | `archived-unused/` | ~180+ | Inactive, restorable |

---

## 🗂️ Skills Catalog (On-Demand — New Additions)

### Backend & APIs
| Skill | Description |
|-------|-------------|
| `fastapi-rest-api` | FastAPI + Pydantic v2 + JWT + async SQLAlchemy |
| `nextjs-fullstack` | Next.js 14 App Router + Prisma + NextAuth v5 |
| `supabase-backend` | Supabase RLS + Auth + Realtime + Storage |
| `graphql-api-server` | Strawberry (Python) + Apollo (JS) + DataLoader |

### DevOps & Cloud
| Skill | Description |
|-------|-------------|
| `docker-compose-devops` | Multi-service stacks, health checks, secrets |
| `github-actions-cicd` | Matrix builds, Docker GHCR, SSH deploy |
| `aws-cloud-architect` | CDK Python, Lambda, S3 boto3, IAM best practices |

### Data & AI
| Skill | Description |
|-------|-------------|
| `langchain-rag-pipeline` | LCEL, vector stores, conversational retrieval, agents |
| `stable-diffusion-comfyui` | ComfyUI API, LoRA, SDXL workflow automation |
| `postgresql-advanced-sql` | CTEs, window functions, JSONB, full-text search |
| `redis-caching-patterns` | Cache-aside, pub/sub, rate limiting, streams, locks |

### Mobile & Frontend
| Skill | Description |
|-------|-------------|
| `flutter-dart-mobile` | Riverpod + go_router + Dio + Hive |
| `typescript-advanced` | Generics, mapped types, conditional types, decorators |

### Scraping & Automation
| Skill | Description |
|-------|-------------|
| `python-web-scraping` | httpx async, Playwright, selectolax, anti-bot |
| `selenium-browser-automation` | Playwright sync/async, Selenium, anti-detection |
| `telegram-bot-python` | python-telegram-bot v20+, FSM, webhooks |

### Systems & Security
| Skill | Description |
|-------|-------------|
| `rust-systems-programming` | Ownership, lifetimes, traits, async Tokio |
| `cybersecurity-ctf-solver` | pwntools, format string, RSA, SSTI, XOR |
| `git-advanced-workflow` | Rebase, bisect, hooks, conventional commits |
| `vim-neovim-mastery` | Motions, macros, lazy.nvim, LSP, Telescope |

---

## 🤖 Agent Integration Examples

### With Gemini CLI (Antigravity)
```
# In your AGENTS.md or GEMINI.md, add the skill lifecycle:
# 1. FETCH: python skill_activator.py --use "<topic>"
# 2. EXECUTE: Follow the SKILL.md in %TEMP%/astra_github_skills/
# 3. DONE: python skill_activator.py --done
```

### With Claude Code
```bash
# Add to .claude.json instructions
python skill_activator.py --use "fastapi" && cat $TMPDIR/astra_github_skills/*/SKILL.md
```

### With any agent (read and inject)
```python
import subprocess, os, glob

def use_skill(topic: str) -> str:
    subprocess.run(["python", "skill_activator.py", "--use", topic], check=True)
    files = glob.glob(os.path.join(os.environ.get("TEMP", "/tmp"), "astra_github_skills", "*", "SKILL.md"))
    return open(files[0]).read() if files else ""
```

---

## 📁 Repository Structure

```
astra-skills-vault/
├── skill_activator.py          # Universal cross-platform skill manager
├── catalog.json                # Full skill index (396 skills)
├── README.md                   # This file
├── core/                       # Always-active core skills
│   ├── python-dev/SKILL.md
│   ├── linux-bash/SKILL.md
│   └── ...
├── on-demand/                  # Loaded on request
│   ├── fastapi-rest-api/SKILL.md
│   ├── docker-compose-devops/SKILL.md
│   └── ...
└── archived-unused/            # Inactive skills
    └── ...
```

---

## 🤝 Contributing

Pull requests welcome! To add a new skill:

1. Fork this repo
2. Create `on-demand/<your-skill-name>/SKILL.md`
3. Follow the SKILL.md format (YAML frontmatter + markdown body)
4. Update `catalog.json`
5. Submit PR

**SKILL.md Format:**
```yaml
---
name: your-skill-name
description: One-line description
tags: [tag1, tag2, tag3]
tier: on-demand
version: 1.0.0
---

# Your Skill Title

## Section 1
...content with code examples...
```

---

## 📄 License

MIT License — Free to use, modify, and distribute.

---

> **396 skills and growing.** Star ⭐ the repo if you find it useful!
