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
if printf '%s' "$NORM" | grep -qiE '\.delivery-tree/.*(00-master-prd\.md|epic-spec\.md|tickets/E[0-9]+-T[0-9]+\.(md|json)|retrospective\.(md|json))$'; then
  printf '[DELIVERY-TREE GATE] Modified delivery-tree artifact: %s — run verify-ticket-tree.py / spec-lint.py / check-retro-gate.py before proceeding.\n' "$NORM" >&2
fi
