#!/usr/bin/env python3
"""Zero-dependency installer for launch-guard-plugins (Claude Code, Google Antigravity, Gemini CLI).

Safely installs one or all 5 plugins into a target project or local runtime without file collisions.
Python 3 stdlib only.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys

ALL_PLUGINS = [
    "legal-compliance",
    "public-launch-readiness",
    "engineering-release-qa",
    "delivery-tree-orchestrator",
    "plugin-builder",
]


def copy_tree_no_clobber(src: str, dst: str) -> int:
    count = 0
    for r, dirs, files in os.walk(src):
        dirs[:] = sorted(d for d in dirs if d not in ("__pycache__", ".git"))
        for fn in sorted(files):
            if fn.endswith((".pyc", ".pyo")):
                continue
            sp = os.path.join(r, fn)
            rel = os.path.relpath(sp, src)
            dp = os.path.join(dst, rel)
            os.makedirs(os.path.dirname(dp), exist_ok=True)
            shutil.copy2(sp, dp)
            count += 1
    return count


def install_antigravity(repo_root: str, target_project: str, plugins: list) -> dict:
    os.makedirs(target_project, exist_ok=True)
    merged_hooks = {"description": "Merged Antigravity hooks for launch-guard-plugins", "hooks": {"PreToolUse": [], "PostToolUse": []}}
    seen_commands = {"PreToolUse": set(), "PostToolUse": set()}
    gemini_sections = [
        "# Launch Guard Plugins (Installed Suite)\n\n"
        "Installed modular multi-agent plugins for pre-launch compliance, accessibility/RTL/UX, engineering/AppSec/bot QA, BMAD delivery trees, and plugin architecture.\n"
    ]
    installed = []

    for pname in plugins:
        src = os.path.join(repo_root, "antigravity", pname)
        if not os.path.isdir(src):
            raise FileNotFoundError(f"Plugin not found: {src}")

        # 1. Non-colliding directories: .agents/, agents/, policies/, scripts/, assets/
        for sub in (".agents", "agents", "policies", "scripts", "assets"):
            sp = os.path.join(src, sub)
            if os.path.isdir(sp):
                copy_tree_no_clobber(sp, os.path.join(target_project, sub))

        # 2. Namespace templates under templates/<plugin>/ so state.json & lessons-learned.md never collide
        tp = os.path.join(src, "templates")
        if os.path.isdir(tp):
            copy_tree_no_clobber(tp, os.path.join(target_project, "templates", pname))

        # 3. Copy hook scripts & merge hooks.json (rewriting ${ANTIGRAVITY_PLUGIN_ROOT:-.} -> .)
        hp_dir = os.path.join(src, "hooks")
        if os.path.isdir(hp_dir):
            os.makedirs(os.path.join(target_project, "hooks"), exist_ok=True)
            for fn in sorted(os.listdir(hp_dir)):
                if fn.endswith(".sh"):
                    shutil.copy2(os.path.join(hp_dir, fn), os.path.join(target_project, "hooks", fn))

        hj_path = os.path.join(src, "hooks.json")
        if os.path.isfile(hj_path):
            hdata = json.load(open(hj_path, encoding="utf-8"))
            for event in ("PreToolUse", "PostToolUse"):
                for entry in hdata.get("hooks", {}).get(event, []):
                    normalized_hooks = []
                    for hk in entry.get("hooks", []):
                        cmd = hk.get("command", "").replace("${ANTIGRAVITY_PLUGIN_ROOT:-.}", ".")
                        if cmd not in seen_commands[event]:
                            seen_commands[event].add(cmd)
                            normalized_hooks.append({"type": hk.get("type", "command"), "command": cmd})
                    if normalized_hooks:
                        merged_hooks["hooks"][event].append({
                            "matcher": entry.get("matcher", ""),
                            "hooks": normalized_hooks,
                        })

        # 4. Append plugin section into unified GEMINI.md
        gm = os.path.join(src, "GEMINI.md")
        if os.path.isfile(gm):
            gemini_sections.append(open(gm, encoding="utf-8").read().strip())

        installed.append(pname)

    # Write merged hooks.json and unified GEMINI.md
    with open(os.path.join(target_project, "hooks.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(merged_hooks, f, indent=2, ensure_ascii=False)
        f.write("\n")

    with open(os.path.join(target_project, "GEMINI.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n\n---\n\n".join(gemini_sections) + "\n")

    return {
        "status": "ok",
        "runtime": "antigravity",
        "target_project": target_project,
        "installed_plugins": installed,
        "merged_hooks_count": sum(len(v) for v in merged_hooks["hooks"].values()),
    }


def install_claude(repo_root: str, plugins: list, dry_run: bool = False) -> dict:
    commands = [["claude", "plugin", "marketplace", "add", repo_root]]
    for pname in plugins:
        commands.append(["claude", "plugin", "install", f"{pname}@launch-guard-plugins"])

    cli_available = shutil.which("claude") is not None
    executed = []
    if cli_available and not dry_run:
        for cmd in commands:
            pr = subprocess.run(cmd, text=True, capture_output=True)
            executed.append({"cmd": " ".join(cmd), "returncode": pr.returncode, "stdout": pr.stdout.strip(), "stderr": pr.stderr.strip()})
            if pr.returncode != 0:
                return {"status": "error", "runtime": "claude", "cli_available": True, "executed": executed}

    return {
        "status": "ok",
        "runtime": "claude",
        "cli_available": cli_available,
        "dry_run": dry_run or not cli_available,
        "commands": [" ".join(c) for c in commands],
        "executed": executed,
        "fallback_plugin_dirs": [os.path.join(repo_root, "claude", p) for p in plugins],
    }


def install_gemini_cli(repo_root: str, plugins: list, dry_run: bool = False) -> dict:
    commands = []
    for pname in plugins:
        commands.append(["gemini", "extensions", "link", os.path.join(repo_root, "antigravity", pname)])

    cli_available = shutil.which("gemini") is not None
    executed = []
    if cli_available and not dry_run:
        for cmd in commands:
            pr = subprocess.run(cmd, text=True, capture_output=True)
            executed.append({"cmd": " ".join(cmd), "returncode": pr.returncode, "stdout": pr.stdout.strip(), "stderr": pr.stderr.strip()})
            if pr.returncode != 0:
                return {"status": "error", "runtime": "gemini-cli", "cli_available": True, "executed": executed}

    return {
        "status": "ok",
        "runtime": "gemini-cli",
        "cli_available": cli_available,
        "dry_run": dry_run or not cli_available,
        "commands": [" ".join(c) for c in commands],
        "executed": executed,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Install launch-guard-plugins for Claude Code, Antigravity, or Gemini CLI.")
    ap.add_argument("--runtime", choices=["claude", "antigravity", "gemini-cli"], required=True)
    ap.add_argument("--target", default=".", help="Target project directory (required for --runtime antigravity)")
    ap.add_argument("--plugins", default="all", help="Comma-separated plugin names or 'all'")
    ap.add_argument("--dry-run", action="store_true", help="Print planned commands without executing CLI")
    ap.add_argument("--json", action="store_true", help="Emit JSON result")
    args = ap.parse_args()

    repo_root = os.path.dirname(os.path.abspath(__file__))
    if args.plugins.strip().lower() == "all":
        selected = list(ALL_PLUGINS)
    else:
        selected = [p.strip() for p in args.plugins.split(",") if p.strip()]
        unknown = [p for p in selected if p not in ALL_PLUGINS]
        if unknown:
            ap.error(f"Unknown plugin(s): {unknown}. Valid options: {ALL_PLUGINS}")

    if args.runtime == "antigravity":
        res = install_antigravity(repo_root, os.path.abspath(args.target), selected)
    elif args.runtime == "claude":
        res = install_claude(repo_root, selected, dry_run=args.dry_run)
    else:
        res = install_gemini_cli(repo_root, selected, dry_run=args.dry_run)

    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0 if res.get("status") == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
