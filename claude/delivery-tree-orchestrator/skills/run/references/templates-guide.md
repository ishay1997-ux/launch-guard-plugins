# Standardized Templates: Master PRD, Epic Spec, Ticket & Incremental Retrospective

## 1. Master PRD (`00-master-prd.md`) — Owned by `pm-prd-owner`
- Executive Release Goal & Exit Criteria
- Capabilities Matrix (`CAP-1`..`CAP-N`) & Verbatim Source Traceability (`LEG-*`, `REQ-PUB-*`, `REL-QA-*`)
- Vertical Epics (`E01`..`E0N`) with strict `IN/OUT of Scope`
- Global Invariants (stack, Hebrew RTL, secret protection, Git branch/worktree discipline)

## 2. Epic Spec (`epics/E0X-<slug>/epic-spec.md`) — Owned by `architect-spec-owner`
- Epic Goal & Verbatim Source IDs Covered
- Solution Design & Approved Dependencies (no ad-hoc package installs)
- Shared Contracts (API shapes, Zod/TS schemas, DB tables & RLS policies, `Expand-Contract` migration notes, `.env.example` additions, RTL/design tokens)
- Concurrency Hotspots (`serialized_db` / `serialized_shared` vs `parallel_safe`)
- Curated Reference Reading Map (exact paths only)

## 3. Atomic Ticket (`E0X-TYY-<slug>.md` + `E0X-TYY.json`) — Owned by `po-ticket-slicer`
1. **Objective & Source IDs:** 3-5 lines + verbatim IDs (`REL-QA-01`, `REQ-PUB-02`, etc.)
2. **Scoped Reading List (Read-Only):** 3-6 exact files the builder must read
3. **File Ownership:** Exact `allowed_files` and `readonly_files` (zero unrequested refactoring)
4. **Implementation Plan:** Concrete steps aligned with `epic-spec.md`
5. **EARS Acceptance Criteria (`AC-1..N`) & Mandatory Tests:** Binary pass/fail criteria + `verify_cmd`
6. **Review Handoff Contract:** Required `handoff.md` format + assigned `1..3` Read-Only reviewers

## 4. Incremental Step-Based Retrospective (`epics/E0X-<slug>/retrospective.md`) — Owned by `retrospective-facilitator`
Use YAML frontmatter tracking incremental persistence (**Direct-to-Final** — save after EVERY step!):
```yaml
---
epic_id: E01
date: "2026-12-13"
epic_verdict: ACCEPTED # ACCEPTED | ACCEPTED_WITH_FOLLOWUPS | REOPEN_REQUIRED
stepsCompleted:
  - step-1-discovery-and-trace
  - step-2-review-triage
  - step-3-verification-and-verdict
  - step-4-next-epic-actions
---
```
- **Step 1 (`step-1-discovery-and-trace`):** Verify every ticket status and 100% verbatim ID coverage from PRD -> Spec -> Tickets -> Handoffs.
- **Step 2 (`step-2-review-triage`):** Analyze all `reviews/*-review-*.md`: recurring failure patterns, fix-round counts, any `ESCALATED_TO_HUMAN` items, and spec ambiguities exposed during build.
- **Step 3 (`step-3-verification-and-verdict`):** Check verification gaps (`epic-gate-checklist.md` on `main`, cross-plugin handoffs to `legal-compliance` / `public-launch-readiness` / `engineering-release-qa`), and issue the **Epic Acceptance Verdict** (`ACCEPTED` / `ACCEPTED_WITH_FOLLOWUPS` / `REOPEN_REQUIRED`).
- **Step 4 (`step-4-next-epic-actions`):** List concrete adjustments for Epic `E0(X+1)` (spec clarifications, new shared contracts, updated `allowed_files` rules, or test patterns) and append reusable lessons to `.delivery-tree/lessons-learned.md`.
