---
name: full
description: "Run the entire gated engineering-release-qa pipeline end-to-end: preflight -> research -> interview -> scan -> report-draft -> verify -> optional apply."
argument-hint: "[help|resume|self-test]"
---

# Full Engineering Release QA Pipeline (`/engineering-release-qa:full`)

Runs the complete end-to-end engineering, OWASP/ASVS, bot defense, testing, migration, Smoke & Rollback QA pipeline (`.release-qa/`), pausing ONLY at interactive gates (`preflight`, `interview`, before optional read-only CLI checks, and before `apply`):
1. **Preflight & Research (`Phase 0–1C`):** Follow `/engineering-release-qa:audit` (`preflight` -> `research` -> `interview` -> `research-followup`).
2. **Deep Scan (`Phase 2`):** Execute `/engineering-release-qa:scan` (`static-release-scanner.py` + 4 parallel Dual-Artifact scanners + `merge-release-outputs.py`).
3. **Report Synthesis (`Phase 3`):** Synthesize `.release-qa/release-readiness-report.md` (`REL-QA-XX`, Security & Bot Defense matrix, `Smoke Test`, `Rollback`).
4. **Verify (`Phase 4`):** Execute `/engineering-release-qa:verify` (`lint-release-report.py` + approved read-only repo checks + cold-start `release-red-team`).
5. **Approved Apply (`Phase 5`, optional):** ONLY after explicit user approval of `release-readiness-report.md`, run `/engineering-release-qa:apply` and re-run `scan` + `verify` until zero `BLOCKER` findings remain.
6. **Evolve (`Phase 6`):** Log lessons in `.release-qa/lessons-learned.md`.
