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

PLUGIN_DISPLAY_META = {
    "legal-compliance": {
        "displayName": "Legal Compliance",
        "suggestedPrompts": [
            "Run /legal-compliance full on this project",
            "Run /legal-compliance scan and generate gap-analysis.md",
            "Run /legal-compliance drift-check after consent or payment changes",
        ],
    },
    "public-launch-readiness": {
        "displayName": "Public Launch Readiness",
        "suggestedPrompts": [
            "Run /public-launch-readiness full on this project",
            "Check accessibility, RTL, Open Graph and the bundled AccessibilityWidget",
            "Run /public-launch-readiness apply after I approve public-launch-prd.md",
        ],
    },
    "engineering-release-qa": {
        "displayName": "Engineering Release QA",
        "suggestedPrompts": [
            "Run /engineering-release-qa full on this project",
            "Audit OWASP/ASVS security, bot protection, rate limiting, and migrations",
            "Verify release readiness and generate Smoke Test + Rollback plan",
        ],
    },
    "delivery-tree-orchestrator": {
        "displayName": "Delivery Tree Orchestrator",
        "suggestedPrompts": [
            "Run /launch-all to execute all 4 Launch Guard plugins end-to-end",
            "Run /delivery-tree-orchestrator ingest and build the Master PRD + tickets",
            "Run /delivery-tree-orchestrator full on the current specifications",
        ],
    },
    "plugin-builder": {
        "displayName": "Plugin Builder",
        "suggestedPrompts": [
            "Run /plugin-builder full to design and build a new modular plugin",
            "Audit an existing plugin bundle with verify-plugin-bundle.py",
            "Package curated markdown docs into a NotebookLM Knowledge Pack",
        ],
    },
}


def strip_frontmatter(text: str) -> str:
    if text.startswith("---\n"):
        parts = text.split("\n---\n", 1)
        if len(parts) == 2:
            return parts[1].lstrip("\n")
    return text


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
        "Installed modular multi-agent plugins for pre-launch compliance, accessibility/RTL/UX, engineering/AppSec/bot QA, structured delivery trees, and plugin architecture.\n"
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


def install_antigravity_global(repo_root: str, plugins_root: str, plugins: list) -> dict:
    """Install native Antigravity global plugin bundles under ~/.gemini/config/plugins/<name>/."""
    os.makedirs(plugins_root, exist_ok=True)
    installed = []

    for pname in plugins:
        src = os.path.join(repo_root, "antigravity", pname)
        if not os.path.isdir(src):
            raise FileNotFoundError(f"Plugin not found: {src}")

        dst = os.path.join(plugins_root, pname)
        dst_posix = dst.replace("\\", "/")
        os.makedirs(dst, exist_ok=True)

        # 1. Generate native Antigravity plugin.json
        ext_path = os.path.join(src, "gemini-extension.json")
        ext_data = json.load(open(ext_path, encoding="utf-8")) if os.path.isfile(ext_path) else {}
        meta = PLUGIN_DISPLAY_META.get(pname, {})
        plugin_json = {
            "name": pname,
            "displayName": meta.get("displayName", pname),
            "version": ext_data.get("version", "1.0.0"),
            "description": ext_data.get("description", ""),
            "author": {"name": "Ishay Attias"},
            "repository": "https://github.com/ishay1997-ux/launch-guard-plugins",
            "suggestedPrompts": meta.get("suggestedPrompts", []),
        }
        with open(os.path.join(dst, "plugin.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(plugin_json, f, indent=2, ensure_ascii=False)
            f.write("\n")

        # 2. Copy non-colliding plugin assets/scripts/templates/agents/policies
        for sub in ("agents", "scripts", "templates", "assets", "policies"):
            sp = os.path.join(src, sub)
            if os.path.isdir(sp):
                copy_tree_no_clobber(sp, os.path.join(dst, sub))

        # Antigravity's native plugin loader requires `tools:` in agents/*.md to be a YAML list.
        agents_dst = os.path.join(dst, "agents")
        if os.path.isdir(agents_dst):
            for fn in sorted(os.listdir(agents_dst)):
                if fn.endswith(".md"):
                    afp = os.path.join(agents_dst, fn)
                    atxt = open(afp, encoding="utf-8").read().replace("\r\n", "\n")
                    lines = atxt.split("\n")
                    out_lines = []
                    in_fm = False
                    for idx, ln in enumerate(lines):
                        if idx == 0 and ln.strip() == "---":
                            in_fm = True
                            out_lines.append(ln)
                        elif in_fm and ln.strip() == "---":
                            in_fm = False
                            out_lines.append(ln)
                        elif in_fm and ln.startswith("tools:") and "," in ln or (in_fm and ln.startswith("tools:") and ln.split(":", 1)[1].strip()):
                            raw_tools = [t.strip() for t in ln.split(":", 1)[1].split(",") if t.strip()]
                            out_lines.append("tools:")
                            for t in raw_tools:
                                out_lines.append(f"  - {t}")
                        else:
                            out_lines.append(ln)
                    with open(afp, "w", encoding="utf-8", newline="\n") as f:
                        f.write("\n".join(out_lines))

        # 3. Copy skills under <dst>/skills/ and rewrite extension root paths to absolute plugin path
        skills_src = os.path.join(src, ".agents", "skills")
        skills_dst = os.path.join(dst, "skills")
        if os.path.isdir(skills_src):
            copy_tree_no_clobber(skills_src, skills_dst)
            for r, _, fns in os.walk(skills_dst):
                for fn in fns:
                    if fn.endswith(".md"):
                        fp = os.path.join(r, fn)
                        txt = open(fp, encoding="utf-8").read().replace("\r\n", "\n")
                        txt = (
                            txt.replace("<EXTENSION_ROOT>", dst_posix)
                            .replace("${ANTIGRAVITY_PLUGIN_ROOT:-.}", dst_posix)
                            .replace(f".agents/skills/{pname}/references/", f"{dst_posix}/skills/{pname}/references/")
                        )
                        with open(fp, "w", encoding="utf-8", newline="\n") as f:
                            f.write(txt)

        # Add standalone /launch-all shortcut skill inside delivery-tree-orchestrator
        if pname == "delivery-tree-orchestrator":
            launch_all_dir = os.path.join(skills_dst, "launch-all")
            os.makedirs(launch_all_dir, exist_ok=True)
            launch_all_md = (
                "---\n"
                "name: launch-all\n"
                'description: "Master orchestrator: runs legal-compliance, public-launch-readiness, engineering-release-qa, and delivery-tree-orchestrator end-to-end."\n'
                "---\n\n"
                "# Master Launch Guard Pipeline (`/launch-all`)\n\n"
                "Run all 4 Launch Guard plugins sequentially on the active project, pausing ONLY at required user interviews and approval gates:\n"
                "1. Run `/legal-compliance full` -> `compliance/` (`LEG-XX`).\n"
                "2. Run `/public-launch-readiness full` -> `.launch-readiness/` (`REQ-PUB-XX`, checking the bundled `AccessibilityWidget`).\n"
                "3. Run `/engineering-release-qa full` -> `.release-qa/` (`REL-QA-XX`).\n"
                f"4. Run `/delivery-tree-orchestrator ingest` (`{dst_posix}/scripts/ingest-upstream-outputs.py`) -> `prd` -> `spec` -> `slice`, then halt for explicit user approval before code edits.\n"
            )
            with open(os.path.join(launch_all_dir, "SKILL.md"), "w", encoding="utf-8", newline="\n") as f:
                f.write(launch_all_md)

        # 4. Consolidate rules into plain-markdown rules/AGENTS.md (no frontmatter per Antigravity plugin spec)
        rule_parts = []
        gm = os.path.join(src, "GEMINI.md")
        if os.path.isfile(gm):
            rule_parts.append(open(gm, encoding="utf-8").read().replace("\r\n", "\n").strip())
        rules_src = os.path.join(src, ".agents", "rules")
        if os.path.isdir(rules_src):
            for fn in sorted(os.listdir(rules_src)):
                if fn.endswith(".md"):
                    raw_rule = open(os.path.join(rules_src, fn), encoding="utf-8").read().replace("\r\n", "\n")
                    rule_parts.append(strip_frontmatter(raw_rule).strip())
        if rule_parts:
            os.makedirs(os.path.join(dst, "rules"), exist_ok=True)
            with open(os.path.join(dst, "rules", "AGENTS.md"), "w", encoding="utf-8", newline="\n") as f:
                f.write("\n\n---\n\n".join(p for p in rule_parts if p) + "\n")

        # 5. Copy hook scripts & rewrite root hooks.json to point to installed plugin dir
        hp_dir = os.path.join(src, "hooks")
        if os.path.isdir(hp_dir):
            os.makedirs(os.path.join(dst, "hooks"), exist_ok=True)
            for fn in sorted(os.listdir(hp_dir)):
                if fn.endswith(".sh"):
                    shutil.copy2(os.path.join(hp_dir, fn), os.path.join(dst, "hooks", fn))

        hj_path = os.path.join(src, "hooks.json")
        if os.path.isfile(hj_path):
            hdata = json.load(open(hj_path, encoding="utf-8"))
            for event in ("PreToolUse", "PostToolUse"):
                for entry in hdata.get("hooks", {}).get(event, []):
                    for hk in entry.get("hooks", []):
                        hk["command"] = hk.get("command", "").replace("${ANTIGRAVITY_PLUGIN_ROOT:-.}", dst_posix)
            with open(os.path.join(dst, "hooks.json"), "w", encoding="utf-8", newline="\n") as f:
                json.dump(hdata, f, indent=2, ensure_ascii=False)
                f.write("\n")

        # 6. Copy README.md
        rm = os.path.join(src, "README.md")
        if os.path.isfile(rm):
            shutil.copy2(rm, os.path.join(dst, "README.md"))

        installed.append({"plugin": pname, "dir": dst})

    return {
        "status": "ok",
        "runtime": "antigravity-global",
        "plugins_root": plugins_root,
        "installed_plugins": installed,
    }


def install_claude(repo_root: str, plugins: list, dry_run: bool = False, scope: str = "user") -> dict:
    cli_available = shutil.which("claude") is not None
    marketplace_configured = False
    if cli_available and not dry_run:
        lp = subprocess.run(["claude", "plugin", "marketplace", "list", "--json"], text=True, capture_output=True)
        if lp.returncode == 0 and lp.stdout.strip():
            try:
                mp_list = json.loads(lp.stdout)
                marketplace_configured = any(
                    isinstance(m, dict) and m.get("name") == "launch-guard-plugins" for m in mp_list
                )
            except Exception:
                marketplace_configured = False

    marketplace_cmd = (
        ["claude", "plugin", "marketplace", "update", "launch-guard-plugins"]
        if marketplace_configured
        else ["claude", "plugin", "marketplace", "add", repo_root, "--scope", scope]
    )
    commands = [marketplace_cmd]
    for pname in plugins:
        commands.append(["claude", "plugin", "install", f"{pname}@launch-guard-plugins", "--scope", scope])

    executed = []
    if cli_available and not dry_run:
        for cmd in commands:
            pr = subprocess.run(cmd, text=True, capture_output=True)
            executed.append({"cmd": " ".join(cmd), "returncode": pr.returncode, "stdout": pr.stdout.strip(), "stderr": pr.stderr.strip()})
            if pr.returncode != 0:
                return {"status": "error", "runtime": "claude", "scope": scope, "cli_available": True, "executed": executed}

    return {
        "status": "ok",
        "runtime": "claude",
        "scope": scope,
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
    ap.add_argument("--runtime", choices=["claude", "antigravity", "antigravity-global", "gemini-cli"], required=True)
    ap.add_argument("--target", default="", help="Target project directory (antigravity) or global plugins root (antigravity-global, defaults to ~/.gemini/config/plugins)")
    ap.add_argument("--plugins", default="all", help="Comma-separated plugin names or 'all'")
    ap.add_argument("--scope", choices=["user", "project", "local"], default="user", help="Claude Code install scope (default: user)")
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
        target = os.path.abspath(args.target or ".")
        res = install_antigravity(repo_root, target, selected)
    elif args.runtime == "antigravity-global":
        default_plugins_root = os.path.join(os.path.expanduser("~"), ".gemini", "config", "plugins")
        target = os.path.abspath(args.target) if args.target else default_plugins_root
        res = install_antigravity_global(repo_root, target, selected)
    elif args.runtime == "claude":
        res = install_claude(repo_root, selected, dry_run=args.dry_run, scope=args.scope)
    else:
        res = install_gemini_cli(repo_root, selected, dry_run=args.dry_run)

    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0 if res.get("status") == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
