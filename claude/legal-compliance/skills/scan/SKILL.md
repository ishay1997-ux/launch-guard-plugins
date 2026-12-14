---
name: scan
description: "Run static legal scanner + 4 parallel Dual-Artifact legal/privacy scanners and emit compliance/gap-analysis.md with LEG-XX IDs."
---

# Legal & Privacy Deep Scan (`/legal-compliance:scan`)

1. Read `${CLAUDE_PLUGIN_ROOT:-.}/references/regulatory-frameworks.md` and `workflow-io-map.md`.
2. Run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/static-legal-scanner.py" --scope . --output compliance/raw/static-scan.json --json`.
3. Launch 4 Dual-Artifact subagents in parallel (`pii-and-dataflow-scanner`, `processors-and-ai-scanner`, `consent-and-commerce-scanner`, `security-regulations-scanner`). Each writes `compliance/reports/<agent>.md` and `compliance/raw/<agent>.json`.
4. Run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/merge-compliance-outputs.py" --compliance-dir compliance` and write `compliance/gap-analysis.md` with numbered `LEG-01`..`LEG-NN` IDs.
5. Never read `.env*` (except `.env.example`/`.sample`/`.template`), `secrets/**`, keys, or DB dumps.
