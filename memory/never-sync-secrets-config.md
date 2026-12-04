---
name: never-sync-secrets-config
description: config/secrets/ dir is gitignored — never sync sensitive files like ai.env
metadata:
  type: project
---

The directory `~/.config/secrets/` (mapped to `config/secrets/` in the dotfiles repo) contains sensitive files like `ai.env` (API keys/tokens). It is gitignored via `.gitignore` rule `config/secrets/`. Never add, sync, or commit any files from this directory.

**Why:** Contains API keys and tokens that must never be committed to git.
**How to apply:** Keep the `.gitignore` rule `config/secrets/` in place. When doing project comparisons or bulk syncs, always skip this directory.
