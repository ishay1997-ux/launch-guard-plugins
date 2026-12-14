---
name: verify
description: "Lint release-readiness-report.md, run approved read-only checks, and run cold-start release-red-team review."
---

# Engineering Release QA Verification (`/engineering-release-qa:verify`)

1. Run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/lint-release-report.py" --report .release-qa/release-readiness-report.md --manifest .release-qa/release-manifest.json --output .release-qa/report-lint.json --json`.
2. If `allow_readonly_cli_checks: true` and user approved, run existing read-only repo checks (`npm test` / `pytest` / `tsc --noEmit` / `npm audit`) and record results without modifying code or DBs.
3. Launch read-only `release-red-team` (`opus`, `memory: project`) in a **completely fresh cold-start session**, passing a self-contained disk-artifact list (`preflight.json`, `interview-log.json`, `release-context.yaml`, `report-lint.json`, `release-manifest.json`, `reports/*.md`, `.release-qa/release-readiness-report.md`). Persist `.release-qa/release-red-team-report.md` and record verdict (`Go`/`Conditional Go`/`No-Go`/`Incomplete`).
