---
name: attach-widget
description: "Attach or replace generic accessibility widget files in assets/accessibility-widget/, update WIDGET-SPEC.yaml, and verify slot detection."
argument-hint: "<path-to-widget>"
disable-model-invocation: true
---

# Attach Generic Accessibility Widget (`/public-launch-readiness:attach-widget`)

1. Inspect the source widget files at `$ARGUMENTS` (verify framework, generic copy, props, and runtime dependencies).
2. Copy the widget files into `${CLAUDE_PLUGIN_ROOT:-.}/assets/accessibility-widget/` (LF line endings, preserving `WIDGET-SPEC.yaml` and `INTEGRATION.md`).
3. Update `${CLAUDE_PLUGIN_ROOT:-.}/assets/accessibility-widget/WIDGET-SPEC.yaml` (`slot_status: "ready"`, `widget_name`, `framework`, `entry_files`, `peer_dependencies`, `required_props`, and `limitations`).
4. Run `python3 "${CLAUDE_PLUGIN_ROOT:-.}/scripts/check-widget-slot.py" --plugin-root "${CLAUDE_PLUGIN_ROOT:-.}" --json` and `python3 "${CLAUDE_PLUGIN_ROOT:-.}/tests/run-self-tests.py" --root "${CLAUDE_PLUGIN_ROOT:-.}" --json` to verify `"status": "READY"`.
