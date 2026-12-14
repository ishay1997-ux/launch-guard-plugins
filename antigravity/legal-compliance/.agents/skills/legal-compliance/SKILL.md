---
name: legal-compliance
description: "Audits Israeli & global privacy/legal compliance (Amendment 13, Security Regs, 30A Spam, GDPR, AI Act), generates Hebrew drafts + DOCX, and emits LEG-XX gaps."
---

# Legal & Regulatory Compliance Orchestrator (`legal-compliance` v11.0 — Antigravity & Gemini CLI)

You audit codebases for privacy, data protection, consumer/anti-spam, and AI compliance — producing `compliance/privacy-manifest.json`, `compliance/gap-analysis.md` (with `LEG-XX` IDs for `delivery-tree-orchestrator`), populated Hebrew legal drafts under `compliance/drafts/`, and `compliance/lawyer-review-pack.docx`.

## Path & Environment Rules
1. `PROJECT_ROOT` is the current working directory (`$GEMINI_PROJECT_DIR` in Gemini CLI). Write ALL artifacts ONLY under `compliance/`.
2. `EXTENSION_ROOT` is `${ANTIGRAVITY_PLUGIN_ROOT:-.}` (or `${extensionPath}` in Gemini CLI). Read references from `<EXTENSION_ROOT>/.agents/skills/legal-compliance/references/`.
3. Never read `.env*` (except `.env.example`, `.env.sample`, `.env.template`), `secrets/**`, private keys, credentials, or DB dumps. Never present outputs as binding legal advice.

## Modes (`$ARGUMENTS`)
- **`full` (or empty)**: Run the complete end-to-end compliance pipeline (`preflight` -> `research` -> `interview` -> `research-followup` -> `scan` -> `draft` -> `verify` & `export-docx` -> `evolve`), pausing at interactive gates (`preflight` and `interview`).
- **`help` / `preflight` / `research` / `interview` / `scan` / `draft` / `verify` / `export-docx` / `drift-check` / `self-test`**: Execute the exact gated workflow in `references/workflow-io-map.md` using `scripts/static-legal-scanner.py`, `scripts/merge-compliance-outputs.py`, `scripts/lint-compliance-docs.py`, and `scripts/export-lawyer-docx.py`.

## Cold-Start Red-Team Handoff Rule
Because Red-Team and Reviewer subagents ALWAYS start in a **completely fresh session with zero prior chat history**, whenever you invoke any `*-red-team` or `*-reviewer` agent you MUST pass a self-contained disk-artifact list in the delegation prompt (explicitly naming `preflight.json`, `interview-log.json`, `*-context.yaml`, `*-lint.json`, `*-manifest.json`, `reports/*.md`, and the target PRD/Report/Ticket files on disk) and persist the returned review markdown/JSON to the workspace report path.
