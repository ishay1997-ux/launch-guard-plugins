---
name: verify
description: "Lint compliance outputs, run cold-start legal-red-team review, and export compliance/lawyer-review-pack.docx."
---

# Legal Verification & Lawyer DOCX Pack (`/legal-compliance:verify`)

1. Run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/lint-compliance-docs.py" --gap-analysis compliance/gap-analysis.md --drafts-dir compliance/drafts --output compliance/compliance-lint.json --json`.
2. Launch read-only `legal-red-team` (`opus`, `memory: project`) in a **completely fresh cold-start session** and pass a self-contained disk-artifact list (`compliance/preflight.json`, `compliance/interview-log.json`, `compliance/business-context.yaml`, `compliance/compliance-lint.json`, `compliance/privacy-manifest.json`, `compliance/reports/*.md`, `compliance/gap-analysis.md`, `compliance/drafts/*.md`). Persist the verdict to `compliance/red-team-report.md`.
3. Export `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/export-lawyer-docx.py" --compliance-dir compliance --output compliance/lawyer-review-pack.docx --json`.
