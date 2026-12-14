---
name: plan
description: "Generate Master PRD, Epic Specs, and atomic tickets with DAG/collision checks via pm-prd-owner, architect-spec-owner, and po-ticket-slicer."
argument-hint: "[prd|spec <E0X>|slice <E0X>]"
---

# Delivery Tree Planning (`/delivery-tree-orchestrator:plan`)

Read `${CLAUDE_PLUGIN_ROOT:-.}/references/persona-ownership-and-gates.md` and `templates-overview.md`:
1. **`prd` (Owner: `pm-prd-owner`)**: Ensure `ingest-upstream-outputs.py` has run, delegate to `pm-prd-owner` to produce `.delivery-tree/00-master-prd.md` unifying verbatim IDs into vertical Epics (`E01`..), and lint with `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/spec-lint.py" --file .delivery-tree/00-master-prd.md --type prd --json`.
2. **`spec <E0X>` (Owner: `architect-spec-owner`)**: If `X > 1`, verify Epic `E0(X-1)` passed `scripts/check-retro-gate.py`. Optionally run `delivery-standards-researcher` (Read-Only), delegate to `architect-spec-owner` to write `epic-spec.md` + `epic-gate-checklist.md`, and lint via `spec-lint.py --type spec`.
3. **`slice <E0X>` (Owner: `po-ticket-slicer`)**: Delegate to `po-ticket-slicer` to generate atomic tickets (`E0X-TYY.md` + `E0X-TYY.json` with `allowed_files`, `execution_mode`, and `1..3` reviewers), then run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/verify-ticket-tree.py" --tree-dir .delivery-tree --json` to verify 0 cycles, 0 parallel file collisions, serialized DB, and 100% traceability coverage.
4. Without arguments: run `prd` -> `spec E01` -> `slice E01` and halt for user approval before `/delivery-tree-orchestrator:build`.
