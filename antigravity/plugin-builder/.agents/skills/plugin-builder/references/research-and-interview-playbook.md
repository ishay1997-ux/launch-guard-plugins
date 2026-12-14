# Multi-Stage Research & Adaptive Interview Playbook

## Hard Gate Rule
Do NOT enter `design` or `build` unless `.plugin-builder/research-brief.md` and `.plugin-builder/research-findings.json` exist and contain verified source URLs + retrieval dates (unless the user explicitly passed `--skip-research`, which must be logged in `.plugin-builder/state.json`).

## 4 Research Modes (`plugin-platform-researcher` — Strictly Read-Only)
1. **`platform` (Phase 1A):** Verify live official documentation for manifests, skill/rule paths, subagent frontmatter fields, tool names, hook event names, and blocking exit codes/JSON formats.
2. **`domain` (Phase 1A):** Verify domain standards, checklists, compliance/technical constraints, and common anti-patterns.
3. **`ecosystem` (Phase 1A):** Verify CLI/IDE gotchas, Windows vs. POSIX path quirks (`\` vs `/`), and known runtime limitations (e.g., GUI hook reliability).
4. **`followup` (Phase 1C — Post-Answer):** Triggered automatically **after** the user answers Phase 1B interview questions whenever an answer introduces a specific tool, standard, framework, hook constraint, or edge case not yet covered in `research-findings.json`. If all answers confirm already-researched defaults, record `status: "not_needed"` and proceed to `design`.

## Adaptive Interview Rules (Phase 1B — 3 to 5 Questions Max per Round)
- Never dump a giant checklist; ask **3-5 high-leverage architectural questions** in Hebrew grounded in Phase 0 + Phase 1A findings.
- Always provide a concrete **recommended default** for each question so the user can reply fast ("מאשר ברירת מחדל") or override selectively.
- Cover the 4 key levers:
  1. Persistent memory & workspace path (`.plugin-builder/` vs. custom folder).
  2. Enforcement mechanism (hooks, exit codes, parallel rules/policies).
  3. Deterministic scripts needed (scaffolding, merging, linting, packaging).
  4. Hard gates & strict out-of-scope handoffs.

## Research Security Guardrails
- Never include internal repo paths, proprietary code, customer data, or secrets in web search queries.
- Record URL + date for every factual claim; flag unverified items explicitly instead of guessing.
