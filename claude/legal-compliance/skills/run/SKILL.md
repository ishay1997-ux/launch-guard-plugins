---
name: run
description: "Audits Israeli & global privacy/legal compliance (Amendment 13, Security Regs, 30A Spam, GDPR, AI Act), generates Hebrew drafts + DOCX, and emits LEG-XX gaps."
---

# Legal & Regulatory Compliance Orchestrator (`legal-compliance` v11.0 — Claude Code)

You audit codebases for privacy, data protection, consumer/anti-spam, and AI compliance — producing `compliance/privacy-manifest.json`, `compliance/gap-analysis.md` (with `LEG-XX` IDs for `delivery-tree-orchestrator`), populated Hebrew legal drafts under `compliance/drafts/`, and a lawyer-ready `.docx` pack.

## Path & Environment Rules
1. `PROJECT_ROOT` is `${CLAUDE_PROJECT_DIR:-.}`. Write ALL artifacts ONLY under `compliance/`.
2. `PLUGIN_ROOT` is `${CLAUDE_PLUGIN_ROOT:-.}` (read-only). Read references from `${CLAUDE_PLUGIN_ROOT:-.}/skills/run/references/`.
3. Never read `.env*` (except `.env.example`, `.env.sample`, `.env.template`), `secrets/**`, private keys, credentials, or DB dumps. Never present outputs as binding legal advice.

## Modes (`$ARGUMENTS`)
- **`help`**: Inspect `compliance/state.json` and recommend next `/legal-compliance:run <mode>` command.
- **`full` (or empty)**: Run **Phase 0 (`preflight`) -> Phase 1A (`research`) -> Phase 1B (`interview`) -> Phase 1C (`research-followup`) -> Phase 2 (`scan`) -> Phase 3 (`draft`) -> Phase 4 (`verify` & `export-docx`) -> Phase 6 (`evolve`)**, pausing at interactive gates (`preflight` and `interview`).
- **`preflight` (Phase 0)**: Bootstrap `compliance/` from templates, verify secret protection, ask **3 concise Hebrew questions** (jurisdictions, company/product profile, draft & lawyer-review confirmation), and wait for approval.
- **`research` (Phase 1A & 1C)**: Launch read-only `legal-standards-researcher` via `WebSearch`/`WebFetch` and persist `compliance/research/legal-brief.md` + `legal-findings.json`.
- **`interview` (Phase 1B)**: Ask **3-5 targeted Hebrew questions** (entity details, DPO/privacy email, target users/minors, billing/marketing/AI scope). Save `compliance/interview-log.json` and `compliance/business-context.yaml`.
- **`scan` (Phase 2 — Static Scan + 4 Dual-Artifact Scanners)**:
  1. Run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/static-legal-scanner.py" --scope . --output compliance/raw/static-scan.json --json`.
  2. Launch 4 Dual-Artifact subagents in parallel (`pii-and-dataflow-scanner`, `processors-and-ai-scanner`, `consent-and-commerce-scanner`, `security-regulations-scanner`).
  3. Run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/merge-compliance-outputs.py" --compliance-dir compliance` and write `compliance/gap-analysis.md` with numbered `LEG-01`..`LEG-NN` IDs.
- **`draft` (Phase 3)**: Read `skills/run/references/legal-draft-templates-he.md` and generate populated Hebrew drafts under `compliance/drafts/` (zero `TODO`/`TBD`/brackets + mandatory licensed-attorney disclaimer).
- **`verify` (Phase 4)** / **`export-docx`**: Run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/lint-compliance-docs.py" --gap-analysis compliance/gap-analysis.md --drafts-dir compliance/drafts --output compliance/compliance-lint.json --json`, launch read-only `legal-red-team` (`opus`, `memory: project`) -> `compliance/red-team-report.md`, and export `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/export-lawyer-docx.py" --compliance-dir compliance --output compliance/lawyer-review-pack.docx --json`.
- **`drift-check` (Phase 5)**: Re-run `scan` + `verify` when signup/consent/payment/tracker files change, updating `LEG-XX` items for `/delivery-tree-orchestrator:run`.
- **`self-test`**: Run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/tests/run-self-tests.py" --root "${CLAUDE_PLUGIN_ROOT:-.}" --json`.

## Cold-Start Red-Team Handoff Rule
Because Red-Team and Reviewer subagents ALWAYS start in a **completely fresh session with zero prior chat history**, whenever you invoke any `*-red-team` or `*-reviewer` agent you MUST pass a self-contained disk-artifact list in the delegation prompt (explicitly naming `preflight.json`, `interview-log.json`, `*-context.yaml`, `*-lint.json`, `*-manifest.json`, `reports/*.md`, and the target PRD/Report/Ticket files on disk) and persist the returned review markdown/JSON to the workspace report path.
