# Strict Persona File-Ownership Matrix (BMad v7 Inspired — `delivery-tree-orchestrator` v1.0)

Every artifact in `.delivery-tree/` has **exactly ONE persona owner** to prevent context drift, scope creep, and self-approval.

| Persona Agent | Role | Exclusive Write Ownership | Strictly Forbidden From Editing |
| :--- | :--- | :--- | :--- |
| **`pm-prd-owner`** | Product Manager | `.delivery-tree/00-master-prd.md`, `.delivery-tree/traceability.json` | `epic-spec.md`, tickets, app source code, retrospectives |
| **`architect-spec-owner`** | System Architect | `.delivery-tree/epics/E0X-.../epic-spec.md`, `epic-gate-checklist.md` | `00-master-prd.md`, tickets, app source code, retrospectives |
| **`po-ticket-slicer`** | Product Owner / SM | `.delivery-tree/epics/E0X-.../tickets/E0X-TYY.md`, `E0X-TYY.json`, `.delivery-tree/dependency-graph.json` | `00-master-prd.md`, `epic-spec.md`, app source code, reviews |
| **`dev-ticket-builder`** | Developer (Builder) | ONLY files listed in the ticket's `allowed_files` + `tickets/reviews/E0X-TYY-handoff.md` | `00-master-prd.md`, `epic-spec.md`, other tickets' files, `review-*.md`, `retrospective.md` |
| **`code-and-spec-reviewer`** | Reviewer 1 (Read-Only) | **NONE** (returns review to orchestrator to save as `review-1.md/.json`) | ALL files (Zero Write/Edit/Bash) |
| **`security-and-data-reviewer`** | Reviewer 2 (Read-Only) | **NONE** (returns review to orchestrator to save as `review-2.md/.json`) | ALL files (Zero Write/Edit/Bash) |
| **`ux-compliance-reviewer`** | Reviewer 2/3 (Read-Only) | **NONE** (returns review to orchestrator to save as `review-2/3.md/.json`) | ALL files (Zero Write/Edit/Bash) |
| **`adversarial-red-team`** | Reviewer 3 / Blind Hunter (Read-Only) | **NONE** (returns review to orchestrator to save as `review-3.md/.json`) | ALL files (Zero Write/Edit/Bash) |
| **`retrospective-facilitator`** | Retrospective Owner | `.delivery-tree/epics/E0X-.../retrospective.md`, `retrospective.json`, `.delivery-tree/lessons-learned.md` | `00-master-prd.md`, `epic-spec.md`, app source code, review verdicts |
| **`delivery-standards-researcher`** | Web Researcher (Read-Only) | **NONE** (returns brief+JSON to orchestrator) | ALL files (Zero Write/Edit/Bash) |

## Core BMad v7 Lessons Baked Into This Architecture
1. **Verbatim ID Threading (Zero Wrapper IDs):** Carry original IDs (`LEG-*`, `REQ-PUB-*`, `REL-QA-*`, `CAP-*`, `E0X-REQ-*`) verbatim from Master PRD -> Epic Spec -> Ticket -> Review -> Retrospective so deterministic tracing never breaks.
2. **EARS Requirement Clarity:** Write verifiable criteria ("When <trigger>, the system shall <observable behavior>") and lint deterministically via `scripts/spec-lint.py`.
3. **Builder Never Reviews (`1..3` Fresh-Context Read-Only Reviewers):** Reviewers run in isolated contexts with zero Write/Edit/Bash tools and never see the builder's internal reasoning—only the Ticket, Epic Spec, Handoff, and diff.
4. **No Artificial Minimum Issue Quota (BMad Issue #1332 Fix):** Reviewers report `0..N` genuine evidence-backed findings (`file:line`), never invented nitpicks to hit an arbitrary quota. Log explicit triage verdicts (`FIXED`/`DEFERRED`/`REJECTED`) and cap fix loops at **2 rounds** before `ESCALATED_TO_HUMAN`.
5. **Step-Based Incremental Retrospective ("Direct-to-Final", BMad Issue #1287):** Save `retrospective.md` incrementally after each step with `stepsCompleted` frontmatter so interrupted retrospectives resume cleanly, and enforce `scripts/check-retro-gate.py` before opening the next epic.
