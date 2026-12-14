# Public Launch Readiness Kit (`public-launch-readiness` v2.0.0)

Focused Google Antigravity & Gemini CLI kit for public release readiness: WCAG 2.2/IS 5568 & generic accessibility widget slot (`assets/accessibility-widget/`), Hebrew RTL/BiDi & mobile layout, Open Graph/WhatsApp/SEO/stores, persona-locked UX flows, and `.launch-readiness/public-launch-prd.md`.

## Quick Commands
- `/public-launch-readiness help` — inspect `.launch-readiness/state.json` and next step.
- `/public-launch-readiness self-test` — run all 8 deterministic self-tests (`tests/run-self-tests.py`).
- `/public-launch-readiness full` — run `preflight` -> `research` -> `interview` -> `scan` -> `prd-draft` -> `verify` -> optional approved `apply` -> `evolve`.

## Guardrails
1. Never read `.env*` (except `.env.example`, `.env.sample`, `.env.template`), `secrets/**`, private keys, credentials, or live DB dumps.
2. Never edit app source code before explicit user approval of `.launch-readiness/public-launch-prd.md`.
3. Never equate static code checks or adding an accessibility widget with full WCAG 2.2 / IS 5568 compliance.
