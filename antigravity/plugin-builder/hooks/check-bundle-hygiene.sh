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
if printf '%s' "$NORM" | grep -qiE '(SKILL\.md|plugin\.json|gemini-extension\.json|hooks\.json|(^|/)agents/.*\.md$)'; then
  printf '[PLUGIN-BUILDER HYGIENE] Modified plugin definition file: %s — run verify-plugin-bundle.py before packaging.\n' "$NORM" >&2
fi
