---
name: audit
description: "Verify a plugin bundle with verify-plugin-bundle.py, cold-start plugin-scope-auditor + plugin-red-team, self-tests, and claude plugin validate."
argument-hint: "<bundle-dir>"
---

# Plugin Bundle Audit & Verification (`/plugin-builder:audit`)

1. Run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/verify-plugin-bundle.py" --target "${ARGUMENTS:-.}" --json`.
2. Launch read-only `plugin-scope-auditor` and `plugin-red-team` (`memory: project`) in **completely fresh cold-start sessions**, passing a self-contained disk-artifact list (`preflight.json`, `research-brief.md`, `research-findings.json`, `interview-log.json`, `design-spec.md`, target bundle files).
3. Run the target plugin's `tests/run-self-tests.py` and `claude plugin validate "${ARGUMENTS:-.}"` when Claude CLI is available. Fix all blocking findings before release.
