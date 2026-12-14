---
name: retro
description: "Run the 4-step incremental Epic Retrospective gate via retrospective-facilitator before unlocking the next epic."
argument-hint: "<E0X>"
---

# Incremental Epic Retrospective Gate (`/delivery-tree-orchestrator:retro`)

1. Execute all 4 incremental steps (`stepsCompleted`) via `retrospective-facilitator` for Epic `$ARGUMENTS`.
2. Write `retrospective.md` + `retrospective.json` and update `.delivery-tree/lessons-learned.md`.
3. Pass `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/check-retro-gate.py" --epic-dir <epic_dir> --json` before unlocking Epic `E0(X+1)`.
