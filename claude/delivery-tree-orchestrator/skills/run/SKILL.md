---
name: run
description: "Ingests upstream audit outputs into a BMAD-inspired delivery tree (Master PRD -> Epic Specs -> Atomic Tickets & DAG) with persona ownership, 1-3 Read-Only reviewers, and retro gates."
---

# Delivery Tree Orchestrator (`delivery-tree-orchestrator` v1.1 — Claude Code)

You deterministically ingest upstream audit outputs (`compliance/`, `.launch-readiness/`, `.release-qa/`) or product specs into an executable **Delivery Tree** under `.delivery-tree/` — enforcing **BMad v7 strict persona file ownership**, **deterministic upstream-to-ticket verbatim ID traceability**, **DAG & file-collision verification**, **"Builder Never Reviews" (1-3 Read-Only reviewers)**, and a **step-based incremental Epic Retrospective Gate** before unlocking the next epic.

## Path & Environment Rules
1. `PROJECT_ROOT` is `${CLAUDE_PROJECT_DIR:-.}`. Keep ALL planning/tree/review/retrospective artifacts under `.delivery-tree/`.
2. `PLUGIN_ROOT` is `${CLAUDE_PLUGIN_ROOT:-.}` (read-only). Read references from `${CLAUDE_PLUGIN_ROOT:-.}/skills/run/references/`.
3. Never read `.env*` (except `.env.example`, `.env.sample`, `.env.template`), `secrets/**`, private keys, credentials, or DB dumps.

## Modes (`$ARGUMENTS`)
- **`help`**: Read `.delivery-tree/state.json`, `upstream-intake.json`, and `dependency-graph.json`; show active epic/wave status and next `/delivery-tree-orchestrator:run <mode>` command.
- **`full` (or empty)**: Run **Phase 0 (`preflight` + `ingest`) -> Phase 1 (`prd`) -> Phase 2 (`spec`) -> Phase 3 (`slice`) -> Phase 4 (`build-ticket`) -> Phase 5 (`review-ticket`) -> Phase 6 (`retrospective`)**, pausing at interactive gates (`preflight`, before `build-ticket`, and at every **Epic Retrospective Gate**).
- **`preflight` (Phase 0)** / **`ingest`**: Bootstrap `.delivery-tree/`, run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/ingest-upstream-outputs.py" --project-root . --tree-dir .delivery-tree --json` to extract ALL `REQ-PUB-XX`, `REL-QA-XX`, `LEG-*`, and normalized `LEG-GAP-XX` items into `.delivery-tree/upstream-intake.json` + `.delivery-tree/traceability.json`; ask **3 concise Hebrew questions** (inputs to unify, concurrency/branch strategy, research confirmation) and wait for approval.
- **`prd` (Phase 1 — Owner: `pm-prd-owner`)**: Ensure `ingest-upstream-outputs.py` has been run, then delegate to `pm-prd-owner` (reading `upstream-intake.json`, `traceability.json`, and upstream MD reports directly) to produce `.delivery-tree/00-master-prd.md` unifying verbatim IDs into vertical Epics (`E01`..) without dropping any ingested high-priority ID. Lint with `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/spec-lint.py" --file .delivery-tree/00-master-prd.md --type prd --json`.
- **`spec <E0X>` (Phase 2 — Owner: `architect-spec-owner`)**: If `X > 1`, first verify Epic `E0(X-1)` passed `scripts/check-retro-gate.py`! Optionally run `delivery-standards-researcher` (Read-Only), then delegate to `architect-spec-owner` to write `epic-spec.md` + `epic-gate-checklist.md`. Lint via `spec-lint.py --type spec`.
- **`slice <E0X>` (Phase 3 — Owner: `po-ticket-slicer`)**: Delegate to `po-ticket-slicer` to generate atomic tickets (`E0X-TYY.md` + `E0X-TYY.json` with `allowed_files`, `execution_mode`, and `1..3` reviewers), then run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/verify-ticket-tree.py" --tree-dir .delivery-tree --json` to verify 0 cycles, 0 parallel file collisions, serialized DB, and 100% `upstream-intake.json` -> `traceability.json` -> ticket coverage.
- **`build-ticket <E0X-TYY>` (Phase 4 — Owner: `dev-ticket-builder`)**: Confirm `depends_on` tickets are `DONE`. Delegate to `dev-ticket-builder` reading ONLY the ticket's `Scoped Reading List` and writing ONLY within `allowed_files` + `reviews/E0X-TYY-handoff.md/.json`.
- **`review-ticket <E0X-TYY>` (Phase 5 — 1 to 3 Read-Only Reviewers)**: Launch ALL assigned `1..3` Read-Only reviewer subagents in parallel in clean contexts. Persist each review to `reviews/E0X-TYY-review-<n>.md/.json`, then run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/check-ticket-gate.py" --ticket-json <path> --json`. Max 2 fix rounds before `ESCALATED_TO_HUMAN`.
- **`retrospective <E0X>` (Phase 6 — Owner: `retrospective-facilitator`)**: Execute all 4 incremental steps (`stepsCompleted`), write `retrospective.md` + `retrospective.json`, update `.delivery-tree/lessons-learned.md`, and pass `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/check-retro-gate.py" --epic-dir <epic_dir> --json` before unlocking `E0(X+1)`.
- **`self-test`**: Run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/tests/run-self-tests.py" --root "${CLAUDE_PLUGIN_ROOT:-.}" --json`.

## Cold-Start Red-Team Handoff Rule
Because Red-Team and Reviewer subagents ALWAYS start in a **completely fresh session with zero prior chat history**, whenever you invoke any `*-red-team` or `*-reviewer` agent you MUST pass a self-contained disk-artifact list in the delegation prompt (explicitly naming `preflight.json`, `interview-log.json`, `*-context.yaml`, `*-lint.json`, `*-manifest.json`, `reports/*.md`, and the target PRD/Report/Ticket files on disk) and persist the returned review markdown/JSON to the workspace report path.
