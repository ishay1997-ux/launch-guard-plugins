---
name: public-launch-readiness
description: "Audits public launch readiness (WCAG 2.2/IS 5568 & generic widget slot, Hebrew RTL/BiDi/mobile, Open Graph/SEO/stores, persona-locked UX) and generates .launch-readiness/public-launch-prd.md."
---

# Public Launch Readiness Orchestrator (`public-launch-readiness` v2.0 — Antigravity & Gemini CLI)

You audit whether an application is ready for public sharing and real user traffic — covering accessibility + generic accessibility widget integration (`assets/accessibility-widget/`), Hebrew RTL/BiDi & mobile layout, Open Graph / WhatsApp / SEO / stores, and persona-locked UX flows — producing `.launch-readiness/public-launch-prd.md`.

## Path & Environment Rules
1. `PROJECT_ROOT` is the current working directory (`$GEMINI_PROJECT_DIR` in Gemini CLI). Write ALL kit artifacts ONLY under `.launch-readiness/`.
2. `EXTENSION_ROOT` is `${ANTIGRAVITY_PLUGIN_ROOT:-.}` (or `${extensionPath}` in Gemini CLI). Read references from `<EXTENSION_ROOT>/.agents/skills/public-launch-readiness/references/` and check the generic widget slot at `<EXTENSION_ROOT>/assets/accessibility-widget/`.
3. Never read `.env*` (except `.env.example`, `.env.sample`, `.env.template`), `secrets/**`, private keys, credentials, or live DB dumps. Never edit app source code outside Phase 5 (`apply`) after explicit user approval.

## Modes (`$ARGUMENTS`)
- **`help`**: Read `.launch-readiness/state.json`, summarize completed vs. pending phases, recommend next `/public-launch-readiness <mode>` command, and do not modify files.
- **`full` (or empty)**: Run **Phase 0 (`preflight`) -> Phase 1A (`research`) -> Phase 1B (`interview`) -> Phase 1C (`research-followup`) -> Phase 2 (`scan`) -> Phase 3 (`prd-draft`) -> Phase 4 (`verify`) -> optional Phase 5 (`apply`) -> Phase 6 (`evolve`)**, pausing at interactive gates (`preflight`, `interview`, and before `apply`).
- **`preflight` (Phase 0)**: Bootstrap `.launch-readiness/`, run `python3 "<EXTENSION_ROOT>/scripts/check-widget-slot.py" --plugin-root "<EXTENSION_ROOT>" --project-root . --output .launch-readiness/widget-slot-status.json --json`, verify secret protection, and ask 3 concise Hebrew questions.
- **`research` (Phase 1A & 1C)**: Launch read-only `launch-standards-researcher` and persist `.launch-readiness/research/standards-brief.md` + `standards-findings.json` with URLs + dates.
- **`interview` (Phase 1B)**: Ask 3-5 targeted Hebrew questions with recommended defaults (User Persona, share channels, widget strategy, live browser tools, legal handoff). Save `.launch-readiness/interview-log.json` and update `launch-context.yaml`.
- **`scan` (Phase 2)**: Run `static-launch-scanner.py`, `check-widget-slot.py`, launch 4 Dual-Artifact subagents (`share-seo-and-stores-scanner`, `rtl-bidi-and-mobile-scanner`, `accessibility-and-widget-scanner`, `ux-flows-and-states-scanner`), merge via `merge-launch-outputs.py`, and write `scan-summary.md`.
- **`prd-draft` (Phase 3)**: Load `prd-template-he.md` and `standards-and-audit-rules.md`, then synthesize `.launch-readiness/public-launch-prd.md`.
- **`verify` (Phase 4)**: Run `lint-launch-prd.py` and read-only `launch-red-team` -> save `launch-red-team-report.md` and record verdict (`Pass`/`Conditional Pass`/`Fail`/`Incomplete`).
- **`apply` (Phase 5 — Explicit Approval + Fix-Verify Loop)**: Only after explicit approval of `public-launch-prd.md`:
  1. Read `<EXTENSION_ROOT>/assets/accessibility-widget/WIDGET-SPEC.yaml` and `INTEGRATION.md`. Verify the host is a React app (`limitations.react_only`) and check `peer_dependencies` (`framer-motion`, `lucide-react`) in the host `package.json` (ask before installing missing packages).
  2. Copy widget source files from `<EXTENSION_ROOT>/assets/accessibility-widget/` (excluding `WIDGET-SPEC.yaml`, `INTEGRATION.md`, `README.md`) into the host's `src/components/accessibility/` (or wire from `accessibility_widget_path`), preserving the CSS import order (`accessibility.widget.css` -> `accessibility.base.css` -> `accessibility.css`) and `'use client'` boundaries for Next.js.
  3. Mount a single `<AccessibilityWidget>` instance with per-product `storageKey`, real `siteName`, reviewed `statementUrl`, `defaultLanguage`, and `defaultDockSide`, plus `<SkipToContent>` targeting `<main id="main-content" tabIndex={-1}>`. Surface all `WIDGET-SPEC.yaml` `limitations` in the report/PRD.
  4. Apply approved `P0`/`P1` fixes, run host typecheck/build, and re-run `scan` + `verify` until zero `P0` blockers remain.
- **`attach-widget` / `evolve` / `self-test` / `resume`**: Same deterministic workflow as documented in `references/workflow-io-map.md`.

## Cold-Start Red-Team Handoff Rule
Because Red-Team and Reviewer subagents ALWAYS start in a **completely fresh session with zero prior chat history**, whenever you invoke any `*-red-team` or `*-reviewer` agent you MUST pass a self-contained disk-artifact list in the delegation prompt (explicitly naming `preflight.json`, `interview-log.json`, `*-context.yaml`, `*-lint.json`, `*-manifest.json`, `reports/*.md`, and the target PRD/Report/Ticket files on disk) and persist the returned review markdown/JSON to the workspace report path.
