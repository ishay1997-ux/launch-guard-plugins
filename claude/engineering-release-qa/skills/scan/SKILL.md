---
name: scan
description: "Run static-release-scanner.py + 4 parallel Dual-Artifact QA scanners and merge .release-qa/release-manifest.json."
---

# Engineering Release QA Scan (`/engineering-release-qa:scan`)

1. Run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/static-release-scanner.py" --scope . --output .release-qa/raw/static-scan.json --json`.
2. Launch 4 Dual-Artifact subagents in parallel (`architecture-and-quality-scanner`, `test-coverage-scanner`, `appsec-and-data-scanner`, `performance-and-ops-scanner`). Each writes `.release-qa/reports/<agent>.md` + `.release-qa/raw/<agent>.json` and returns an 8-12 line summary.
3. Run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/merge-release-outputs.py" --qa-dir .release-qa` and write `.release-qa/scan-summary.md`.
