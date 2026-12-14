#!/usr/bin/env python3
"""Curated NotebookLM Knowledge Pack builder (Python 3 stdlib only).

Includes ONLY high-signal .md/.txt methodology, guides, references, templates, and QA docs.
Excludes code, scripts, hooks, JSON/TOML/YAML machine configs, and test fixtures.
"""

import argparse
import json
import os
import re
import zipfile

EXCLUDED_DIRS = {".git", "node_modules", "__pycache__", ".venv", "hooks", "scripts", "agents", ".claude-plugin", "policies", "fixtures"}
ALLOWED_EXTS = {".md", ".txt"}


def strip_frontmatter(text: str) -> str:
    if text.startswith("---\n"):
        parts = text.split("\n---\n", 1)
        if len(parts) == 2:
            return parts[1].lstrip("\n")
    return text


def sanitize_filename(rel: str) -> str:
    # Strip verbose runtime wrapper prefixes while keeping distinct action skill names (e.g., audit__SKILL.md)
    cleaned = re.sub(r"^(\.agents/skills/[^/]+/|skills/(?=[^/]+/references/))", "", rel)
    cleaned = re.sub(r"^skills/", "", cleaned)
    base = cleaned.replace("/", "__").replace("\\", "__")
    base = re.sub(r"[^A-Za-z0-9_\-.\u0590-\u05FF]+", "_", base)
    return base


def build_knowledge_pack(source_dir: str, output_zip: str, strip_fm: bool = True) -> dict:
    collected = []
    for root, dirs, files in os.walk(source_dir):
        dirs[:] = sorted(d for d in dirs if d not in EXCLUDED_DIRS)
        for fn in sorted(files):
            ext = os.path.splitext(fn)[1].lower()
            if ext not in ALLOWED_EXTS:
                continue
            fp = os.path.join(root, fn)
            rel = os.path.relpath(fp, source_dir).replace("\\", "/")
            if rel.startswith(".agents/rules/") or fn in ("GEMINI.md", "CLAUDE.md"):
                continue
            collected.append((rel, fp))

    def sort_key(item):
        rel = item[0]
        if rel == "README.md":
            return (0, rel)
        if "references/" in rel:
            return (1, rel)
        if rel.endswith("SKILL.md"):
            return (2, rel)
        if "templates/" in rel:
            return (3, rel)
        return (4, rel)

    collected.sort(key=sort_key)

    included = []
    os.makedirs(os.path.dirname(os.path.abspath(output_zip)), exist_ok=True)
    with zipfile.ZipFile(output_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        for idx, (rel, fp) in enumerate(collected, start=1):
            with open(fp, "r", encoding="utf-8") as f:
                txt = f.read()
            if strip_fm and rel.endswith(".md"):
                txt = strip_frontmatter(txt)
            dst_name = f"{idx:02d}_{sanitize_filename(rel)}"
            zf.writestr(dst_name, txt)
            included.append({"source": rel, "packed_as": dst_name, "bytes": len(txt.encode("utf-8"))})

    return {"status": "ok", "output_zip": output_zip, "count": len(included), "files": included}


def main() -> int:
    ap = argparse.ArgumentParser(description="Build a clean NotebookLM knowledge pack ZIP.")
    ap.add_argument("--source", required=True, help="Source plugin/project directory")
    ap.add_argument("--output", required=True, help="Output ZIP path")
    ap.add_argument("--keep-frontmatter", action="store_true", help="Keep YAML frontmatter instead of stripping")
    ap.add_argument("--json", action="store_true", help="Emit JSON summary")
    args = ap.parse_args()

    res = build_knowledge_pack(os.path.abspath(args.source), os.path.abspath(args.output), strip_fm=not args.keep_frontmatter)
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"Packed {res['count']} curated files into {res['output_zip']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
