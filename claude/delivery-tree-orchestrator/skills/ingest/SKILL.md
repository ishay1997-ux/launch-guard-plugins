---
name: ingest
description: "Bootstrap .delivery-tree/, deterministically ingest LEG-*/REQ-PUB-*/REL-QA-* upstream outputs, and run preflight."
argument-hint: "[help|self-test]"
---

# Delivery Tree Intake & Preflight (`/delivery-tree-orchestrator:ingest`)

1. **`help`**: Read `.delivery-tree/state.json`, `upstream-intake.json`, and `dependency-graph.json`; show active epic/wave status and next `/delivery-tree-orchestrator:<action>` command (`ingest`, `plan`, `build`, `review`, `retro`).
2. **`self-test`**: Run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/tests/run-self-tests.py" --root "${CLAUDE_PLUGIN_ROOT:-.}" --json`.
3. **Default (`ingest` / `preflight`)**:
   - Read `${CLAUDE_PLUGIN_ROOT:-.}/references/workflow-io-map.md`.
   - Bootstrap `.delivery-tree/` and run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/ingest-upstream-outputs.py" --project-root . --tree-dir .delivery-tree --json` to extract ALL `REQ-PUB-XX`, `REL-QA-XX`, `LEG-*`, and normalized `LEG-GAP-XX` items into `.delivery-tree/upstream-intake.json` + `.delivery-tree/traceability.json`.
   - Ask **3 concise Hebrew questions** (inputs to unify, concurrency/branch strategy, research confirmation) and wait for approval before `/delivery-tree-orchestrator:plan`.
4. Never read `.env*` (except `.env.example`/`.sample`/`.template`), `secrets/**`, keys, or DB dumps.
