#!/usr/bin/env python3
"""Deterministic static launch-readiness scanner for HTML/JSX/TSX/CSS/public assets (Python 3 stdlib only)."""

import argparse
import datetime
import json
import os
import re

SKIP_DIRS = {".git", "node_modules", "dist", "build", ".next", ".nuxt", ".venv", "__pycache__", ".launch-readiness", "compliance", ".plugin-builder"}
CODE_EXTS = {".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte", ".astro"}
STYLE_EXTS = {".css", ".scss", ".sass", ".less"}

PHYSICAL_CSS_RE = re.compile(r"\b(margin-left|margin-right|padding-left|padding-right|text-align\s*:\s*(?:left|right)|float\s*:\s*(?:left|right))\b", re.I)
IMG_TAG_RE = re.compile(r"<img\b[^>]*>", re.I | re.S)
OG_TAG_RE = re.compile(r"""<meta\b[^>]*(?:property|name)\s*=\s*["'](og:[^"']+|twitter:[^"']+|description)["'][^>]*>""", re.I)
CONTENT_ATTR_RE = re.compile(r"""content\s*=\s*["']([^"']*)["']""", re.I)
PASTE_BLOCK_RE = re.compile(r"""onPaste\s*=\s*\{[^}]*preventDefault|onpaste\s*=\s*["'][^"']*return\s+false""", re.I)
A11Y_LINK_RE = re.compile(r"(accessibility|נגישות|הצהרת נגישות)", re.I)


def scan_project(scope_root: str) -> dict:
    findings = {
        "schema_version": "2.0",
        "generated_at": datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat(),
        "scope_root": scope_root,
        "files_scanned": 0,
        "html_rtl_lang": {"html_files": [], "has_dir_rtl": False, "has_lang_he": False, "bdi_tag_count": 0},
        "open_graph_and_meta": {"tags_found": [], "og_image_issues": [], "has_canonical": False},
        "seo_public_files": {"robots_txt": False, "sitemap_xml": False, "web_manifest": False},
        "accessibility_signals": {
            "images_missing_alt": [],
            "paste_blocking_detected": [],
            "has_prefers_reduced_motion": False,
            "has_main_landmark": False,
            "accessibility_link_mentions": 0,
        },
        "rtl_css_physical_properties": [],
    }

    for root, dirs, files in os.walk(scope_root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for fn in sorted(files):
            fp = os.path.join(root, fn)
            rel = os.path.relpath(fp, scope_root).replace("\\", "/")
            lower = fn.lower()

            if lower == "robots.txt":
                findings["seo_public_files"]["robots_txt"] = True
            elif lower == "sitemap.xml":
                findings["seo_public_files"]["sitemap_xml"] = True
            elif lower in ("manifest.json", "site.webmanifest"):
                findings["seo_public_files"]["web_manifest"] = True

            ext = os.path.splitext(lower)[1]
            if ext not in CODE_EXTS and ext not in STYLE_EXTS:
                continue

            try:
                with open(fp, "r", encoding="utf-8", errors="ignore") as f:
                    txt = f.read()
            except Exception:
                continue

            findings["files_scanned"] += 1

            if ext in (".html", ".htm"):
                findings["html_rtl_lang"]["html_files"].append(rel)
                if re.search(r"""<html\b[^>]*\bdir\s*=\s*["']rtl["']""", txt, re.I):
                    findings["html_rtl_lang"]["has_dir_rtl"] = True
                if re.search(r"""<html\b[^>]*\blang\s*=\s*["']he""", txt, re.I):
                    findings["html_rtl_lang"]["has_lang_he"] = True

            if ext in CODE_EXTS:
                findings["html_rtl_lang"]["bdi_tag_count"] += len(re.findall(r"<bdi\b", txt, re.I))
                if re.search(r"""<main\b|role\s*=\s*["']main["']""", txt, re.I):
                    findings["accessibility_signals"]["has_main_landmark"] = True
                if re.search(r"""rel\s*=\s*["']canonical["']""", txt, re.I):
                    findings["open_graph_and_meta"]["has_canonical"] = True
                if A11Y_LINK_RE.search(txt):
                    findings["accessibility_signals"]["accessibility_link_mentions"] += 1

                for m in OG_TAG_RE.finditer(txt):
                    tag_str = m.group(0)
                    prop = m.group(1).lower()
                    cm = CONTENT_ATTR_RE.search(tag_str)
                    val = cm.group(1) if cm else ""
                    findings["open_graph_and_meta"]["tags_found"].append({"file": rel, "tag": prop, "content": val})
                    if prop == "og:image":
                        if val and not val.lower().startswith("https://"):
                            findings["open_graph_and_meta"]["og_image_issues"].append(f"{rel}: og:image must be an absolute HTTPS URL (found '{val}')")
                        if val.lower().split("?")[0].endswith(".svg"):
                            findings["open_graph_and_meta"]["og_image_issues"].append(f"{rel}: og:image uses .svg (ignored by WhatsApp; use JPG/PNG)")

                for m in IMG_TAG_RE.finditer(txt):
                    tag_str = m.group(0)
                    if not re.search(r"\balt\s*=", tag_str, re.I):
                        line_no = txt[:m.start()].count("\n") + 1
                        findings["accessibility_signals"]["images_missing_alt"].append(f"{rel}:{line_no}")

                for m in PASTE_BLOCK_RE.finditer(txt):
                    line_no = txt[:m.start()].count("\n") + 1
                    findings["accessibility_signals"]["paste_blocking_detected"].append(f"{rel}:{line_no}")

            if ext in STYLE_EXTS or ext in CODE_EXTS:
                if "prefers-reduced-motion" in txt:
                    findings["accessibility_signals"]["has_prefers_reduced_motion"] = True
                if ext in STYLE_EXTS:
                    for idx, line in enumerate(txt.splitlines(), start=1):
                        pm = PHYSICAL_CSS_RE.search(line)
                        if pm:
                            findings["rtl_css_physical_properties"].append(f"{rel}:{idx}:{pm.group(1)}")

    return findings


def main() -> int:
    ap = argparse.ArgumentParser(description="Static launch-readiness code scanner (HTML/JSX/TSX/CSS).")
    ap.add_argument("--scope", default=".", help="Project root to scan")
    ap.add_argument("--output", default="", help="Optional JSON output path")
    ap.add_argument("--json", action="store_true", help="Print JSON to stdout")
    args = ap.parse_args()

    res = scan_project(os.path.abspath(args.scope))
    if args.output:
        os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
        with open(args.output, "w", encoding="utf-8", newline="\n") as f:
            json.dump(res, f, indent=2, ensure_ascii=False)
            f.write("\n")
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(
            f"Scanned {res['files_scanned']} files | og_issues={len(res['open_graph_and_meta']['og_image_issues'])} "
            f"| missing_alt={len(res['accessibility_signals']['images_missing_alt'])} "
            f"| physical_css={len(res['rtl_css_physical_properties'])}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
