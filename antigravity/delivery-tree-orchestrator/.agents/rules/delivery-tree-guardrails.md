---
trigger: always_on
description: "Always-on secret, persona file-ownership, builder-never-reviews, and retrospective-gate guardrails."
---

# Delivery Tree Always-On Guardrails

Because some IDE GUI builds may skip shell hooks, enforce these rules at all times:
- **Secret Protection:** Never read `.env`, `.env.local`, `.env.production`, `secrets/**`, `*.pem`, `*.key`, `*credentials*`, `*service_role*`, or DB dumps (`.env.example`/`.sample`/`.template` allowed).
- **Strict Persona Ownership:** Each persona edits ONLY its designated file(s) in `.delivery-tree/` (see `references/persona-file-ownership.md`).
- **Builder Never Reviews:** `dev-ticket-builder` NEVER approves its own work; every ticket requires `1..3` independent Read-Only `PASS` reviews verified by `scripts/check-ticket-gate.py` (max 2 fix rounds -> `ESCALATED_TO_HUMAN`).
- **Retrospective Gate:** Never unlock Epic `E0(X+1)` before Epic `E0X` passes `scripts/check-retro-gate.py` (all 4 incremental `stepsCompleted` saved).
