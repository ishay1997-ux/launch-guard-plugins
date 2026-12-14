#!/usr/bin/env python3
"""Deterministic check for the generic accessibility widget slot & external path (Python 3 stdlib only)."""

import argparse
import json
import os


def parse_simple_yaml(path: str) -> dict:
    data = {}
    if not os.path.isfile(path):
        return data
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith("#") or ":" not in s:
                continue
            k, v = s.split(":", 1)
            k = k.strip()
            v = v.split("#", 1)[0].strip()
            if (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'")):
                v = v[1:-1]
            data[k] = v
    return data


def inspect_widget_slot(plugin_root: str, project_root: str = ".", context_yaml: str = "") -> dict:
    slot_dir = os.path.join(plugin_root, "assets", "accessibility-widget")
    spec_path = os.path.join(slot_dir, "WIDGET-SPEC.yaml")
    spec = parse_simple_yaml(spec_path)

    internal_files = []
    if os.path.isdir(slot_dir):
        for r, _, fns in os.walk(slot_dir):
            for fn in sorted(fns):
                if fn in ("WIDGET-SPEC.yaml", "INTEGRATION.md", ".gitkeep"):
                    continue
                fp = os.path.join(r, fn)
                internal_files.append(os.path.relpath(fp, slot_dir).replace("\\", "/"))

    ctx = parse_simple_yaml(context_yaml) if context_yaml else {}
    ext_path = ctx.get("accessibility_widget_path", "").strip()
    ext_exists = False
    if ext_path and ext_path.upper() != "N/A":
        ext_resolved = ext_path if os.path.isabs(ext_path) else os.path.abspath(os.path.join(project_root, ext_path))
        ext_exists = os.path.exists(ext_resolved)

    if internal_files:
        mode = "bundled_slot_ready"
        status = "READY"
        note = f"Found {len(internal_files)} widget asset file(s) inside plugin slot."
    elif ext_exists:
        mode = "external_path_ready"
        status = "READY"
        note = f"External accessibility_widget_path verified at {ext_path}."
    else:
        mode = "empty_slot"
        status = "EMPTY_SLOT"
        note = (
            "No generic accessibility widget files attached yet. Drop files into assets/accessibility-widget/ "
            "and set slot_status: ready in WIDGET-SPEC.yaml, or set accessibility_widget_path in launch-context.yaml."
        )

    return {
        "status": status,
        "mode": mode,
        "slot_dir": "assets/accessibility-widget",
        "spec_slot_status": spec.get("slot_status", "missing"),
        "widget_name": spec.get("widget_name", ""),
        "framework": spec.get("framework", ""),
        "bundled_files": internal_files,
        "external_path": ext_path,
        "external_exists": ext_exists,
        "note": note,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Inspect generic accessibility widget slot status.")
    ap.add_argument("--plugin-root", default=".", help="Root directory of public-launch-readiness plugin")
    ap.add_argument("--project-root", default=".", help="Target application project root")
    ap.add_argument("--context", default="", help="Optional path to .launch-readiness/launch-context.yaml")
    ap.add_argument("--output", default="", help="Optional JSON output file path")
    ap.add_argument("--json", action="store_true", help="Emit JSON to stdout")
    args = ap.parse_args()

    res = inspect_widget_slot(os.path.abspath(args.plugin_root), os.path.abspath(args.project_root), args.context)
    if args.output:
        os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
        with open(args.output, "w", encoding="utf-8", newline="\n") as f:
            json.dump(res, f, indent=2, ensure_ascii=False)
            f.write("\n")
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"Widget Slot: {res['status']} ({res['mode']}) — {res['note']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
