---
name: full
description: "Run the full gated Delivery Tree workflow: ingest -> Master PRD -> Epic Spec -> Atomic Tickets -> gated build -> 1-3 Read-Only reviewers -> retro."
argument-hint: "[help|self-test]"
---

# Full Delivery Tree Pipeline (`/delivery-tree-orchestrator:full`)

Runs the complete BMAD-inspired delivery workflow under `.delivery-tree/`, pausing at interactive gates (`preflight`, before `build`, and at each **Epic Retrospective Gate**):
1. **Intake & Preflight (`Phase 0`):** Execute `/delivery-tree-orchestrator:ingest` (`ingest-upstream-outputs.py` extracting all `LEG-*`, `LEG-GAP-*`, `REQ-PUB-*`, `REL-QA-*`).
2. **Planning (`Phases 1–3`):** Execute `/delivery-tree-orchestrator:plan` (`pm-prd-owner` -> `architect-spec-owner` -> `po-ticket-slicer` + `spec-lint.py` + `verify-ticket-tree.py`), then halt for user approval before editing code.
3. **Build & Cold-Start Review (`Phases 4–5`):** For each approved ticket in DAG wave order, execute `/delivery-tree-orchestrator:build <ticket>` then `/delivery-tree-orchestrator:review <ticket>` (1–3 Read-Only reviewers + `check-ticket-gate.py`).
4. **Epic Retrospective Gate (`Phase 6`):** Execute `/delivery-tree-orchestrator:retro <epic>` (`check-retro-gate.py` must pass before unlocking the next epic).
