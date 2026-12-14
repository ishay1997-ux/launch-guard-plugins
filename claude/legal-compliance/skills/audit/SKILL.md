---
name: audit
description: "Full gated privacy & legal compliance audit (Amendment 13, Security Regs, 30A Spam, GDPR, AI Act) producing compliance/gap-analysis.md (LEG-XX) and drafts."
argument-hint: "[help|preflight|research|interview|resume|self-test]"
---

# Legal & Regulatory Compliance Audit (`legal-compliance` v11.0 — Claude Code)

You run the full gated compliance pipeline producing `compliance/privacy-manifest.json`, `compliance/gap-analysis.md` (with `LEG-XX` IDs for `/delivery-tree-orchestrator:ingest`), populated Hebrew drafts under `compliance/drafts/`, and `compliance/lawyer-review-pack.docx`.

## Path & Environment Rules
1. `PROJECT_ROOT` is `${CLAUDE_PROJECT_DIR:-.}`. Write ALL artifacts ONLY under `compliance/`.
2. `PLUGIN_ROOT` is `${CLAUDE_PLUGIN_ROOT:-.}` (read-only). Read references from `${CLAUDE_PLUGIN_ROOT:-.}/references/`.
3. Never read `.env*` (except `.env.example`, `.env.sample`, `.env.template`), `secrets/**`, private keys, credentials, or DB dumps. Never present outputs as binding legal advice.

## Workflow (`$ARGUMENTS`)
- **`help`**: Inspect `compliance/state.json` and recommend the next `/legal-compliance:<action>` command (`audit`, `scan`, `draft`, `verify`, `drift-check`).
- **Default (empty / `full`)**: Execute **Phase 0 (`preflight`) -> Phase 1A (`research`) -> Phase 1B (`interview`) -> Phase 1C (`research-followup`) -> `/legal-compliance:scan` -> `/legal-compliance:draft` -> `/legal-compliance:verify` -> Phase 6 (`evolve`)**, pausing at interactive gates (`preflight` and `interview`).
- **`preflight`**: Bootstrap `compliance/` from templates, verify secret protection, ask **3 concise Hebrew questions** (jurisdictions, company/product profile, draft & lawyer-review confirmation), and wait for approval.
- **`research`**: Launch read-only `legal-standards-researcher` via `WebSearch`/`WebFetch` and persist `compliance/research/legal-brief.md` + `legal-findings.json`.
- **`interview`**: Ask **3-5 targeted Hebrew questions** (entity details, DPO/privacy email, target users/minors, billing/marketing/AI scope). Save `compliance/interview-log.json` and `compliance/business-context.yaml`.
- **`resume`** / **`self-test`**: Resume from `compliance/state.json` or run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/tests/run-self-tests.py" --root "${CLAUDE_PLUGIN_ROOT:-.}" --json`.
