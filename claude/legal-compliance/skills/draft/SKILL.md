---
name: draft
description: "Generate populated Hebrew privacy/terms/cookies/accessibility legal drafts under compliance/drafts/ with attorney-review disclaimer."
---

# Legal Document Drafts (`/legal-compliance:draft`)

1. Ensure `compliance/privacy-manifest.json`, `compliance/gap-analysis.md`, and `compliance/business-context.yaml` exist (run `/legal-compliance:scan` first if missing).
2. Read `${CLAUDE_PLUGIN_ROOT:-.}/references/legal-draft-templates-he.md` and `regulatory-frameworks.md`.
3. Generate populated Hebrew legal drafts under `compliance/drafts/` with zero `TODO`/`TBD`/brackets and mandatory licensed-attorney review disclaimer.
4. Coordinate accessibility statement placement with `/public-launch-readiness:audit` or `/public-launch-readiness:scan` when UI links are needed.
