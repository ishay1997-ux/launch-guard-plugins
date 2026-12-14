---
name: full
description: "Run the entire gated plugin-builder workflow end-to-end: preflight -> research -> interview -> design -> scaffold -> audit -> evolve."
argument-hint: "[help|resume|self-test]"
---

# Full Plugin Builder Pipeline (`/plugin-builder:full`)

Runs the complete gated plugin creation/upgrade lifecycle (`.plugin-builder/`), pausing ONLY at interactive gates (`preflight` and `interview`):
1. **Preflight & Research (`Phase 0–1C`):** Follow `/plugin-builder:build` (`preflight` -> `research` -> `interview` -> `research-followup`), ensuring the **Research Hard Gate** passes (`research-brief.md` + `research-findings.json`).
2. **Design (`Phase 2`):** Enforce `verify-plugin-bundle.py --check-workspace .plugin-builder --json`, load `references/architecture-patterns.md` and `platform-specs.md`, and write `.plugin-builder/design-spec.md`.
3. **Scaffold & Build (`Phase 3`):** Execute `/plugin-builder:scaffold` (`scaffold-plugin.py`) and populate all runtime manifests, action-named skills (`full` + action skills), read-only/worker subagents, hooks, scripts, templates, and tests (`LF`, UTF-8).
4. **Audit & Validate (`Phase 4`):** Execute `/plugin-builder:audit` (`verify-plugin-bundle.py` + cold-start `plugin-scope-auditor` + `plugin-red-team` + `run-self-tests.py` + `claude plugin validate`).
5. **Evolve (`Phase 5`):** Launch `plugin-evolve-reviewer`, update `.plugin-builder/lessons-learned.md`, and run `merge-builder-artifacts.py`.
