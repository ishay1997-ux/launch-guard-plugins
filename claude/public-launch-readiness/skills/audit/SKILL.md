---
name: audit
description: "Full gated public launch readiness audit (WCAG 2.2/IS 5568 & widget slot, Hebrew RTL/BiDi/mobile, Open Graph/SEO, persona UX) producing public-launch-prd.md."
argument-hint: "[help|preflight|research|interview|prd-draft|resume|self-test]"
---

# Public Launch Readiness Audit (`public-launch-readiness` v2.0 — Claude Code)

You run the full gated public-launch audit covering accessibility + generic accessibility widget integration (`assets/accessibility-widget/`), Hebrew RTL/BiDi & mobile layout, Open Graph / WhatsApp / SEO / stores, and persona-locked UX flows — producing `.launch-readiness/public-launch-prd.md`.

## Path & Environment Rules
1. `PROJECT_ROOT` is `${CLAUDE_PROJECT_DIR:-.}`. Write ALL kit artifacts ONLY under `.launch-readiness/`.
2. `PLUGIN_ROOT` is `${CLAUDE_PLUGIN_ROOT:-.}` (read-only). Read references from `${CLAUDE_PLUGIN_ROOT:-.}/references/` and inspect the generic widget slot at `${CLAUDE_PLUGIN_ROOT:-.}/assets/accessibility-widget/`.
3. Never read `.env*` (except `.env.example`, `.env.sample`, `.env.template`), `secrets/**`, private keys, credentials, or live DB dumps. Never edit application source code outside `/public-launch-readiness:apply` after explicit user approval.

## Workflow (`$ARGUMENTS`)
- **`help`**: Read `.launch-readiness/state.json` (if present), summarize completed vs. pending phases, and show the next `/public-launch-readiness:<action>` command (`audit`, `scan`, `verify`, `apply`, `attach-widget`).
- **Default (empty / `full`)**: Execute **Phase 0 (`preflight`) -> Phase 1A (`research`) -> Phase 1B (`interview`) -> Phase 1C (`research-followup`) -> `/public-launch-readiness:scan` -> `prd-draft` -> `/public-launch-readiness:verify` -> optional `/public-launch-readiness:apply` -> Phase 6 (`evolve`)**, pausing at interactive gates (`preflight`, `interview`, and before `apply`).
- **`preflight`**: Bootstrap `.launch-readiness/` from templates, run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/check-widget-slot.py" --plugin-root "${CLAUDE_PLUGIN_ROOT:-.}" --project-root . --output .launch-readiness/widget-slot-status.json --json`, verify secret protection, ask **3 concise Hebrew questions**, and wait for approval.
- **`research`**: Launch read-only `launch-standards-researcher` via `WebSearch`/`WebFetch` and persist `.launch-readiness/research/standards-brief.md` + `standards-findings.json` with verified URLs + dates.
- **`interview`**: Ask **3-5 targeted Hebrew questions** with recommended defaults (locked non-developer User Persona, share channels, generic accessibility widget strategy, live browser tools if installed, legal handoff scope). Save `.launch-readiness/interview-log.json` and update `.launch-readiness/launch-context.yaml`.
- **`prd-draft`**: Read `${CLAUDE_PLUGIN_ROOT:-.}/references/prd-template-he.md` and `standards-and-audit-rules.md`, then synthesize `.launch-readiness/public-launch-prd.md`.
- **`resume`** / **`self-test`**: Resume from `.launch-readiness/state.json` or run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/tests/run-self-tests.py" --root "${CLAUDE_PLUGIN_ROOT:-.}" --json`.
