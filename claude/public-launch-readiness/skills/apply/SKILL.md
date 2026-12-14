---
name: apply
description: "Embed the bundled AccessibilityWidget into a React host and apply approved P0/P1 launch fixes, then re-run scan + verify."
disable-model-invocation: true
---

# Approved Apply & Widget Integration (`/public-launch-readiness:apply`)

Execute ONLY after explicit user approval of `.launch-readiness/public-launch-prd.md`:
1. Read `${CLAUDE_PLUGIN_ROOT:-.}/assets/accessibility-widget/WIDGET-SPEC.yaml` and `INTEGRATION.md`. Verify the host is a React app (`limitations.react_only`) and check `peer_dependencies` (`framer-motion`, `lucide-react`) in the host `package.json` (ask before installing missing packages).
2. Copy widget source files from `${CLAUDE_PLUGIN_ROOT:-.}/assets/accessibility-widget/` (excluding `WIDGET-SPEC.yaml`, `INTEGRATION.md`, `README.md`) into the host's `src/components/accessibility/` (or wire from `accessibility_widget_path`), preserving CSS import order (`accessibility.widget.css` -> `accessibility.base.css` -> `accessibility.css`) and `'use client'` boundaries for Next.js.
3. Mount a single `<AccessibilityWidget>` instance with per-product `storageKey`, real `siteName`, reviewed `statementUrl`, `defaultLanguage`, and `defaultDockSide`, plus `<SkipToContent>` targeting `<main id="main-content" tabIndex={-1}>`. Surface all `WIDGET-SPEC.yaml` `limitations` in the report/PRD.
4. Apply approved `P0`/`P1` fixes, run host typecheck/build, and re-run `/public-launch-readiness:scan` + `/public-launch-readiness:verify` until zero `P0` blockers remain.
