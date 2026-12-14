# Modular Plugin Architecture & Process Evolution Patterns (v4.0)

## 1. Split by Purpose, Never Build an "Everything" Monolith
- Keep distinct domains in separate plugins when their triggers, tool risks, or deliverables differ (e.g., legal/regulatory compliance vs. public launch/accessibility/RTL/PRD vs. engineering/security/release QA).
- Use a flat **hub-and-spoke** delegation layout (one orchestrator coordinating focused subagents) rather than deeply nested subagent chains, so state tracking and merges stay predictable.
- Keep always-on metadata (`description`, workspace rules, `GEMINI.md`) concise so baseline session context cost stays low.
- Use a dedicated workspace folder per plugin (e.g., `.plugin-builder/`, `compliance/`, `compliance/launch/`, `compliance/release/`) so plugins never overwrite one another's state.

## 2. Dual-Artifact Pattern (Rich Markdown + Deterministic JSON)
- **Why JSON alone fails:** Rigid JSON compresses away multi-file flows, edge cases, and negative evidence ("what was checked and ruled out").
- **Why prose alone fails:** Unstructured prose breaks deterministic scripts, counters, linters, and automated gates.
- **Solution:** Local analysis subagents write **both** a thorough narrative `.md` report (`reports/<agent>.md`) and a strict `.json` artifact (`raw/<agent>.json`), returning only an 8-12 line summary to the orchestrator. A deterministic Python (`stdlib`) script merges raw JSON + indexes narrative reports into a single manifest.

## 3. Tiered Security & Tool Boundaries
- **Web / external fetch subagents:** Keep strictly **read-only** (no file-write, edit, or shell tools) so untrusted web text cannot trigger unintended file writes or commands.
- **Independent reviewer / red-team subagents:** Keep strictly **read-only** so they critique outputs rather than silently editing them.
- **Local worker subagents:** Allow scoped writes only to designated workspace artifact paths; block application source edits during audit phases.
- **Defense in depth for secrets:** Combine hook enforcement (blocking `.env*` except `.env.example`/`.env.sample`/`.env.template`, `secrets/**`, `*.pem`, `*.key`, `*credentials*`, `*service_role*`, DB dumps) with always-on rules/policies, because some IDE GUI builds may not fire shell hooks reliably.

## 4. Deterministic Scripts Over LLM Glue
- Put scaffolding, JSON merging, schema/bundle verification, and NotebookLM packaging into zero-dependency Python 3 (`stdlib`) scripts rather than asking an LLM to assemble or verify files by hand.
- Keep automated test suites under `tests/` (never `evals/`, which collides with reserved CLI evaluation commands).

## 5. Multi-Stage Research & Continuous Evolution (`evolve` Loop)
- Enforce a **Research Hard Gate** before `design`/`build`: verify current runtime conventions and domain standards via live web research (`Phase 1A`) and run targeted post-answer follow-up research (`Phase 1C`) whenever user answers introduce unverified tools or rules.
- After every build or real project run, log friction, root cause, and workflow upgrades in `.plugin-builder/lessons-learned.md` so the factory itself improves every version.
