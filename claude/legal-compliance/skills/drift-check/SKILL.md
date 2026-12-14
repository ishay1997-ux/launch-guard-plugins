---
name: drift-check
description: "Re-scan and re-verify compliance after signup, consent, payment, cookie, or analytics changes, updating LEG-XX items."
---

# Legal Compliance Drift Check (`/legal-compliance:drift-check`)

1. Run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/static-legal-scanner.py" --scope . --output compliance/raw/static-scan.json --json`.
2. Re-run impacted Dual-Artifact scanners (`pii-and-dataflow-scanner`, `processors-and-ai-scanner`, `consent-and-commerce-scanner`, `security-regulations-scanner`) and `merge-compliance-outputs.py`.
3. Update `compliance/gap-analysis.md` (`LEG-XX` IDs) and run `/legal-compliance:verify`, then hand off updated `LEG-XX` gaps to `/delivery-tree-orchestrator:ingest`.
