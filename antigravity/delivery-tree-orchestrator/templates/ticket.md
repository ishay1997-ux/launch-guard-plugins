# Ticket `E01-T01`: <Short Action Title>

## 1. Objective & Verbatim Source IDs
* **Goal:** <3-5 lines explaining the user/system outcome>
* **Verbatim Source IDs:** `REL-QA-01`, `REQ-PUB-01`

## 2. Scoped Reading List (Read-Only)
1. `.delivery-tree/epics/E01-<slug>/epic-spec.md`
2. `src/...`

## 3. File Ownership (`allowed_files` / `readonly_files`)
* **Allowed to Create/Modify:** `src/...`, `tests/...`
* **Forbidden:** Do NOT refactor unrelated files or edit `00-master-prd.md` / `epic-spec.md` / other tickets.

## 4. Implementation Plan
1. Follow shared contracts in `epic-spec.md`.
2. Implement changes and negative/edge-case tests.

## 5. EARS Acceptance Criteria & Verification (`verify_cmd`)
* **AC-1:** When `<trigger>`, the system shall `<observable measurable result>`.
* **AC-2:** When `<invalid input / failure>`, the system shall `<safe error handling>`.
* **`verify_cmd`:** `<exact command>`

## 6. Review Handoff Contract ("Builder Never Reviews")
* Write `.delivery-tree/epics/E01-<slug>/tickets/reviews/E01-T01-handoff.md` + `E01-T01-handoff.json`.
* Route to assigned Read-Only reviewers (`1..3` from `E01-T01.json`). Max 2 fix rounds before `ESCALATED_TO_HUMAN`.
