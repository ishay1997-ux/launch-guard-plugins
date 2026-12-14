---
trigger: always_on
description: "Always-on secret protection and non-binding-legal-draft guardrails for legal-compliance."
---

# Legal Compliance Always-On Guardrails

- Never read `.env`, `.env.local`, `.env.production`, `secrets/**`, `*.pem`, `*.key`, `*credentials*`, `*service_role*`, or DB dumps (`.env.example`/`.sample`/`.template` allowed).
- Write compliance artifacts ONLY under `compliance/`.
- Never present any report or draft as binding legal advice; always require licensed Israeli attorney sign-off.
