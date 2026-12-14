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
printf '%s' "$NORM" | grep -qiE '(^|/)(compliance|\.launch-readiness|\.release-qa|\.delivery-tree|\.plugin-builder|node_modules|\.git|dist|build)/' && exit 0
if printf '%s' "$NORM" | grep -qiE '(signup|register|login|auth|consent|cookie|privacy|terms|checkout|billing|payment|analytics|gtag|pixel|delete[-_]?account|accessibility|schema|migration)'; then
  printf '[LEGAL COMPLIANCE DRIFT] Modified privacy/consent/payment/tracking path: %s — run drift-check to refresh privacy-manifest.json & drafts.\n' "$NORM" >&2
fi
