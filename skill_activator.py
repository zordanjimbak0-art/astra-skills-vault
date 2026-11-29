#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
ASTRA AI UNIVERSAL SKILL VAULT ACTIVATOR v5.1
Works with: Antigravity (Gemini), Claude Code, Cursor, Copilot, OpenCode, Ollama

GitHub Vault: https://github.com/zordanjimbak0-art/astra-skills-vault

3-Step Cycle (works for ANY AI agent):
  1. FETCH   : python skill_activator.py --use "<skill-name-or-topic>"
  2. EXECUTE : Follow instructions from TEMP_DIR/astra_github_skills/
  3. DONE    : python skill_activator.py --done

Setup (optional, defaults to ~/.agents/skills or ~/.config/agents/skills):
  Windows : set ASTRA_SKILLS_DIR=C:\\path\\to\\your\\skills\\folder
  Linux   : export ASTRA_SKILLS_DIR=/path/to/your/skills/folder
================================================================================
"""

from __future__ import annotations

import base64
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request

GH_REPO = os.environ.get("ASTRA_VAULT_REPO", "zordanjimbak0-art/astra-skills-vault")
GH_BRANCH = os.environ.get("ASTRA_VAULT_BRANCH", "main")
GH_RAW = f"https://raw.githubusercontent.com/{GH_REPO}/{GH_BRANCH}"
CATALOG_TTL_SECONDS = 86400  # Auto-refresh local catalog cache once every 24h


def _default_skills_dir() -> str:
    if sys.platform == "win32":
        return os.path.join(os.path.expanduser("~"), ".agents", "skills")
    return os.path.join(os.path.expanduser("~"), ".config", "agents", "skills")


SKILLS_DIR = os.path.abspath(os.environ.get("ASTRA_SKILLS_DIR", _default_skills_dir()))
CATALOG_CACHE = os.path.realpath(os.path.join(SKILLS_DIR, "..", "github_skills_catalog.json"))
RUNTIME_STAGE = os.path.join(tempfile.gettempdir(), "astra_github_skills")
LEASE_FILE = os.path.join(RUNTIME_STAGE, ".active_lease.json")


def _force_rm(func, path, _exc):
    try:
        os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
        func(path)
    except Exception:
        pass


def _rmtree(path: str):
    """Remove directory tree safely across Python 3.9–3.13+."""
    if sys.version_info >= (3, 12):
        shutil.rmtree(path, onexc=_force_rm)
    else:
        shutil.rmtree(path, onerror=_force_rm)


def _fetch_raw(gh_path: str) -> bytes:
    """Download raw bytes directly from raw.githubusercontent.com (no 60 req/h API limit)."""
    encoded = "/".join(urllib.parse.quote(part) for part in gh_path.split("/"))
    url = f"{GH_RAW}/{encoded}"
    req = urllib.request.Request(url, headers={"User-Agent": "astra-skill-activator/5.1"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read()


def _gh_api(endpoint: str) -> dict | list:
    """Call GitHub API via gh CLI (if installed/auth) or public HTTPS API fallback."""
    try:
        r = subprocess.run(
            ["gh", "api", endpoint],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
        )
        if r.returncode == 0 and r.stdout.strip():
            return json.loads(r.stdout)
    except FileNotFoundError:
        pass
    url = f"https://api.github.com/{endpoint}"
    req = urllib.request.Request(url, headers={"User-Agent": "astra-skill-activator/5.1"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read())


def _download_file(gh_path: str, local_path: str):
    """Download a single file from GitHub (prefers raw CDN, falls back to API)."""
    os.makedirs(os.path.dirname(local_path), exist_ok=True)
    try:
        content = _fetch_raw(gh_path)
        with open(local_path, "wb") as f:
            f.write(content)
        return
    except Exception:
        pass
    data = _gh_api(f"repos/{GH_REPO}/contents/{gh_path}?ref={GH_BRANCH}")
    if not isinstance(data, dict) or "content" not in data:
        raise RuntimeError(f"Unable to fetch {gh_path} from {GH_REPO}")
    content = base64.b64decode(data["content"])
    with open(local_path, "wb") as f:
        f.write(content)


def _download_dir(gh_path: str, local_dest: str):
    """Recursively download a directory from GitHub."""
    items = _gh_api(f"repos/{GH_REPO}/contents/{gh_path}?ref={GH_BRANCH}")
    if isinstance(items, dict):
        items = [items]
    os.makedirs(local_dest, exist_ok=True)
    for it in items:
        dest = os.path.join(local_dest, it["name"])
        if it["type"] == "dir":
            _download_dir(it["path"], dest)
        elif it["type"] == "file":
            _download_file(it["path"], dest)


def load_catalog(refresh: bool = False) -> dict:
    """Load catalog from local cache (24h TTL) or fetch fresh from GitHub."""
    if not refresh and os.path.isfile(CATALOG_CACHE):
        age = time.time() - os.path.getmtime(CATALOG_CACHE)
        if age < CATALOG_TTL_SECONDS:
            try:
                with open(CATALOG_CACHE, encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass

    raw: str | None = None
    try:
        raw = _fetch_raw("catalog.json").decode("utf-8")
    except Exception:
        try:
            data = _gh_api(f"repos/{GH_REPO}/contents/catalog.json?ref={GH_BRANCH}")
            if isinstance(data, dict) and "content" in data:
                raw = base64.b64decode(data["content"]).decode("utf-8")
        except Exception:
            if os.path.isfile(CATALOG_CACHE):
                with open(CATALOG_CACHE, encoding="utf-8") as f:
                    return json.load(f)
            raise

    os.makedirs(os.path.dirname(CATALOG_CACHE), exist_ok=True)
    with open(CATALOG_CACHE, "w", encoding="utf-8") as f:
        f.write(raw)
    return json.loads(raw)


def _match_skill(query: str, cat: dict) -> dict | None:
    q = query.strip().replace("_", "-").lower()
    skills = cat.get("skills", [])
    tier_rank = lambda s: (0 if s["tier"] == "core" else 1 if s["tier"] == "on-demand" else 2)

    # 1. Exact match
    for s in skills:
        if s["name"] == q:
            return s

    # 2. Substring match on name
    matches = sorted(
        [s for s in skills if q in s["name"]],
        key=lambda s: (tier_rank(s), len(s["name"])),
    )
    if matches:
        return matches[0]

    # 3. Keyword scoring (name + tags + description)
    stops = {
        "and", "or", "the", "for", "with", "use", "make", "how", "to",
        "dari", "dan", "yang", "untuk", "dengan", "buat", "cara",
    }
    tokens = [t for t in re.findall(r"[a-z0-9]{2,}", q) if t not in stops]
    scored = []
    for s in skills:
        score = 0
        tags = {str(t).lower() for t in s.get("tags", [])}
        desc = s.get("description", "").lower()
        parts = set(s["name"].split("-"))
        for tok in tokens:
            if tok in parts:
                score += 6
            elif tok in s["name"]:
                score += 4
            if tok in tags:
                score += 4
            if tok in desc:
                score += 2
        if score > 0:
            scored.append((score, -tier_rank(s), s))
    if scored:
        return max(scored, key=lambda x: (x[0], x[1]))[2]
    return None


def find_skill(query: str) -> dict | None:
    cat = load_catalog()
    entry = _match_skill(query, cat)
    if entry is None:
        cat = load_catalog(refresh=True)
        entry = _match_skill(query, cat)
    return entry


def use_skill(query: str):
    """Fetch skill from GitHub to temp staging dir and print instructions."""
    entry = find_skill(query)
    if not entry:
        print(f"[ERR] No skill found for: '{query}'")
        print(f"      Try: python skill_activator.py --search {query.split()[0]}")
        sys.exit(1)

    name, tier = entry["name"], entry["tier"]
    local_md = os.path.join(SKILLS_DIR, name, "SKILL.md")
    if os.path.isfile(local_md):
        print(f"# [LOCAL SKILL] {name}")
        with open(local_md, encoding="utf-8", errors="replace") as f:
            print(f.read())
        return

    stage_dir = os.path.join(RUNTIME_STAGE, name)
    staged_md = os.path.join(stage_dir, "SKILL.md")
    if not os.path.isfile(staged_md):
        print(f"[FETCH] {name} ({tier}) from {GH_REPO}...")
        if entry.get("has_extras"):
            _download_dir(f"{tier}/{name}", stage_dir)
        else:
            _download_file(f"{tier}/{name}/SKILL.md", staged_md)

    os.makedirs(RUNTIME_STAGE, exist_ok=True)
    leases = {}
    if os.path.isfile(LEASE_FILE):
        try:
            with open(LEASE_FILE, encoding="utf-8") as f:
                leases = json.load(f)
        except Exception:
            pass
    leases[name] = {
        "tier": tier,
        "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    with open(LEASE_FILE, "w", encoding="utf-8") as f:
        json.dump(leases, f, indent=2)

    extras = [x for x in os.listdir(stage_dir) if x != "SKILL.md"]
    print(f"# [GITHUB SKILL] {name} (tier: {tier})")
    print(f"# Source: https://github.com/{GH_REPO}/blob/{GH_BRANCH}/{tier}/{name}/SKILL.md")
    print(f"# Stage : {stage_dir}" + (f" | extras: {extras}" if extras else ""))
    print("# IMPORTANT: Run `python skill_activator.py --done` after finishing!\n")
    with open(staged_md, encoding="utf-8", errors="replace") as f:
        print(f.read())


def done():
    """Clean up all staged skills."""
    removed = 0
    if os.path.isdir(RUNTIME_STAGE):
        removed = len([x for x in os.listdir(RUNTIME_STAGE) if not x.startswith(".")])
        _rmtree(RUNTIME_STAGE)
    print(f"[DONE] Cleaned {removed} staged skill(s). Token budget restored.")


def install_skill(query: str):
    """Permanently install a skill to SKILLS_DIR."""
    entry = find_skill(query)
    if not entry:
        print(f"[ERR] Skill not found: '{query}'")
        sys.exit(1)
    name, tier = entry["name"], entry["tier"]
    dest = os.path.join(SKILLS_DIR, name)
    dest_md = os.path.join(dest, "SKILL.md")
    if os.path.isfile(dest_md):
        print(f"[OK] '{name}' already installed at {dest}")
        return
    print(f"[INSTALL] Downloading {name} ({tier})...")
    if entry.get("has_extras"):
        _download_dir(f"{tier}/{name}", dest)
    else:
        _download_file(f"{tier}/{name}/SKILL.md", dest_md)
    print(f"[OK] '{name}' installed at {dest}")


def uninstall_skill(name: str):
    """Remove a skill from SKILLS_DIR."""
    target = os.path.join(SKILLS_DIR, name.replace("_", "-").lower())
    if not os.path.isdir(target):
        print(f"[SKIP] '{name}' not installed.")
        return
    _rmtree(target)
    print(f"[REMOVED] '{name}' uninstalled (safe on GitHub).")


def search(query: str = ""):
    cat = load_catalog()
    q = query.strip().lower()
    local = set(os.listdir(SKILLS_DIR)) if os.path.isdir(SKILLS_DIR) else set()
    rows = [
        s
        for s in cat.get("skills", [])
        if not q
        or q in s["name"]
        or q in s.get("description", "").lower()
        or any(q in str(t).lower() for t in s.get("tags", []))
    ]
    tiers = {}
    for s in rows:
        tiers.setdefault(s["tier"], []).append(s)

    total = cat.get("counts", {}).get("total", len(cat.get("skills", [])))
    print(f"=== ASTRA SKILLS VAULT ({GH_REPO}) | {len(rows)}/{total} matches ===")
    shown = 0
    limit = 60
    for tier in ("core", "on-demand", "archived-unused"):
        for s in tiers.get(tier, []):
            if shown >= limit:
                break
            loc = " [installed]" if s["name"] in local else ""
            print(f"  [{tier:16s}]{loc:12s} {s['name']:38s} {s.get('description', '')[:55]}")
            shown += 1
        if shown >= limit:
            break
    if len(rows) > shown:
        print(f"  ... {len(rows) - shown} more. Use a more specific keyword.")


def status():
    local = sorted(
        [
            d
            for d in (os.listdir(SKILLS_DIR) if os.path.isdir(SKILLS_DIR) else [])
            if os.path.isfile(os.path.join(SKILLS_DIR, d, "SKILL.md"))
        ]
    )
    staged = sorted(
        [
            x
            for x in (os.listdir(RUNTIME_STAGE) if os.path.isdir(RUNTIME_STAGE) else [])
            if not x.startswith(".")
        ]
    )
    cat = {}
    if os.path.isfile(CATALOG_CACHE):
        try:
            with open(CATALOG_CACHE, encoding="utf-8") as f:
                cat = json.load(f)
        except Exception:
            pass
    if not cat:
        try:
            cat = load_catalog()
        except Exception:
            cat = {}
    total_str = cat.get("counts", {}).get("total", "?")
    print("=" * 60)
    print("  ASTRA AI Skills Vault — Status")
    print("=" * 60)
    print(f"  Vault URL   : https://github.com/{GH_REPO}")
    print(f"  Total Skills: {total_str} in vault")
    print(f"  Installed   : {len(local)} skills in {SKILLS_DIR}")
    print(f"  Active Temp : {len(staged)} staged ({'clean' if not staged else ', '.join(staged)})")
    print(f"  SKILLS_DIR  : {SKILLS_DIR}")
    if local:
        print(f"  Installed   : {', '.join(local)}")
    print("=" * 60)
    print("  Commands:")
    print("   --use <topic>      Fetch & read skill (temp, no token bloat)")
    print("   --done             Clean up all staged skills")
    print("   --install <name>   Permanently install to SKILLS_DIR")
    print("   --uninstall <name> Remove from SKILLS_DIR")
    print(f"   --search [query]   Browse all {total_str} skills")
    print("   --refresh          Update local catalog cache")
    print("=" * 60)


def main():
    if len(sys.argv) < 2:
        status()
        return
    arg = sys.argv[1].lower()
    rest = " ".join(sys.argv[2:])
    if arg in ("--use", "-u", "--read") and rest:
        use_skill(rest)
    elif arg in ("--done", "--cleanup", "--finish", "-d"):
        done()
    elif arg in ("--install", "--mount") and rest:
        install_skill(rest)
    elif arg in ("--uninstall", "--remove") and rest:
        uninstall_skill(rest)
    elif arg in ("--search", "--list", "--catalog", "-s"):
        search(rest)
    elif arg in ("--status", "--info"):
        status()
    elif arg in ("--refresh", "--refresh-catalog"):
        cat = load_catalog(refresh=True)
        print(f"[OK] Catalog refreshed from GitHub ({cat.get('counts', {}).get('total', '?')} skills).")
    elif not arg.startswith("-"):
        use_skill(" ".join(sys.argv[1:]))
    else:
        status()


if __name__ == "__main__":
    main()
