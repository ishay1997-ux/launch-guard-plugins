---
name: package
description: "Build a noise-free NotebookLM knowledge pack ZIP (.md/.txt only) using package-knowledge-pack.py."
argument-hint: "--source <dir> --output <out.zip>"
---

# NotebookLM Knowledge Packager (`/plugin-builder:package`)

1. Read `${CLAUDE_PLUGIN_ROOT:-.}/references/notebooklm-packaging-guide.md`.
2. Run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/package-knowledge-pack.py" --source <dir> --output <out.zip> --json` (using `$ARGUMENTS` when provided).
3. Verify the generated ZIP includes only curated `.md`/`.txt` guides, references, templates, and skills — zero scripts, hooks, JSON/YAML/TOML, or test fixtures.
