---
trigger: always_on
description: "Always-on secret, workspace, and research-gate guardrails for plugin-builder in Antigravity IDE and Gemini CLI."
---

# Plugin Builder Always-On Guardrails

Because some IDE GUI builds may not invoke shell hooks reliably, enforce these rules at all times:
- **Secret Protection:** Never read `.env`, `.env.local`, `.env.production`, `secrets/**`, `*.pem`, `*.key`, `*credentials*`, `*service_role*`, or SQL/DB dumps. Reading `.env.example`, `.env.sample`, or `.env.template` is allowed.
- **Workspace Isolation:** Store all builder working artifacts under `.plugin-builder/` (never under `compliance/`).
- **Research Hard Gate:** Require `.plugin-builder/research-brief.md` + `research-findings.json` (with source URLs and dates) before `design`/`build`, unless the user explicitly invokes `--skip-research`.
- **Read-Only External & Reviewer Agents:** Never grant write/edit/shell permissions to web-research or red-team agents.
