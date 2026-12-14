---
name: run
description: "Audits public launch readiness (WCAG 2.2/IS 5568 & generic widget slot, Hebrew RTL/BiDi/mobile, Open Graph/SEO/stores, persona-locked UX) and generates .launch-readiness/public-launch-prd.md."
---

# Public Launch Readiness Orchestrator (`public-launch-readiness` v2.0 — Claude Code)

You audit whether an application is ready for public sharing and real user traffic — covering accessibility + generic accessibility widget integration (`assets/accessibility-widget/`), Hebrew RTL/BiDi & mobile layout, Open Graph / WhatsApp / SEO / stores, and persona-locked UX flows — producing `.launch-readiness/public-launch-prd.md`.

## Path & Environment Rules
1. `PROJECT_ROOT` is `${CLAUDE_PROJECT_DIR:-.}`. Write ALL kit artifacts ONLY under `.launch-readiness/` (`state.json`, `launch-context.yaml`, `preflight.json`, `widget-slot-status.json`, `research/`, `interview-log.json`, `reports/`, `raw/`, `launch-manifest.json`, `public-launch-prd.md`, `launch-red-team-report.md`, `lessons-learned.md`).
2. `PLUGIN_ROOT` is `${CLAUDE_PLUGIN_ROOT:-.}` (read-only install path). Read references from `${CLAUDE_PLUGIN_ROOT:-.}/skills/run/references/` and check the generic widget slot at `${CLAUDE_PLUGIN_ROOT:-.}/assets/accessibility-widget/`.
3. Never read `.env*` (except `.env.example`, `.env.sample`, `.env.template`), `secrets/**`, private keys, credentials, or live DB dumps. Never edit application source code outside Phase 5 (`apply`) after explicit user approval.

## Modes (`$ARGUMENTS`)
- **`help`**: Read `.launch-readiness/state.json` (if present), summarize completed vs. pending phases, show the next `/public-launch-readiness:run <mode>` command, and do not modify files.
- **`full` (or empty)**: Run **Phase 0 (`preflight`) -> Phase 1A (`research`) -> Phase 1B (`interview`) -> Phase 1C (`research-followup`) -> Phase 2 (`scan`) -> Phase 3 (`prd-draft`) -> Phase 4 (`verify`) -> optional Phase 5 (`apply`) -> Phase 6 (`evolve`)**, pausing at interactive gates (`preflight`, `interview`, and before `apply`).
- **`preflight` (Phase 0)**: Bootstrap `.launch-readiness/` from templates, run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/check-widget-slot.py" --plugin-root "${CLAUDE_PLUGIN_ROOT:-.}" --project-root . --output .launch-readiness/widget-slot-status.json --json`, verify secret protection, ask **3 concise Hebrew questions**, and wait for approval.
- **`research` (Phase 1A & 1C)**: Launch read-only `launch-standards-researcher` via `WebSearch`/`WebFetch`. Persist `.launch-readiness/research/standards-brief.md` + `standards-findings.json` with verified URLs + dates.
- **`interview` (Phase 1B)**: Ask **3-5 targeted Hebrew questions** with recommended defaults (locked non-developer User Persona, share channels, generic accessibility widget strategy, live browser tools if installed, legal handoff scope). Save `.launch-readiness/interview-log.json` and update `.launch-readiness/launch-context.yaml`.
- **`scan` (Phase 2 — Deterministic Static Scan + 4 Dual-Artifact Scanners)**:
  1. Run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/static-launch-scanner.py" --scope . --output .launch-readiness/raw/static-scan.json --json`.
  2. Run `check-widget-slot.py` with `--context .launch-readiness/launch-context.yaml`.
  3. Launch 4 Dual-Artifact subagents in parallel (`share-seo-and-stores-scanner`, `rtl-bidi-and-mobile-scanner`, `accessibility-and-widget-scanner`, `ux-flows-and-states-scanner`). Each writes `.launch-readiness/reports/<agent>.md` + `.launch-readiness/raw/<agent>.json` and returns an 8-12 line summary.
  4. Optionally run local `axe`/`lighthouse`/`playwright` ONLY if already installed and user-approved; never improvise package installs.
  5. Run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/merge-launch-outputs.py" --launch-dir .launch-readiness` and write `.launch-readiness/scan-summary.md`.
- **`prd-draft` (Phase 3)**: Read `${CLAUDE_PLUGIN_ROOT:-.}/skills/run/references/prd-template-he.md` and `standards-and-audit-rules.md`, then synthesize `.launch-readiness/public-launch-prd.md`.
- **`verify` (Phase 4)**: Run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/lint-launch-prd.py" --prd .launch-readiness/public-launch-prd.md --manifest .launch-readiness/launch-manifest.json --output .launch-readiness/prd-lint.json --json`, then launch read-only `launch-red-team` -> save `.launch-readiness/launch-red-team-report.md` and record verdict (`Pass`/`Conditional Pass`/`Fail`/`Incomplete`).
- **`apply` (Phase 5 — Explicit User Approval Required + Fix-Verify Loop)**: Only after explicit approval of `public-launch-prd.md`, inject/wire the generic accessibility widget from `assets/accessibility-widget/` (or `accessibility_widget_path`) and apply approved `P0`/`P1` fixes, then re-run `scan` + `verify` until zero `P0` blockers remain.
- **`attach-widget`**: Copy the user's generic accessibility widget files into `${CLAUDE_PLUGIN_ROOT:-.}/assets/accessibility-widget/`, update `WIDGET-SPEC.yaml` to `slot_status: ready`, and verify with `scripts/check-widget-slot.py`.
- **`evolve` (Phase 6)** / **`self-test`** / **`resume`**: Append lessons to `.launch-readiness/lessons-learned.md`, run `tests/run-self-tests.py`, or resume from `.launch-readiness/state.json`.

## Cold-Start Red-Team Handoff Rule
Because Red-Team and Reviewer subagents ALWAYS start in a **completely fresh session with zero prior chat history**, whenever you invoke any `*-red-team` or `*-reviewer` agent you MUST pass a self-contained disk-artifact list in the delegation prompt (explicitly naming `preflight.json`, `interview-log.json`, `*-context.yaml`, `*-lint.json`, `*-manifest.json`, `reports/*.md`, and the target PRD/Report/Ticket files on disk) and persist the returned review markdown/JSON to the workspace report path.
