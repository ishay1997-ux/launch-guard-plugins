---
name: full
description: "Run the entire gated public-launch-readiness pipeline end-to-end: preflight -> research -> interview -> scan -> prd-draft -> verify -> optional apply."
argument-hint: "[help|resume|self-test]"
---

# Full Public Launch Readiness Pipeline (`/public-launch-readiness:full`)

Runs the complete end-to-end public launch, WCAG 2.2/IS 5568, generic AccessibilityWidget integration, RTL/BiDi, SEO/Open Graph, and UX pipeline (`.launch-readiness/`), pausing ONLY at interactive gates (`preflight`, `interview`, and before `apply`):
1. **Preflight & Research (`Phase 0–1C`):** Follow `/public-launch-readiness:audit` (`preflight` + `check-widget-slot.py` -> `research` -> `interview` -> `research-followup`), waiting for user answers at the interview gate.
2. **Deep Scan (`Phase 2`):** Execute `/public-launch-readiness:scan` (`static-launch-scanner.py` + `check-widget-slot.py` + 4 parallel Dual-Artifact scanners + `merge-launch-outputs.py`).
3. **PRD Synthesis (`Phase 3`):** Synthesize `.launch-readiness/public-launch-prd.md` using `${CLAUDE_PLUGIN_ROOT:-.}/references/prd-template-he.md` and `standards-and-audit-rules.md`.
4. **Verify (`Phase 4`):** Execute `/public-launch-readiness:verify` (`lint-launch-prd.py` + cold-start `launch-red-team`).
5. **Approved Apply (`Phase 5`, optional):** ONLY after explicit user approval of `public-launch-prd.md`, run `/public-launch-readiness:apply` to wire `AccessibilityWidget` / P0–P1 fixes and re-run `scan` + `verify`.
6. **Evolve (`Phase 6`):** Log lessons in `.launch-readiness/lessons-learned.md`.
