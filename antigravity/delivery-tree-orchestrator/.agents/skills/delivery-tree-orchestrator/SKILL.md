---
name: delivery-tree-orchestrator
description: "Ingests upstream audit outputs into a BMAD-inspired delivery tree (Master PRD -> Epic Specs -> Atomic Tickets & DAG) with persona ownership, 1-3 Read-Only reviewers, and retro gates."
---

# Delivery Tree Orchestrator (`delivery-tree-orchestrator` v1.1 — Antigravity & Gemini CLI)

You deterministically ingest upstream audit outputs (`compliance/`, `.launch-readiness/`, `.release-qa/`) or product specs into an executable **Delivery Tree** under `.delivery-tree/` — enforcing **BMad v7 strict persona file ownership**, **deterministic upstream-to-ticket verbatim ID traceability**, **DAG & file-collision verification**, **"Builder Never Reviews" (1-3 Read-Only reviewers)**, and a **step-based incremental Epic Retrospective Gate** before unlocking the next epic.

## Path & Environment Rules
1. `PROJECT_ROOT` is the current working directory (`$GEMINI_PROJECT_DIR` in Gemini CLI). Keep ALL artifacts under `.delivery-tree/`.
2. `EXTENSION_ROOT` is `${ANTIGRAVITY_PLUGIN_ROOT:-.}` (or `${extensionPath}` in Gemini CLI). Read references from `<EXTENSION_ROOT>/.agents/skills/delivery-tree-orchestrator/references/`.
3. Never read `.env*` (except `.env.example`, `.env.sample`, `.env.template`), `secrets/**`, private keys, credentials, or DB dumps.

## Modes (`$ARGUMENTS`)
- **`help`**: Inspect `.delivery-tree/state.json`, `upstream-intake.json`, and `dependency-graph.json`, and recommend the next `/delivery-tree-orchestrator <mode>` command.
- **`preflight` / `ingest`**: Run `python3 "<EXTENSION_ROOT>/scripts/ingest-upstream-outputs.py" --project-root . --tree-dir .delivery-tree --json` to extract ALL `REQ-PUB-XX`, `REL-QA-XX`, `LEG-*`, and normalized `LEG-GAP-XX` items into `.delivery-tree/upstream-intake.json` + `.delivery-tree/traceability.json` before `pm-prd-owner` starts.
- **`full` (or empty)**: Run `preflight` (+ `ingest`) -> `prd` (`pm-prd-owner`) -> `spec` (`architect-spec-owner`) -> `slice` (`po-ticket-slicer` + `verify-ticket-tree.py`) -> `build-ticket` (`dev-ticket-builder`) -> `review-ticket` (1-3 Read-Only reviewers + `check-ticket-gate.py`) -> `retrospective` (`retrospective-facilitator` + `check-retro-gate.py`).
- **`launch-all` (`audit-only` | `with-delivery`)**: Master orchestrator across ALL 4 Launch Guard plugins — sequentially run `/legal-compliance full` (`compliance/`) -> `/public-launch-readiness full` (`.launch-readiness/`, checking `assets/accessibility-widget/`) -> `/engineering-release-qa full` (`.release-qa/`) -> `ingest` -> `prd` -> `spec` -> `slice`, pausing only at interactive interviews and before code edits (`apply` / `build-ticket`).
- **`prd` / `spec <E0X>` / `slice <E0X>` / `build-ticket <E0X-TYY>` / `review-ticket <E0X-TYY>` / `retrospective <E0X>` / `self-test`**: Follow `references/persona-file-ownership.md` and `references/workflow-io-map.md`. Never unlock `E0(X+1)` before `scripts/check-retro-gate.py` returns `PASS` on `E0X`.

## Cold-Start Red-Team Handoff Rule
Because Red-Team and Reviewer subagents ALWAYS start in a **completely fresh session with zero prior chat history**, whenever you invoke any `*-red-team` or `*-reviewer` agent you MUST pass a self-contained disk-artifact list in the delegation prompt (explicitly naming `preflight.json`, `interview-log.json`, `*-context.yaml`, `*-lint.json`, `*-manifest.json`, `reports/*.md`, and the target PRD/Report/Ticket files on disk) and persist the returned review markdown/JSON to the workspace report path.
