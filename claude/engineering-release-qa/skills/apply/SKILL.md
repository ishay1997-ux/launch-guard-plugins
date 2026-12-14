---
name: apply
description: "Apply user-approved BLOCKER/HIGH release QA fixes, add tests/headers/rate-limiting, and re-run scan + verify."
disable-model-invocation: true
---

# Approved QA Remediation (`/engineering-release-qa:apply`)

Execute ONLY after explicit user approval of `.release-qa/release-readiness-report.md`:
1. Apply approved `BLOCKER`/`HIGH` fixes, tests, security headers, or rate-limiting changes strictly within approved scope.
2. Re-run `/engineering-release-qa:scan` and `/engineering-release-qa:verify` until zero `BLOCKER` findings remain.
