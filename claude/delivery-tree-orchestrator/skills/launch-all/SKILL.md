---
name: launch-all
description: "Master orchestrator: runs legal-compliance, public-launch-readiness, engineering-release-qa, and delivery-tree-orchestrator end-to-end."
argument-hint: "[audit-only|with-delivery]"
---

# Master Launch Guard Pipeline (`/delivery-tree-orchestrator:launch-all`)

You are the **single master entry point** when the user wants one command to audit and prepare an entire project for public launch across all 4 Launch Guard plugins, pausing ONLY at required user interviews and approval gates.

## Execution Sequence
1. **Stage 1 — Legal & Privacy Compliance:** Run the full `legal-compliance` audit (`/legal-compliance:full`) -> produces `compliance/privacy-manifest.json`, `compliance/gap-analysis.md` (`LEG-XX`), `compliance/drafts/`, and `compliance/lawyer-review-pack.docx`.
2. **Stage 2 — Public Launch, Accessibility Widget & RTL/UX:** Run the full `public-launch-readiness` audit (`/public-launch-readiness:full`) -> produces `.launch-readiness/public-launch-prd.md` (`REQ-PUB-XX`), checking `assets/accessibility-widget/` (`AccessibilityWidget` v1.0.0) and surfacing its `WIDGET-SPEC.yaml` prerequisites & limitations. *(Defer source edits to Stage 4 unless the user explicitly approves Stage 2 `apply` right away).*
3. **Stage 3 — Engineering Release QA & AppSec/Bot Defense:** Run the full `engineering-release-qa` audit (`/engineering-release-qa:full`) -> produces `.release-qa/release-readiness-report.md` (`REL-QA-XX`).
4. **Stage 4 — Unified Delivery Tree (`ingest -> plan`, plus gated `build -> review -> retro`):**
   - Run `/delivery-tree-orchestrator:ingest` to deterministically unify all `LEG-*`, `LEG-GAP-*`, `REQ-PUB-*`, and `REL-QA-*` findings into `.delivery-tree/upstream-intake.json` + `traceability.json`.
   - Run `/delivery-tree-orchestrator:plan` (`Master PRD` -> `Epic Spec` -> `Atomic Tickets & DAG`).
   - **Halt at the execution gate** and present the unified summary + ticket tree to the user. If `$ARGUMENTS` is `audit-only`, stop here; otherwise, upon explicit approval, proceed wave-by-wave with `/delivery-tree-orchestrator:build`, `:review`, and `:retro`.

## Hard Guardrails
- Never read `.env*` (except `.env.example`/`.sample`/`.template`), `secrets/**`, private keys, credentials, or live DB dumps.
- Never silently drop any `BLOCKER`/`P0`/`HIGH` finding between upstream reports and `.delivery-tree/`.
- Never modify application source code before explicit user approval.
