---
name: full
description: "Run the entire gated legal-compliance pipeline end-to-end: preflight -> research -> interview -> scan -> draft -> verify -> export-docx -> evolve."
argument-hint: "[help|resume|self-test]"
---

# Full Legal Compliance Pipeline (`/legal-compliance:full`)

Runs the complete end-to-end legal & privacy audit pipeline (`compliance/`), pausing ONLY at interactive gates (`preflight` and `interview`):
1. **Preflight & Research (`Phase 0–1C`):** Follow `/legal-compliance:audit` (`preflight` -> `research` -> `interview` -> `research-followup`), waiting for user answers at the interview gate.
2. **Deep Scan (`Phase 2`):** Execute `/legal-compliance:scan` (`static-legal-scanner.py` + 4 parallel Dual-Artifact scanners + `merge-compliance-outputs.py` -> `compliance/gap-analysis.md` with `LEG-XX` IDs).
3. **Drafts (`Phase 3`):** Execute `/legal-compliance:draft` (populated Hebrew drafts under `compliance/drafts/`).
4. **Verify & Export (`Phase 4`):** Execute `/legal-compliance:verify` (`lint-compliance-docs.py` + cold-start `legal-red-team` + `export-lawyer-docx.py`).
5. **Evolve (`Phase 6`):** Log process improvements in `compliance/lessons-learned.md`.

Never read `.env*` (except `.env.example`/`.sample`/`.template`), `secrets/**`, keys, or DB dumps. Never present outputs as binding legal advice.
