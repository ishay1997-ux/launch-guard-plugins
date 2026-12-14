#!/usr/bin/env python3
"""Deterministic Dual-Artifact merger for .plugin-builder workspace (Python 3 stdlib only)."""

import argparse
import datetime
import json
import os


def merge_workspace(ws_dir: str, output_path: str) -> dict:
    raw_dir = os.path.join(ws_dir, "raw")
    reports_dir = os.path.join(ws_dir, "reports")

    raw_data = {}
    if os.path.isdir(raw_dir):
        for fn in sorted(os.listdir(raw_dir)):
            if fn.endswith(".json"):
                with open(os.path.join(raw_dir, fn), "r", encoding="utf-8") as f:
                    raw_data[fn[:-5]] = json.load(f)

    reports = []
    if os.path.isdir(reports_dir):
        for fn in sorted(os.listdir(reports_dir)):
            if fn.endswith(".md"):
                fp = os.path.join(reports_dir, fn)
                reports.append({"agent": fn[:-3], "path": f".plugin-builder/reports/{fn}", "bytes": os.path.getsize(fp)})

    manifest = {
        "schema_version": "4.0",
        "generated_at": datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat(),
        "raw_artifacts_loaded": sorted(raw_data.keys()),
        "narrative_reports": reports,
        "artifacts": raw_data,
    }
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
        f.write("\n")
    return manifest


def main() -> int:
    ap = argparse.ArgumentParser(description="Merge .plugin-builder raw JSON + MD report index.")
    ap.add_argument("--workspace", default=".plugin-builder")
    ap.add_argument("--output", default=None)
    args = ap.parse_args()
    out = args.output or os.path.join(args.workspace, "builder-manifest.json")
    m = merge_workspace(args.workspace, out)
    print(f"Merged into {out} (raw={len(m['raw_artifacts_loaded'])}, reports={len(m['narrative_reports'])})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
