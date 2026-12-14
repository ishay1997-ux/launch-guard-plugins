# Engineering Release QA Kit (`engineering-release-qa` v1.0.0)

Focused Google Antigravity & Gemini CLI kit for engineering release readiness: architecture & AI-code quality, test coverage, OWASP/ASVS AppSec, bot protection & rate limiting, performance/observability, safe DB migrations, `.env.example` drift, Smoke Test, and Rollback.

## Quick Commands
- `/engineering-release-qa help` — inspect `.release-qa/state.json` and next step.
- `/engineering-release-qa self-test` — run all 8 deterministic self-tests (`tests/run-self-tests.py`).
- `/engineering-release-qa full` — run `preflight` -> `research` -> `interview` -> `scan` -> `report-draft` -> `verify` -> optional approved `apply` -> `evolve`.

## Guardrails
1. Never read `.env*` (except `.env.example`, `.env.sample`, `.env.template`), `secrets/**`, private keys, credentials, or live DB dumps.
2. Never run destructive DB migrations, deploys, or edit app source code before explicit user approval.
3. Never claim "100% secure" or equate static code review with a live penetration test or WAF audit.
