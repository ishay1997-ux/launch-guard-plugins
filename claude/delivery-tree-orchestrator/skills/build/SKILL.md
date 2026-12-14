---
name: build
description: "Implement a single atomic delivery ticket <E0X-TYY> via dev-ticket-builder within strict allowed_files boundaries."
argument-hint: "<E0X-TYY>"
disable-model-invocation: true
---

# Atomic Ticket Execution (`/delivery-tree-orchestrator:build`)

Execute ONLY after user approval of the planned ticket tree:
1. Confirm all `depends_on` tickets for `$ARGUMENTS` are `DONE`.
2. Delegate to `dev-ticket-builder` reading ONLY the ticket's `Scoped Reading List` and writing ONLY within `allowed_files` + `reviews/<ticket>-handoff.md/.json`.
3. Proceed to `/delivery-tree-orchestrator:review $ARGUMENTS` ("Builder Never Reviews").
