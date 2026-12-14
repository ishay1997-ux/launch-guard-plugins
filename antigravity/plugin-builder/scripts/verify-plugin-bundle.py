#!/usr/bin/env python3
"""Deterministic bundle & workspace verifier for AI plugins/skills (Python 3 stdlib only)."""

import argparse
import json
import os
import re
import sys

WEB_TOOLS = {"websearch", "webfetch", "google_web_search", "web_fetch"}
WRITE_OR_EXEC_TOOLS = {"write", "edit", "multiedit", "bash", "write_to_file", "edit_file", "run_command"}


def parse_frontmatter(path: str):
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    issues = []
    meta = {}
    if not content.startswith("---\n"):
        return meta, [f"{path}: missing opening '---' frontmatter"]
    parts = content.split("\n---\n", 1)
    if len(parts) != 2:
        return meta, [f"{path}: missing closing '---' frontmatter"]
    for idx, line in enumerate(parts[0][4:].splitlines(), start=2):
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        if ":" not in line:
            issues.append(f"{path}:{idx}: invalid YAML line '{line}'")
            continue
        k, v = line.split(":", 1)
        key = k.strip()
        val = v.strip()
        if val and not ((val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'"))):
            if ": " in val:
                issues.append(f"{path}:{idx}: unquoted ': ' in key '{key}'")
        if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
            val = val[1:-1]
        meta[key] = val
    return meta, issues


def parse_tool_list(raw: str) -> set:
    if not raw:
        return set()
    return {t.strip().lower() for t in re.split(r"[,\s]+", raw) if t.strip()}


def check_workspace_research_gate(workspace_dir: str, skip_research: bool) -> dict:
    issues = []
    warnings = []
    if skip_research:
        warnings.append("Research Hard Gate bypassed via --skip-research")
        return {"verdict": "PASS", "issues": issues, "warnings": warnings}

    brief = os.path.join(workspace_dir, "research-brief.md")
    findings = os.path.join(workspace_dir, "research-findings.json")
    if not os.path.isfile(brief):
        issues.append(f"Research Hard Gate failed: missing {brief}")
    if not os.path.isfile(findings):
        issues.append(f"Research Hard Gate failed: missing {findings}")
    else:
        try:
            with open(findings, "r", encoding="utf-8") as f:
                data = json.load(f)
            if not data.get("generated_at"):
                issues.append("research-findings.json missing 'generated_at' timestamp")
            sources = data.get("sources", [])
            if not isinstance(sources, list) or not sources:
                issues.append("research-findings.json must include at least one verified source with URL and date")
            else:
                for i, src in enumerate(sources):
                    if not isinstance(src, dict) or not src.get("url") or not src.get("retrieved_at"):
                        issues.append(f"research-findings.json sources[{i}] missing 'url' or 'retrieved_at'")
        except Exception as exc:
            issues.append(f"Invalid research-findings.json: {exc}")

    return {"verdict": "PASS" if not issues else "FAIL", "issues": issues, "warnings": warnings}


def verify_bundle(target: str) -> dict:
    issues = []
    warnings = []
    checked_files = 0
    checked_json = 0
    checked_frontmatter = 0
    checked_agents = 0

    if not os.path.isdir(target):
        return {"verdict": "FAIL", "issues": [f"Target directory not found: {target}"], "warnings": []}

    is_claude = os.path.isfile(os.path.join(target, ".claude-plugin", "plugin.json"))
    is_ag_gem = os.path.isfile(os.path.join(target, "gemini-extension.json")) or os.path.isdir(os.path.join(target, ".agents"))

    if os.path.isdir(os.path.join(target, "evals")):
        warnings.append("Found 'evals/' directory; rename to 'tests/' to avoid colliding with built-in CLI eval commands")

    claude_plugin_name = None
    if is_claude:
        pj = os.path.join(target, ".claude-plugin", "plugin.json")
        try:
            with open(pj, "r", encoding="utf-8") as f:
                pdata = json.load(f)
            claude_plugin_name = pdata.get("name", "").strip()
            if not claude_plugin_name:
                issues.append(".claude-plugin/plugin.json missing required 'name'")
            if not pdata.get("version"):
                warnings.append(".claude-plugin/plugin.json missing 'version' (required for cache invalidation)")
        except Exception as exc:
            issues.append(f"Invalid .claude-plugin/plugin.json: {exc}")

        for misplaced in ("skills", "agents", "hooks"):
            if os.path.exists(os.path.join(target, ".claude-plugin", misplaced)):
                issues.append(f"Misplaced '.claude-plugin/{misplaced}': move to plugin root")

        if claude_plugin_name and os.path.isdir(os.path.join(target, "skills", claude_plugin_name)):
            issues.append(
                f"Double-namespace collision: plugin '{claude_plugin_name}' contains 'skills/{claude_plugin_name}/' "
                f"(produces '/{claude_plugin_name}:{claude_plugin_name}'); use action-named skills like 'skills/audit/' or 'skills/scan/' instead"
            )

        hooks_file = os.path.join(target, "hooks", "hooks.json")
        if os.path.isfile(hooks_file):
            try:
                with open(hooks_file, "r", encoding="utf-8") as f:
                    hdata = json.load(f)
                if not isinstance(hdata, dict) or "hooks" not in hdata:
                    issues.append("hooks/hooks.json missing required top-level 'hooks' wrapper")
            except Exception as exc:
                issues.append(f"Invalid hooks/hooks.json: {exc}")

    if is_ag_gem:
        rules_dir = os.path.join(target, ".agents", "rules")
        if not os.path.isdir(rules_dir) or not any(fn.endswith(".md") for fn in os.listdir(rules_dir)):
            warnings.append("Antigravity bundle has no '.agents/rules/*.md' fallback guardrail (recommended because GUI builds may skip shell hooks)")

    for root, dirs, files in os.walk(target):
        rel_root = os.path.relpath(root, target).replace("\\", "/")
        if rel_root.startswith("tests/fixtures"):
            continue
        dirs[:] = sorted(d for d in dirs if d not in (".git", "node_modules", "__pycache__", ".venv"))

        for fn in sorted(files):
            fp = os.path.join(root, fn)
            rel = os.path.relpath(fp, target).replace("\\", "/")
            checked_files += 1

            if fn.endswith(".json"):
                checked_json += 1
                try:
                    with open(fp, "r", encoding="utf-8") as f:
                        json.load(f)
                except Exception as exc:
                    issues.append(f"Invalid JSON in {rel}: {exc}")

            is_skill = fn == "SKILL.md"
            is_agent = rel.startswith("agents/") and fn.endswith(".md")
            is_rule = rel.startswith(".agents/rules/") and fn.endswith(".md")

            if is_skill or is_agent or is_rule:
                checked_frontmatter += 1
                meta, fm_issues = parse_frontmatter(fp)
                issues.extend(fm_issues)
                desc = meta.get("description", "")
                if len(desc) > 220:
                    warnings.append(f"{rel}: description is {len(desc)} chars (aim <= 180 chars to keep always-on metadata lean)")

                if is_agent:
                    checked_agents += 1
                    tools = parse_tool_list(meta.get("tools", ""))
                    disallowed = parse_tool_list(meta.get("disallowedTools", ""))
                    if tools & WEB_TOOLS:
                        unsafe = tools & WRITE_OR_EXEC_TOOLS
                        if unsafe:
                            issues.append(f"{rel}: web-fetching agent grants unsafe write/exec tools: {sorted(unsafe)}")
                        if is_claude and not ({"write", "edit", "bash"} <= disallowed):
                            issues.append(f"{rel}: Claude web-fetching agent must declare disallowedTools covering Write, Edit, Bash")
                        if is_ag_gem and meta.get("commandExecutionPolicy", "").lower() != "off":
                            issues.append(f"{rel}: Antigravity web-fetching agent must set 'commandExecutionPolicy: off'")
                    if any(tag in fn.lower() for tag in ("red-team", "auditor")):
                        unsafe_ro = tools & WRITE_OR_EXEC_TOOLS
                        if unsafe_ro and "evolve" not in fn.lower():
                            issues.append(f"{rel}: read-only reviewer/auditor grants write/exec tools: {sorted(unsafe_ro)}")

            if fn.endswith((".md", ".py", ".sh", ".ps1", ".json", ".yaml", ".yml", ".toml")):
                with open(fp, "r", encoding="utf-8") as f:
                    txt = f.read()
                if "\r\n" in txt:
                    warnings.append(f"CRLF line endings in {rel}; prefer LF")
                if "compliance/plugin-builder" in txt and fn != "verify-plugin-bundle.py" and fn != "lessons-learned.md":
                    issues.append(f"{rel}: stale path reference 'compliance/plugin-builder' (use '.plugin-builder/')")

    return {
        "verdict": "PASS" if not issues else "FAIL",
        "target": target,
        "detected_runtime": "claude-code" if is_claude else ("antigravity-gemini" if is_ag_gem else "generic"),
        "stats": {
            "checked_files": checked_files,
            "checked_json": checked_json,
            "checked_frontmatter": checked_frontmatter,
            "checked_agents": checked_agents,
        },
        "issues": issues,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify a plugin/skill bundle or workspace research gate.")
    parser.add_argument("--target", help="Path to plugin/skill directory")
    parser.add_argument("--check-workspace", help="Path to .plugin-builder workspace to verify Research Hard Gate")
    parser.add_argument("--skip-research", action="store_true", help="Explicitly bypass Research Hard Gate")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    if not args.target and not args.check_workspace:
        parser.error("Provide --target and/or --check-workspace")

    res = {}
    if args.target:
        res = verify_bundle(os.path.abspath(args.target))
    if args.check_workspace:
        ws_res = check_workspace_research_gate(os.path.abspath(args.check_workspace), args.skip_research)
        if not res:
            res = ws_res
        else:
            res["workspace_gate"] = ws_res
            if ws_res["verdict"] != "PASS":
                res["verdict"] = "FAIL"
                res["issues"].extend(ws_res["issues"])
            res["warnings"].extend(ws_res["warnings"])

    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"Verdict: {res['verdict']}")
        for i in res.get("issues", []):
            print("  [ISSUE]", i)
        for w in res.get("warnings", []):
            print("  [WARN]", w)
    return 0 if res["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
