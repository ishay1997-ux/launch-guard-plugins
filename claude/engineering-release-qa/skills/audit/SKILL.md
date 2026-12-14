---
name: audit
description: "Full gated release QA audit (architecture, tests, OWASP/ASVS, bot defense & rate limiting, migrations, Smoke & Rollback) producing .release-qa/."
argument-hint: "[help|preflight|research|interview|report-draft|resume|self-test]"
---

# Engineering Release QA Audit (`engineering-release-qa` v1.0 — Claude Code)

You run the full gated release-readiness audit covering architecture & AI-code quality, automated tests, OWASP/ASVS security, **bot protection & rate limiting**, performance/observability, DB migrations (`Expand-Contract`), `.env.example` hygiene, `Smoke Test`, and `Rollback` — producing `.release-qa/release-readiness-report.md`.

## Path & Environment Rules
1. `PROJECT_ROOT` is `${CLAUDE_PROJECT_DIR:-.}`. Write ALL kit artifacts ONLY under `.release-qa/`.
2. `PLUGIN_ROOT` is `${CLAUDE_PLUGIN_ROOT:-.}` (read-only). Read references from `${CLAUDE_PLUGIN_ROOT:-.}/references/`.
3. **Hard Security Guardrails:** Never read `.env*` (except `.env.example`, `.env.sample`, `.env.template`), `secrets/**`, private keys, credentials, or DB dumps. Never run destructive DB migrations, deploy commands, or package installs. Never edit application source code outside `/engineering-release-qa:apply` after explicit user approval.

## Workflow (`$ARGUMENTS`)
- **`help`**: Read `.release-qa/state.json` (if present), summarize completed vs. pending phases, and show the next `/engineering-release-qa:<action>` command (`audit`, `scan`, `verify`, `apply`).
- **Default (empty / `full`)**: Execute **Phase 0 (`preflight`) -> Phase 1A (`research`) -> Phase 1B (`interview`) -> Phase 1C (`research-followup`) -> `/engineering-release-qa:scan` -> `report-draft` -> `/engineering-release-qa:verify` -> optional `/engineering-release-qa:apply` -> Phase 6 (`evolve`)**, pausing at interactive gates (`preflight`, `interview`, before optional read-only CLI checks, and before `apply`).
- **`preflight`**: Bootstrap `.release-qa/` from templates, verify secret protection, ask **3 concise Hebrew questions** (target stack/environment, critical attack/bot surface, research confirmation), and wait for approval.
- **`research`**: Launch read-only `release-standards-researcher` via `WebSearch`/`WebFetch`. Persist `.release-qa/research/standards-brief.md` + `standards-findings.json` with verified URLs + dates.
- **`interview`**: Ask **3-5 targeted Hebrew questions** with recommended defaults (critical user/payment/AI flows, edge WAF/Cloudflare setup, backup/restore reality, permission to run existing read-only `test`/`typecheck`/`audit` commands). Save `.release-qa/interview-log.json` and update `.release-qa/release-context.yaml`.
- **`report-draft`**: Read `${CLAUDE_PLUGIN_ROOT:-.}/references/release-report-template-he.md` and `security-bot-and-qa-standards.md`, then synthesize `.release-qa/release-readiness-report.md` (`REL-QA-XX`, `BLOCKER`/`HIGH`/`MEDIUM`, Security & Bot Defense matrix, test plan, migration safety, `Smoke Test`, `Rollback`, and handoffs to `/legal-compliance:drift-check` and `/public-launch-readiness:scan`).
- **`resume`** / **`self-test`**: Resume from `.release-qa/state.json` or run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/tests/run-self-tests.py" --root "${CLAUDE_PLUGIN_ROOT:-.}" --json`.
