---
name: review
description: "Run 1-3 cold-start Read-Only reviewers in parallel on ticket <E0X-TYY> and enforce check-ticket-gate.py."
argument-hint: "<E0X-TYY>"
---

# Cold-Start Ticket Review Gate (`/delivery-tree-orchestrator:review`)

1. Launch ALL assigned `1..3` Read-Only reviewer subagents in parallel in **completely fresh cold-start sessions with zero prior chat history**, passing a self-contained disk-artifact list (`preflight.json`, `00-master-prd.md`, `epic-spec.md`, ticket `.md`/`.json`, `reviews/<ticket>-handoff.md/.json`, and modified files).
2. Persist each review to `reviews/<ticket>-review-<n>.md/.json`.
3. Run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/check-ticket-gate.py" --ticket-json <path> --json`. Enforce max 2 fix rounds before `ESCALATED_TO_HUMAN`.
