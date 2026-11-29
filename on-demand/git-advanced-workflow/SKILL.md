---
name: git-advanced-workflow
description: Advanced Git: interactive rebase, bisect, hooks, conventional commits, monorepo
tags: [git, workflow, rebase, bisect, hooks, conventional-commits, monorepo]
tier: on-demand
version: 1.0.0
---

# Git Advanced Workflow

## Interactive Rebase
```bash
git rebase -i HEAD~5          # Rewrite last 5 commits
# Commands: pick reword edit squash fixup drop
git rebase main --autosquash  # Rebase feature onto main
git rebase --abort            # Abort on conflict
git rebase --continue         # After resolving
```

## Git Bisect
```bash
git bisect start
git bisect bad HEAD           # Current is broken
git bisect good v1.2.0        # This worked
# Test commit, then: git bisect good OR git bisect bad
git bisect run python test.py  # Automate
git bisect reset               # End session
```

## Conventional Commits
```
feat(auth): add JWT refresh token rotation
fix(api): handle null response from payments endpoint
docs(readme): update installation instructions
refactor(db): extract query builder to separate module
feat!: drop support for Python 3.9  (BREAKING CHANGE)

Types: feat fix docs style refactor perf test chore ci revert
```

## Git Hook (pre-commit)
```bash
# .git/hooks/pre-commit  (chmod +x)
#!/bin/sh
set -e
python -m pytest tests/unit/ -x -q
python -m ruff check .
python -m mypy app/
echo 'Pre-commit passed!'
```

## Useful Aliases
```bash
git config --global alias.lg 'log --oneline --graph --decorate --all'
git config --global alias.undo 'reset HEAD~1 --mixed'
git config --global alias.amend 'commit --amend --no-edit'
```

## Power Commands
```bash
git log --all --full-history -- 'path/to/deleted.py'  # Find deletion
git log -L :function_name:file.py                     # Function history
git cherry-pick abc123^..def456                       # Cherry-pick range
git stash push -m 'WIP: auth' --include-untracked

# Monorepo sparse checkout
git clone --filter=blob:none --sparse https://github.com/org/repo
git sparse-checkout set packages/frontend packages/shared
```