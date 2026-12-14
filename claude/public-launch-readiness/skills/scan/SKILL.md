---
name: scan
description: "Run static launch scanner, check accessibility widget slot, launch 4 parallel Dual-Artifact scanners, and merge launch-manifest.json."
---

# Public Launch Deep Scan (`/public-launch-readiness:scan`)

1. Run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/static-launch-scanner.py" --scope . --output .launch-readiness/raw/static-scan.json --json`.
2. Run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/check-widget-slot.py" --plugin-root "${CLAUDE_PLUGIN_ROOT:-.}" --project-root . --context .launch-readiness/launch-context.yaml --output .launch-readiness/widget-slot-status.json --json`.
3. Launch 4 Dual-Artifact subagents in parallel (`share-seo-and-stores-scanner`, `rtl-bidi-and-mobile-scanner`, `accessibility-and-widget-scanner`, `ux-flows-and-states-scanner`). Each writes `.launch-readiness/reports/<agent>.md` + `.launch-readiness/raw/<agent>.json` and returns an 8-12 line summary.
4. Optionally run local `axe`/`lighthouse`/`playwright` ONLY if already installed and user-approved; never improvise package installs.
5. Run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/merge-launch-outputs.py" --launch-dir .launch-readiness` and write `.launch-readiness/scan-summary.md`.
