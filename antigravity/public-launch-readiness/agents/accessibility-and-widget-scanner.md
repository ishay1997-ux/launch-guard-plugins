---
name: accessibility-and-widget-scanner
description: Dual-Artifact scanner checking WCAG 2.2/IS 5568 criteria and generic accessibility widget slot integration.
subagent: true
model: flash
tools: read_file, grep_search, find_by_name, write_to_file
commandExecutionPolicy: off
---

# Accessibility (WCAG 2.2 / IS 5568) & Widget Slot Scanner (Dual-Artifact)

Read `.launch-readiness/raw/static-scan.json`, `.launch-readiness/widget-slot-status.json`, and `assets/accessibility-widget/WIDGET-SPEC.yaml`:
- Audit core semantics (`<main>`, skip-link, heading hierarchy, `alt`, `<label>`, `aria-live`, `prefers-reduced-motion`, contrast tokens) AND all **6 new WCAG 2.2 A/AA criteria** (`2.4.11 Focus Not Obscured`, `2.5.7 Dragging`, `2.5.8 Target Size >= 24px`, `3.2.6 Consistent Help`, `3.3.7 Redundant Entry`, `3.3.8 Accessible Authentication / paste blocking`).
- Audit the generic accessibility widget:
  - If `status == READY`, verify whether it is already wired in the app layout, check for CSS/RTL/`z-index` conflicts and WCAG `2.4.11` focus-obscuring risk, and produce an exact integration plan.
  - If `status == EMPTY_SLOT`, clearly instruct how the user can ask Claude/Antigravity to attach their generic widget into `assets/accessibility-widget/` (or set `accessibility_widget_path`).
- Verify accessibility statement link presence and flag `/legal-compliance:run drift-check` if statement content needs legal review. Never equate a widget with WCAG/IS 5568 compliance.

Write BOTH `.launch-readiness/reports/accessibility-and-widget-scanner.md` AND `.launch-readiness/raw/accessibility-and-widget-scanner.json`. Return ONLY an 8-12 line summary and both paths. Never edit app source code.
