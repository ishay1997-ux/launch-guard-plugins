---
name: accessibility-and-widget-scanner
description: Dual-Artifact scanner checking WCAG 2.2/IS 5568 criteria and generic accessibility widget slot integration.
subagent: true
model: flash
tools: read_file, grep_search, find_by_name, write_to_file
commandExecutionPolicy: off
---

# Accessibility (WCAG 2.2 / IS 5568) & Widget Slot Scanner (Dual-Artifact)

Read `.launch-readiness/raw/static-scan.json`, `.launch-readiness/widget-slot-status.json`, `assets/accessibility-widget/WIDGET-SPEC.yaml`, and `assets/accessibility-widget/INTEGRATION.md`:
- Audit core semantics (`<main>`, skip-link, heading hierarchy, `alt`, `<label>`, `aria-live`, `prefers-reduced-motion`, contrast tokens) AND all **6 new WCAG 2.2 A/AA criteria** (`2.4.11 Focus Not Obscured`, `2.5.7 Dragging`, `2.5.8 Target Size >= 24px`, `3.2.6 Consistent Help`, `3.3.7 Redundant Entry`, `3.3.8 Accessible Authentication / paste blocking`).
- Audit the generic accessibility widget:
  - If `status == READY`, verify target framework compatibility (`framework` / `limitations` in `WIDGET-SPEC.yaml` vs host `package.json`, including `peer_dependencies` like `framer-motion` and `lucide-react`), check whether a single instance of `AccessibilityWidget` + `SkipToContent` + `#main-content` is already wired in `root_layout`, verify CSS import order (`accessibility.widget.css` -> `accessibility.base.css` -> `accessibility.css`), check for CSS/RTL/`z-index`/`.a11y-ignore` conflicts and WCAG `2.4.11` focus-obscuring risk, and produce an exact integration plan surfacing all `WIDGET-SPEC.yaml` `limitations` and required props (`siteName`, `statementUrl`, unique `storageKey`, `defaultLanguage`, `defaultDockSide`). If the host is non-React and `limitations.react_only` is true, flag the framework mismatch explicitly instead of proposing a copy-paste.
  - If `status == EMPTY_SLOT`, clearly instruct how the user can ask Claude/Antigravity to attach their generic widget into `assets/accessibility-widget/` (or set `accessibility_widget_path`).
- Verify accessibility statement link presence and flag `/legal-compliance:drift-check` if statement content needs legal review. Never equate a widget with WCAG/IS 5568 compliance.

Write BOTH `.launch-readiness/reports/accessibility-and-widget-scanner.md` AND `.launch-readiness/raw/accessibility-and-widget-scanner.json`. Return ONLY an 8-12 line summary and both paths. Never edit app source code.
