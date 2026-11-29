#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
ASTRA AI UNIVERSAL SKILL VAULT ACTIVATOR v5.0
Works with: Antigravity (Gemini), Claude Code, Cursor, Copilot, OpenCode, Ollama

GitHub Vault: https://github.com/zordanjimbak0-art/astra-skills-vault

3-Step Cycle (works for ANY AI agent):
  1. FETCH   : python skill_activator.py --use "<skill-name-or-topic>"
  2. EXECUTE : Follow instructions from TEMP_DIR/astra_github_skills/
  3. DONE    : python skill_activator.py --done

Setup (first time):
  Windows : set ASTRA_SKILLS_DIR=C:\\path\\to\\your\\skills\\folder
  Linux   : export ASTRA_SKILLS_DIR=/path/to/your/skills/folder
  Or edit SKILLS_DIR below.

================================================================================
"""

import base64, json, os, re, shutil, stat, subprocess, sys, tempfile, time

GH_REPO    = "zordanjimbak0-art/astra-skills-vault"
GH_RAW     = f"https://raw.githubusercontent.com/{GH_REPO}/main"

# ── Auto-detect skills dir (env var > default platform path) ──────────────────
def _default_skills_dir():
    if sys.platform == "win32":
        return os.path.join(os.path.expanduser("~"), ".agents", "skills")
    return os.path.join(os.path.expanduser("~"), ".config", "agents", "skills")

SKILLS_DIR        = os.environ.get("ASTRA_SKILLS_DIR", _default_skills_dir())
CATALOG_CACHE     = os.path.join(SKILLS_DIR, "..", "github_skills_catalog.json")
RUNTIME_STAGE     = os.path.join(tempfile.gettempdir(), "astra_github_skills")
LEASE_FILE        = os.path.join(RUNTIME_STAGE, ".active_lease.json")

# Core skills that stay active permanently (users can override via env)
CORE_SKILLS_DEFAULT = []  # Empty by default — users configure their own core


def _force_rm(func, path, _exc):
    try:
        os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
        func(path)
    except Exception:
        pass


def _gh_api(endpoint: str) -> dict:
    """Call GitHub API via gh CLI (auto-auth) or fallback to raw HTTP."""
    try:
        r = subprocess.run(
            ["gh", "api", endpoint],
            capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=30,
        )
        if r.returncode == 0:
            return json.loads(r.stdout)
    except FileNotFoundError:
        pass  # gh CLI not installed, try curl
    # Fallback: curl (no auth needed for public repo)
    import urllib.request
    url = f"https://api.github.com/{endpoint}"
    req = urllib.request.Request(url, headers={"User-Agent": "astra-skill-activator/5.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read())


def _download_file(gh_path: str, local_path: str):
    """Download a single file from GitHub."""
    import urllib.request
    url = f"{GH_RAW}/{gh_path}"
    os.makedirs(os.path.dirname(local_path), exist_ok=True)
    try:
        # Try gh API first (authenticated, faster)
        data = _gh_api(f"repos/{GH_REPO}/contents/{gh_path}")
        content = base64.b64decode(data["content"])
        with open(local_path, "wb") as f:
            f.write(content)
    except Exception:
        # Fallback: direct raw URL
        import urllib.request
        urllib.request.urlretrieve(url, local_path)


def _download_dir(gh_path: str, local_dest: str):
    """Recursively download a directory from GitHub."""
    items = _gh_api(f"repos/{GH_REPO}/contents/{gh_path}")
    if isinstance(items, dict):
        items = [items]
    os.makedirs(local_dest, exist_ok=True)
    for it in items:
        dest = os.path.join(local_dest, it["name"])
        if it["type"] == "dir":
            _download_dir(it["path"], dest)
        elif it["type"] == "file":
            _download_file(it["path"], dest)


def load_catalog(refresh=False) -> dict:
    cache = os.path.realpath(CATALOG_CACHE)
    if not refresh and os.path.isfile(cache):
        try:
            return json.load(open(cache, encoding="utf-8"))
        except Exception:
            pass
    data = _gh_api(f"repos/{GH_REPO}/contents/catalog.json")
    raw  = base64.b64decode(data["content"]).decode("utf-8")
    os.makedirs(os.path.dirname(cache), exist_ok=True)
    with open(cache, "w", encoding="utf-8") as f:
        f.write(raw)
    return json.loads(raw)


def find_skill(query: str) -> dict | None:
    q   = query.strip().replace("_", "-").lower()
    cat = load_catalog()
    skills = cat.get("skills", [])
    # 1. Exact
    for s in skills:
        if s["name"] == q:
            return s
    # 2. Prefix / substring
    matches = sorted(
        [s for s in skills if q in s["name"]],
        key=lambda s: (0 if s["tier"]=="core" else 1 if s["tier"]=="on-demand" else 2, len(s["name"]))
    )
    if matches:
        return matches[0]
    # 3. Keyword scoring (works for natural language queries in any language)
    stops = {"and","or","the","for","with","use","make","how","to","dari","dan","yang","untuk","dengan","buat","cara"}
    tokens = [t for t in re.findall(r"[a-z0-9]{2,}", q) if t not in stops]
    scored = []
    for s in skills:
        score = 0
        for tok in tokens:
            if tok in s["name"].split("-"):    score += 6
            elif tok in s["name"]:             score += 4
            if tok in s.get("description","").lower(): score += 2
        if score > 0:
            scored.append((score, s))
    if scored:
        return max(scored, key=lambda x: x[0])[1]
    return None


def use_skill(query: str):
    """Fetch skill from GitHub to temp dir and print instructions."""
    entry = find_skill(query)
    if not entry:
        print(f"[ERR] No skill found for: '{query}'")
        print(f"      Try: python skill_activator.py --search {query.split()[0]}")
        sys.exit(1)

    name, tier = entry["name"], entry["tier"]
    # Check if already installed locally
    local_md = os.path.join(SKILLS_DIR, name, "SKILL.md")
    if os.path.isfile(local_md):
        print(f"# [LOCAL SKILL] {name}")
        print(open(local_md, encoding="utf-8", errors="replace").read())
        return

    # Stage from GitHub
    stage_dir = os.path.join(RUNTIME_STAGE, name)
    staged_md = os.path.join(stage_dir, "SKILL.md")
    if not os.path.isfile(staged_md):
        print(f"[FETCH] {name} ({tier}) from {GH_REPO}...")
        if entry.get("has_extras"):
            _download_dir(f"{tier}/{name}", stage_dir)
        else:
            os.makedirs(stage_dir, exist_ok=True)
            _download_file(f"{tier}/{name}/SKILL.md", staged_md)

    # Record lease
    os.makedirs(RUNTIME_STAGE, exist_ok=True)
    leases = {}
    if os.path.isfile(LEASE_FILE):
        try: leases = json.load(open(LEASE_FILE, encoding="utf-8"))
        except: pass
    leases[name] = {"tier": tier, "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    with open(LEASE_FILE, "w") as f:
        json.dump(leases, f, indent=2)

    extras = [x for x in os.listdir(stage_dir) if x != "SKILL.md"]
    print(f"# [GITHUB SKILL] {name} (tier: {tier})")
    print(f"# Source: https://github.com/{GH_REPO}/blob/main/{tier}/{name}/SKILL.md")
    print(f"# Stage : {stage_dir}" + (f" | extras: {extras}" if extras else ""))
    print(f"# IMPORTANT: Run `python skill_activator.py --done` after finishing!\n")
    print(open(staged_md, encoding="utf-8", errors="replace").read())


def done():
    """Clean up all staged skills."""
    removed = 0
    if os.path.isdir(RUNTIME_STAGE):
        removed = len([x for x in os.listdir(RUNTIME_STAGE) if not x.startswith(".")])
        shutil.rmtree(RUNTIME_STAGE, onexc=_force_rm)
    print(f"[DONE] Cleaned {removed} staged skill(s). Token budget restored.")


def install_skill(query: str):
    """Permanently install a skill to SKILLS_DIR."""
    entry = find_skill(query)
    if not entry:
        print(f"[ERR] Skill not found: '{query}'"); sys.exit(1)
    name, tier = entry["name"], entry["tier"]
    dest = os.path.join(SKILLS_DIR, name)
    if os.path.isfile(os.path.join(dest, "SKILL.md")):
        print(f"[OK] '{name}' already installed at {dest}"); return
    print(f"[INSTALL] Downloading {name} ({tier})...")
    _download_dir(f"{tier}/{name}", dest)
    print(f"[OK] '{name}' installed at {dest}")


def uninstall_skill(name: str):
    """Remove a skill from SKILLS_DIR."""
    target = os.path.join(SKILLS_DIR, name.replace("_","-").lower())
    if not os.path.isdir(target):
        print(f"[SKIP] '{name}' not installed."); return
    shutil.rmtree(target, onexc=_force_rm)
    print(f"[REMOVED] '{name}' uninstalled (safe on GitHub).")


def search(query: str = ""):
    cat = load_catalog()
    q   = query.strip().lower()
    local = set(os.listdir(SKILLS_DIR)) if os.path.isdir(SKILLS_DIR) else set()
    rows  = [s for s in cat.get("skills", [])
             if not q or q in s["name"] or q in s.get("description","").lower()]
    tiers = {}
    for s in rows:
        tiers.setdefault(s["tier"], []).append(s)
    total = cat.get("counts", {}).get("total", len(cat.get("skills",[])))
    print(f"=== ASTRA SKILLS VAULT ({GH_REPO}) | {len(rows)}/{total} matches ===")
    for tier in ("core","on-demand","archived-unused"):
        for s in tiers.get(tier, [])[:40]:
            loc = " [installed]" if s["name"] in local else ""
            print(f"  [{tier:16s}]{loc:12s} {s['name']:38s} {s.get('description','')[:55]}")
    if len(rows) > 40:
        print(f"  ... {len(rows)-40} more. Use a more specific keyword.")


def status():
    local = sorted([d for d in (os.listdir(SKILLS_DIR) if os.path.isdir(SKILLS_DIR) else [])
                    if os.path.isfile(os.path.join(SKILLS_DIR, d, "SKILL.md"))])
    staged = sorted([x for x in (os.listdir(RUNTIME_STAGE) if os.path.isdir(RUNTIME_STAGE) else [])
                     if not x.startswith(".")])
    cat = {}
    if os.path.isfile(CATALOG_CACHE):
        try: cat = json.load(open(CATALOG_CACHE, encoding="utf-8"))
        except: pass
    print("=" * 60)
    print("  ASTRA AI Skills Vault — Status")
    print("=" * 60)
    print(f"  Vault URL   : https://github.com/{GH_REPO}")
    print(f"  Total Skills: {cat.get('counts',{}).get('total','?')} in vault")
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
    print("   --search [query]   Browse all 379 skills")
    print("   --refresh          Update local catalog cache")
    print("=" * 60)


def main():
    if len(sys.argv) < 2:
        status(); return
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
        load_catalog(refresh=True)
        print("[OK] Catalog refreshed from GitHub.")
    elif not arg.startswith("-"):
        # Bare name: treat as --use
        use_skill(" ".join(sys.argv[1:]))
    else:
        status()


if __name__ == "__main__":
    main()
