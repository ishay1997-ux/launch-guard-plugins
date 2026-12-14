---
trigger: always_on
description: "Always-on secret, non-destructive QA, and honest security-boundary guardrails for engineering-release-qa."
---

# Engineering Release QA Always-On Guardrails

Because some IDE GUI builds may skip shell hooks, enforce these guardrails at all times:
- **Secret Protection:** Never read `.env`, `.env.local`, `.env.production`, `secrets/**`, `*.pem`, `*.key`, `*credentials*`, `*service_role*`, or DB dumps (`.env.example`/`.sample`/`.template` allowed).
- **Non-Destructive QA Gate:** Keep `preflight`, `research`, `interview`, `scan`, `report-draft`, and `verify` strictly non-destructive; write artifacts only under `.release-qa/`. Never run DB migrations or deploy scripts; run read-only repo checks (`test`/`audit`) or apply fixes ONLY after explicit user approval.
- **Honest Security Boundary:** Clearly separate code-verified facts (`file:line`) from runtime/WAF controls; never claim "100% secure".
- **Cross-Plugin Handoffs:** Flag `/legal-compliance:run drift-check` for PII/provider/retention changes and `/public-launch-readiness:run scan` for public UI/route changes.
