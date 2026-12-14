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
printf '%s' "$NORM" | grep -qiE '(^|/)(\.launch-readiness|compliance|\.plugin-builder|node_modules|\.git|dist|build)/' && exit 0
if printf '%s' "$NORM" | grep -qiE '(index\.html|robots\.txt|sitemap\.xml|manifest\.json|opengraph|og[-_]|a11y|accessib|widget|rtl|bidi|header|footer|share|route|page|view|component|\.css$|\.scss$)'; then
  printf '[LAUNCH READINESS DRIFT] Modified UI/share/RTL/accessibility path: %s — run scan & verify to refresh public-launch-prd.md.\n' "$NORM" >&2
fi
