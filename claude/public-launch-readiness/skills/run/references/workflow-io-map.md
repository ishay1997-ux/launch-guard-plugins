# Workflow Stages, Inputs, Outputs & Loops (`public-launch-readiness` v2.0)

| Phase | Mode | Inputs | Actors / Scripts | Outputs (`.launch-readiness/`) | Exit Gate |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **0. Preflight** | `preflight` | `PROJECT_ROOT`, optional `assets/accessibility-widget/` | Orchestrator + `scripts/check-widget-slot.py` | `state.json`, `launch-context.yaml`, `preflight.json`, `widget-slot-status.json` | Secret guardrails active + 3 Hebrew answers confirmed |
| **1A. Initial Research** | `research` | `preflight.json`, target channels/languages | `launch-standards-researcher` (Read-Only) | `research/standards-brief.md`, `research/standards-findings.json` | Verified URLs + dates stored (or explicit `--skip-research`) |
| **1B. Interview** | `interview` | `preflight.json`, `standards-findings.json`, `widget-slot-status.json` | Orchestrator (3-5 Hebrew questions) | `interview-log.json`, updated `launch-context.yaml` | Persona, share channel, widget strategy & priorities locked |
| **1C. Follow-up Research** | `research-followup` | `interview-log.json` | `launch-standards-researcher` (Read-Only, `followup` mode) | Updated `standards-brief.md` + `standards-findings.json` (or `not_needed`) | No unverified frameworks/constraints remaining |
| **2. Deep Scan** | `scan` | Source tree (`SCOPE_ROOT`), `launch-context.yaml`, widget slot | `scripts/static-launch-scanner.py` + 4 Dual-Artifact scanners + `scripts/merge-launch-outputs.py` | `raw/static-scan.json`, `reports/<scanner>.md`, `raw/<scanner>.json`, `launch-manifest.json`, `scan-summary.md` | All 4 scanners produced MD+JSON + deterministic merge succeeded |
| **3. PRD Synthesis** | `prd-draft` | `launch-manifest.json`, `reports/*.md`, `prd-template-he.md` | Orchestrator | `public-launch-prd.md` (`REQ-PUB-XX`, `P0/P1/P2`, Acceptance Criteria, manual checklist, `/legal-compliance` handoffs) | Structured PRD ready for verification |
| **4. Verify & Red-Team** | `verify` | `public-launch-prd.md`, `launch-manifest.json`, `reports/*.md` | `scripts/lint-launch-prd.py` + `launch-red-team` (Read-Only) | `prd-lint.json`, `launch-red-team-report.md`, verdict in `state.json` | Linter `PASS` + Red-Team `Pass` or `Conditional Pass` |
| **5. Approved Apply & Loop** | `apply` | User-approved `public-launch-prd.md` + optional `assets/accessibility-widget/` | Orchestrator (only after explicit user approval) + fix-verify loop | Implemented `REQ-PUB-*` fixes / wired widget + updated scan & verify reports | Zero open `P0` blockers + 30-second dogfood drill checklist |
| **6. Evolve** | `evolve` | Run artifacts & friction observed | Orchestrator | `lessons-learned.md` | Process improvements logged for next release |

## Fix-Verify & Drift Loops
1. **Pre-Launch Fix-Verify Loop (`apply` -> `scan` -> `verify`):** After applying approved `P0`/`P1` fixes or wiring the accessibility widget, re-run `static-launch-scanner.py`, `merge-launch-outputs.py`, `lint-launch-prd.py`, and `launch-red-team` until verdict is `Pass` or `Conditional Pass` (zero `P0` blockers).
2. **Ongoing Drift Loop:** When UI/share/RTL/accessibility files change later, `PostToolUse` (`check-launch-drift.sh`) alerts to re-run `scan` + `verify`, and if consent/cookies/accessibility statement text changed, flags `/legal-compliance:run drift-check`.
