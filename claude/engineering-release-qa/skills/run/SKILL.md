---
name: run
description: "Audits release QA: architecture, tests, OWASP/ASVS AppSec, bot defense & rate limiting, performance, migrations, Smoke & Rollback."
---

# Engineering Release QA Orchestrator (`engineering-release-qa` v1.0 — Claude Code)

You audit whether a codebase and deployment setup are ready for production traffic — covering architecture & AI-code quality, automated tests, OWASP/ASVS security, **bot protection & rate limiting**, performance/observability, DB migrations (`Expand-Contract`), `.env.example` hygiene, `Smoke Test`, and `Rollback` — producing `.release-qa/release-readiness-report.md`.

## Path & Environment Rules
1. `PROJECT_ROOT` is `${CLAUDE_PROJECT_DIR:-.}`. Write ALL kit artifacts ONLY under `.release-qa/` (`state.json`, `release-context.yaml`, `preflight.json`, `research/`, `interview-log.json`, `reports/`, `raw/`, `release-manifest.json`, `release-readiness-report.md`, `report-lint.json`, `release-red-team-report.md`, `lessons-learned.md`).
2. `PLUGIN_ROOT` is `${CLAUDE_PLUGIN_ROOT:-.}` (read-only install path). Read references from `${CLAUDE_PLUGIN_ROOT:-.}/skills/run/references/`.
3. **Hard Security Guardrails:** Never read `.env*` (except `.env.example`, `.env.sample`, `.env.template`), `secrets/**`, private keys, credentials, or DB dumps. Never run destructive DB migrations, deploy commands, or package installs. Never edit application source code outside Phase 5 (`apply`) after explicit user approval.

## Modes (`$ARGUMENTS`)
- **`help`**: Read `.release-qa/state.json` (if present), summarize completed vs. pending phases, show the next `/engineering-release-qa:run <mode>` command, and do not modify files.
- **`full` (or empty)**: Run **Phase 0 (`preflight`) -> Phase 1A (`research`) -> Phase 1B (`interview`) -> Phase 1C (`research-followup`) -> Phase 2 (`scan`) -> Phase 3 (`report-draft`) -> Phase 4 (`verify`) -> optional Phase 5 (`apply`) -> Phase 6 (`evolve`)**, pausing at interactive gates (`preflight`, `interview`, before running optional read-only CLI checks, and before `apply`).
- **`preflight` (Phase 0)**: Bootstrap `.release-qa/` from templates, verify secret protection, ask **3 concise Hebrew questions** (target stack/environment, critical attack/bot surface, research confirmation), and wait for approval.
- **`research` (Phase 1A & 1C)**: Launch read-only `release-standards-researcher` via `WebSearch`/`WebFetch`. Persist `.release-qa/research/standards-brief.md` + `standards-findings.json` with verified URLs + dates.
- **`interview` (Phase 1B)**: Ask **3-5 targeted Hebrew questions** with recommended defaults (critical user/payment/AI flows, edge WAF/Cloudflare setup, backup/restore reality, permission to run existing read-only `test`/`typecheck`/`audit` commands). Save `.release-qa/interview-log.json` and update `.release-qa/release-context.yaml`.
- **`scan` (Phase 2 — Deterministic Static Scan + 4 Dual-Artifact Scanners)**:
  1. Run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/static-release-scanner.py" --scope . --output .release-qa/raw/static-scan.json --json`.
  2. Launch 4 Dual-Artifact subagents in parallel (`architecture-and-quality-scanner`, `test-coverage-scanner`, `appsec-and-data-scanner`, `performance-and-ops-scanner`). Each writes `.release-qa/reports/<agent>.md` + `.release-qa/raw/<agent>.json` and returns an 8-12 line summary.
  3. Run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/merge-release-outputs.py" --qa-dir .release-qa` and write `.release-qa/scan-summary.md`.
- **`report-draft` (Phase 3)**: Read `${CLAUDE_PLUGIN_ROOT:-.}/skills/run/references/release-report-template-he.md` and `security-bot-and-qa-standards.md`, then synthesize `.release-qa/release-readiness-report.md` (`REL-QA-XX`, `BLOCKER`/`HIGH`/`MEDIUM`, Security & Bot Defense matrix, test plan, migration safety, `Smoke Test`, `Rollback`, and handoffs to `/legal-compliance:run drift-check` and `/public-launch-readiness:run scan`).
- **`verify` (Phase 4)**:
  1. Run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/lint-release-report.py" --report .release-qa/release-readiness-report.md --manifest .release-qa/release-manifest.json --output .release-qa/report-lint.json --json`.
  2. If `allow_readonly_cli_checks: true` and user approved, run existing read-only repo checks (`npm test` / `pytest` / `tsc --noEmit` / `npm audit`) and record results without modifying code or DBs.
  3. Launch read-only `release-red-team` (`opus`, `memory: project`) -> save `.release-qa/release-red-team-report.md` and record verdict (`Go`/`Conditional Go`/`No-Go`/`Incomplete`).
- **`apply` (Phase 5 — Explicit User Approval Required + Blocker Closure Loop)**: Only after explicit approval of `release-readiness-report.md`, apply approved `BLOCKER`/`HIGH` fixes or add approved tests/headers/rate-limiting, then re-run `scan` + `verify` until zero `BLOCKER` findings remain.
- **`evolve` (Phase 6)** / **`self-test`** / **`resume`**: Append production/QA lessons to `.release-qa/lessons-learned.md`, run `tests/run-self-tests.py`, or resume from `.release-qa/state.json`.

## Cold-Start Red-Team Handoff Rule
Because Red-Team and Reviewer subagents ALWAYS start in a **completely fresh session with zero prior chat history**, whenever you invoke any `*-red-team` or `*-reviewer` agent you MUST pass a self-contained disk-artifact list in the delegation prompt (explicitly naming `preflight.json`, `interview-log.json`, `*-context.yaml`, `*-lint.json`, `*-manifest.json`, `reports/*.md`, and the target PRD/Report/Ticket files on disk) and persist the returned review markdown/JSON to the workspace report path.
