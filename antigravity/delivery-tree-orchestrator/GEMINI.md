# Delivery Tree Orchestrator (`delivery-tree-orchestrator` v1.1.0)

BMad v7-inspired delivery tree orchestrator for Google Antigravity & Gemini CLI: deterministic upstream intake (`scripts/ingest-upstream-outputs.py`) -> Master PRD (`pm-prd-owner`) -> Epic Spec (`architect-spec-owner`) -> Atomic Tickets & DAG (`po-ticket-slicer`) -> Build (`dev-ticket-builder`) -> 1-3 Read-Only Reviewers -> Step-Based Incremental Retrospective Gate (`retrospective-facilitator`).

## Quick Commands
- `/delivery-tree-orchestrator help` — inspect `.delivery-tree/state.json`, `upstream-intake.json`, and active wave.
- `/delivery-tree-orchestrator ingest` — deterministically extract all `LEG-*`/`LEG-GAP-*`/`REQ-PUB-*`/`REL-QA-*` items from upstream plugins.
- `/delivery-tree-orchestrator self-test` — run all 9 deterministic self-tests (`tests/run-self-tests.py`).
- `/delivery-tree-orchestrator full` — run end-to-end gated delivery tree workflow.
- `/delivery-tree-orchestrator launch-all` — master orchestrator: runs `legal-compliance` -> `public-launch-readiness` -> `engineering-release-qa` -> `delivery-tree-orchestrator` end-to-end.
