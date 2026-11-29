# Contributing to ASTRA Skills Vault

Pull requests are welcome! Follow these guidelines to keep every skill clean, accurate, and ready for any AI coding agent.

## Adding or Updating a Skill

1. Fork this repository and create a feature branch.
2. Place your skill inside `on-demand/<skill-name>/SKILL.md` (lowercase kebab-case directory name).
3. Include valid YAML frontmatter at the top of `SKILL.md`:

```yaml
---
name: your-skill-name
description: Concise one-line summary of what this skill teaches
tags: [tag1, tag2, tag3]
tier: on-demand
version: 1.0.0
---
```

4. Keep instructions actionable: include real commands, working code snippets, and production pitfalls rather than generic filler.
5. Do not hardcode user-specific machine paths or private secrets.
6. Rebuild `catalog.json` or maintain the standard entry format (`name`, `tier`, `path`, `description`, `bytes`, `has_extras`), then submit a Pull Request.
