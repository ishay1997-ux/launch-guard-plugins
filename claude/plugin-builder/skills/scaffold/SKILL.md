---
name: scaffold
description: "Generate a clean, LF-normalized Claude Code and/or Antigravity plugin skeleton using scaffold-plugin.py."
argument-hint: "--name <slug> --platform <claude|antigravity|both>"
disable-model-invocation: true
---

# Deterministic Plugin Scaffold (`/plugin-builder:scaffold`)

1. Ensure the Research Hard Gate passed: `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/verify-plugin-bundle.py" --check-workspace .plugin-builder --json` (pass `--skip-research` only if explicitly requested).
2. Read `${CLAUDE_PLUGIN_ROOT:-.}/references/platform-specs.md` and `architecture-patterns.md`.
3. Run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/scaffold-plugin.py" $ARGUMENTS` to generate clean manifests, action-named skills (`skills/audit/SKILL.md`), read-only/worker subagents, hooks, scripts, templates, and tests (`LF`, UTF-8).
4. Verify the generated bundle via `/plugin-builder:audit`.
