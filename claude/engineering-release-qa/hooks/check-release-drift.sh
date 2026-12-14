#!/usr/bin/env bash
set -euo pipefail
RAW="$(cat || true)"
[ -z "$RAW" ] && exit 0
PATH_VAL="$(printf '%s' "$RAW" | python3 -c '
import sys, json
try:
    d = json.load(sys.stdin)
    ti = d.get("tool_input", d) if isinstance(d, dict) else {}
    for k in ("file_path", "path", "TargetFile", "target_file", "AbsolutePath"):
        if isinstance(ti, dict) and ti.get(k):
            print(ti[k]); break
except Exception:
    print("")
' 2>/dev/null || true)"
[ -z "$PATH_VAL" ] && exit 0
NORM="$(printf '%s' "$PATH_VAL" | sed -E 's#\\\\#/#g; s#\\#/#g')"
printf '%s' "$NORM" | grep -qiE '(^|/)(\.release-qa|\.launch-readiness|\.plugin-builder|compliance|node_modules|\.git|dist|build)/' && exit 0
if printf '%s' "$NORM" | grep -qiE '(migration|schema|middleware|auth|security|ratelimit|rate[-_]?limit|turnstile|captcha|webhook|api/|server/|supabase/|\.env\.example|package\.json|Dockerfile|vercel\.json|next\.config)'; then
  printf '[RELEASE QA DRIFT] Modified backend/security/migration/ops path: %s — run scan & verify before release.\n' "$NORM" >&2
fi
