# Plugin Builder & Process Improver (`plugin-builder` v4.0.0)

Dedicated Google Antigravity & Gemini CLI extension for designing, scaffolding, auditing, testing, and evolving modular multi-agent plugins and curated NotebookLM knowledge packs.

## Quick Commands
- `/plugin-builder help` — inspect `.plugin-builder/state.json` and recommend the exact next step.
- `/plugin-builder self-test` — run all 8 deterministic self-tests (`tests/run-self-tests.py`).
- `/plugin-builder full` — run `preflight` -> `research` -> `interview` -> `research-followup` -> `design` -> `build` -> `audit & test` -> `evolve`.

## Guardrails
1. Never read `.env*` (except `.env.example`/`.env.sample`/`.env.template`), `secrets/**`, private keys, credentials, or DB dumps.
2. Do not enter `design`/`build` before passing the Research Hard Gate (`scripts/verify-plugin-bundle.py --check-workspace .plugin-builder`) unless `--skip-research` is explicitly confirmed.
3. Keep web-research and red-team subagents strictly read-only (`commandExecutionPolicy: off`).
