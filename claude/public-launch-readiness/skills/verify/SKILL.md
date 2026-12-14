---
name: verify
description: "Lint .launch-readiness/public-launch-prd.md and run cold-start launch-red-team review for Pass/Conditional Pass/Fail verdict."
---

# Public Launch PRD Verification (`/public-launch-readiness:verify`)

1. Run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/lint-launch-prd.py" --prd .launch-readiness/public-launch-prd.md --manifest .launch-readiness/launch-manifest.json --output .launch-readiness/prd-lint.json --json`.
2. Launch read-only `launch-red-team` in a **completely fresh cold-start session with zero prior chat history**, passing a self-contained disk-artifact list (`preflight.json`, `interview-log.json`, `launch-context.yaml`, `widget-slot-status.json`, `prd-lint.json`, `launch-manifest.json`, `reports/*.md`, `.launch-readiness/public-launch-prd.md`).
3. Persist the returned review to `.launch-readiness/launch-red-team-report.md` and record verdict (`Pass`/`Conditional Pass`/`Fail`/`Incomplete`).
