#!/usr/bin/env python3
"""Deterministic plugin scaffold generator for Claude Code and/or Antigravity+Gemini CLI (stdlib only)."""

import argparse
import json
import os
import re


def slugify(name: str) -> str:
    s = re.sub(r"[^a-z0-9-]+", "-", name.strip().lower()).strip("-")
    if not s:
        raise ValueError("Plugin name must contain alphanumeric characters")
    return s


def write_lf(path: str, content: str, executable: bool = False) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    if executable:
        os.chmod(path, 0o755)


def scaffold_claude(out_dir: str, slug: str, description: str, version: str) -> list:
    created = []
    p = os.path.join(out_dir, ".claude-plugin", "plugin.json")
    write_lf(p, json.dumps({"name": slug, "version": version, "description": description}, indent=2, ensure_ascii=False) + "\n")
    created.append(p)

    full_md = f"""---
name: full
description: "{description}"
---

# {slug} (`/{slug}:full`)

Run the complete gated workflow end-to-end (`preflight` -> `research` -> `interview` -> `scan` -> `verify`).
"""
    p = os.path.join(out_dir, "skills", "full", "SKILL.md")
    write_lf(p, full_md)
    created.append(p)

    skill_md = f"""---
name: audit
description: "Run targeted audit/scan workflow for {slug}."
---

# {slug} (`/{slug}:audit`)

Replace this scaffold with your targeted audit stage and split additional actions into `skills/<action>/SKILL.md` (e.g., `scan`, `verify`, `apply`).
"""
    p = os.path.join(out_dir, "skills", "audit", "SKILL.md")
    write_lf(p, skill_md)
    created.append(p)

    researcher_md = f"""---
name: {slug}-researcher
description: Read-only web researcher verifying current specs and domain standards for {slug}.
tools: Read, Grep, Glob, WebSearch, WebFetch
disallowedTools: Write, Edit, MultiEdit, Bash
model: sonnet
maxTurns: 12
---

# {slug} Researcher (Read-Only)

Perform web research using generic queries only (no secrets or internal repo paths). Return Markdown + JSON.
"""
    p = os.path.join(out_dir, "agents", f"{slug}-researcher.md")
    write_lf(p, researcher_md)
    created.append(p)

    red_team_md = f"""---
name: {slug}-red-team
description: Read-only adversarial reviewer verifying {slug} deliverables against evidence.
tools: Read, Grep, Glob
disallowedTools: Write, Edit, MultiEdit, Bash
model: opus
maxTurns: 12
---

# {slug} Red-Team (Read-Only)

Review generated artifacts and return a blunt PASS or FAIL verdict. Do not edit files.
"""
    p = os.path.join(out_dir, "agents", f"{slug}-red-team.md")
    write_lf(p, red_team_md)
    created.append(p)

    hooks_json = {
        "description": f"Secret protection hooks for {slug}",
        "hooks": {
            "PreToolUse": [
                {
                    "matcher": "Read|Grep|Glob",
                    "hooks": [{"type": "command", "command": 'bash "${CLAUDE_PLUGIN_ROOT:-.}/hooks/block-secrets.sh"'}],
                }
            ]
        },
    }
    p = os.path.join(out_dir, "hooks", "hooks.json")
    write_lf(p, json.dumps(hooks_json, indent=2, ensure_ascii=False) + "\n")
    created.append(p)

    block_sh = """#!/usr/bin/env bash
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
BASE="$(basename "$NORM")"
if printf '%s' "$BASE" | grep -qiE '^\.env\.(example|sample|template)$'; then
  exit 0
fi
if printf '%s' "$NORM" | grep -qiE '(^|/)(\.env($|\.)|secrets/|.*\.(pem|key|p12|pfx|sql|dump)$|.*(credentials|service[_-]?role|id_rsa|id_ed25519).*)'; then
  printf 'Blocked reading sensitive/secret path: %s\n' "$NORM" >&2
  exit 2
fi
"""
    p = os.path.join(out_dir, "hooks", "block-secrets.sh")
    write_lf(p, block_sh, executable=True)
    created.append(p)

    os.makedirs(os.path.join(out_dir, "scripts"), exist_ok=True)
    os.makedirs(os.path.join(out_dir, "templates"), exist_ok=True)
    os.makedirs(os.path.join(out_dir, "tests", "fixtures"), exist_ok=True)
    write_lf(os.path.join(out_dir, "README.md"), f"# {slug} (Claude Code Plugin v{version})\n\n{description}\n")
    return created


def scaffold_antigravity(out_dir: str, slug: str, description: str, version: str) -> list:
    created = []
    ext = {
        "name": slug,
        "version": version,
        "description": description,
        "contextFileName": "GEMINI.md",
        "skills": [f".agents/skills/{slug}"],
        "agents": ["agents"],
        "hooks": "hooks.json",
    }
    p = os.path.join(out_dir, "gemini-extension.json")
    write_lf(p, json.dumps(ext, indent=2, ensure_ascii=False) + "\n")
    created.append(p)

    write_lf(os.path.join(out_dir, "GEMINI.md"), f"# {slug} (v{version})\n\n{description}\n")

    rule_md = f"""---
trigger: always_on
description: "Secret and scope guardrails for {slug}"
---

# {slug} Guardrails

- Never read `.env*` (except `.env.example`, `.env.sample`, `.env.template`), `secrets/**`, private keys, credentials, or DB dumps.
- Keep audit phases non-destructive to application source code.
"""
    write_lf(os.path.join(out_dir, ".agents", "rules", f"{slug}-guardrails.md"), rule_md)

    skill_md = f"""---
name: {slug}
description: "{description}"
---

# {slug} (`/{slug}`)

Replace this scaffold with your gated workflow (`preflight`, `research`, `interview`, `scan`, `verify`).
"""
    write_lf(os.path.join(out_dir, ".agents", "skills", slug, "SKILL.md"), skill_md)

    researcher_md = f"""---
name: {slug}-researcher
description: Read-only web researcher verifying current specs and domain standards for {slug}.
subagent: true
model: flash
tools: read_file, grep_search, find_by_name, google_web_search, web_fetch
commandExecutionPolicy: off
---

# {slug} Researcher (Read-Only)

Perform web research using generic queries only. Return Markdown + JSON without modifying files.
"""
    write_lf(os.path.join(out_dir, "agents", f"{slug}-researcher.md"), researcher_md)

    red_team_md = f"""---
name: {slug}-red-team
description: Read-only adversarial reviewer verifying {slug} deliverables against evidence.
subagent: true
model: pro
tools: read_file, grep_search, find_by_name
commandExecutionPolicy: off
---

# {slug} Red-Team (Read-Only)

Review generated artifacts and return a blunt PASS or FAIL verdict. Do not edit files.
"""
    write_lf(os.path.join(out_dir, "agents", f"{slug}-red-team.md"), red_team_md)

    hooks_json = {
        "description": f"Antigravity hooks for {slug}",
        "hooks": {
            "PreToolUse": [
                {
                    "matcher": "read_file|view_file|Read",
                    "hooks": [{"type": "command", "command": 'bash "${ANTIGRAVITY_PLUGIN_ROOT:-.}/hooks/block-secrets.sh"'}],
                }
            ]
        },
    }
    write_lf(os.path.join(out_dir, "hooks.json"), json.dumps(hooks_json, indent=2, ensure_ascii=False) + "\n")

    block_sh = """#!/usr/bin/env bash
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
BASE="$(basename "$NORM")"
if printf '%s' "$BASE" | grep -qiE '^\.env\.(example|sample|template)$'; then
  exit 0
fi
if printf '%s' "$NORM" | grep -qiE '(^|/)(\.env($|\.)|secrets/|.*\.(pem|key|p12|pfx|sql|dump)$|.*(credentials|service[_-]?role|id_rsa|id_ed25519).*)'; then
  python3 -c 'import json, sys; print(json.dumps({"decision": "deny", "reason": "Blocked reading sensitive/secret path: " + sys.argv[1]}))' "$NORM"
  exit 0
fi
"""
    write_lf(os.path.join(out_dir, "hooks", "block-secrets.sh"), block_sh, executable=True)

    policy_toml = """# Gemini CLI policy blocking sensitive secret reads
[[rule]]
toolName = "read_file"
decision = "deny"
deny_message = "Blocked reading secret/credential files"
argsPattern = "(\\.env($|\\.[^e]|\\.e[^x])|secrets/|\\.(pem|key|p12|pfx|sql|dump)$|credentials|service[_-]?role)"
"""
    write_lf(os.path.join(out_dir, "policies", "secret-guard.toml"), policy_toml)
    os.makedirs(os.path.join(out_dir, "scripts"), exist_ok=True)
    os.makedirs(os.path.join(out_dir, "templates"), exist_ok=True)
    os.makedirs(os.path.join(out_dir, "tests", "fixtures"), exist_ok=True)
    write_lf(os.path.join(out_dir, "README.md"), f"# {slug} (Antigravity / Gemini CLI v{version})\n\n{description}\n")
    return created


def main() -> int:
    ap = argparse.ArgumentParser(description="Scaffold a clean plugin bundle.")
    ap.add_argument("--name", required=True, help="Plugin slug (e.g., engineering-release-qa)")
    ap.add_argument("--description", default="Modular multi-agent workflow plugin")
    ap.add_argument("--version", default="1.0.0")
    ap.add_argument("--platform", choices=["claude", "antigravity", "both"], default="both")
    ap.add_argument("--out-dir", required=True, help="Output base directory")
    args = ap.parse_args()

    slug = slugify(args.name)
    targets = []
    if args.platform in ("claude", "both"):
        d = os.path.join(args.out_dir, f"{slug}-claude") if args.platform == "both" else args.out_dir
        scaffold_claude(d, slug, args.description, args.version)
        targets.append(d)
    if args.platform in ("antigravity", "both"):
        d = os.path.join(args.out_dir, f"{slug}-antigravity") if args.platform == "both" else args.out_dir
        scaffold_antigravity(d, slug, args.description, args.version)
        targets.append(d)

    print(json.dumps({"status": "ok", "slug": slug, "targets": targets}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
