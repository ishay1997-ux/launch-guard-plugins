#!/usr/bin/env bash
set -euo pipefail
# Antigravity & Gemini CLI ("Silence is Mandatory": stdout MUST be empty on allow or valid JSON on deny)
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
BASE="$(basename "$NORM")"
if printf '%s' "$BASE" | grep -qiE '^\.env\.(example|sample|template)$'; then
  exit 0
fi
if printf '%s' "$NORM" | grep -qiE '(^|/)(\.env($|\.)|secrets/|.*\.(pem|key|p12|pfx|sql|dump)$|.*(credentials|service[_-]?role|id_rsa|id_ed25519).*)'; then
  python3 -c 'import json, sys; print(json.dumps({"decision": "deny", "reason": "Blocked reading secret/sensitive path: " + sys.argv[1]}))' "$NORM"
  exit 0
fi
