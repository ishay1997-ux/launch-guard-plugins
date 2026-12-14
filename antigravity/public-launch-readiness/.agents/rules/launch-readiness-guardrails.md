---
trigger: always_on
description: "Always-on secret, non-destructive scan, and widget-compliance guardrails for public-launch-readiness."
---

# Public Launch Readiness Always-On Guardrails

Because some IDE GUI builds may skip shell hooks, enforce these guardrails at all times:
- **Secret Protection:** Never read `.env`, `.env.local`, `.env.production`, `secrets/**`, `*.pem`, `*.key`, `*credentials*`, `*service_role*`, or SQL/DB dumps (`.env.example`/`.sample`/`.template` allowed).
- **Read-Before-Edit Gate:** Keep `preflight`, `research`, `interview`, `scan`, `prd-draft`, and `verify` strictly non-destructive to application source code; write artifacts only under `.launch-readiness/`. Inject the generic accessibility widget or apply UI fixes ONLY in `apply` after explicit user approval.
- **Honest Accessibility Boundary:** Never claim full WCAG 2.2 or IS 5568 compliance from static code review or widget injection alone.
- **Legal Handoff:** Flag `/legal-compliance:run drift-check` whenever registration, cookies/analytics, or accessibility statement text changes.
