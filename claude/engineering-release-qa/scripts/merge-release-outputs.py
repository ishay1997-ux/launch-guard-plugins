#!/usr/bin/env python3
"""Deterministic Dual-Artifact merger for engineering-release-qa v1.0 (Python 3 stdlib only)."""

import argparse
import datetime
import json
import os

SCANNERS = [
    "architecture-and-quality-scanner",
    "test-coverage-scanner",
    "appsec-and-data-scanner",
    "performance-and-ops-scanner",
]


def load_json(path: str) -> dict:
    if not os.path.isfile(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def merge_release(qa_dir: str, output_path: str) -> dict:
    raw_dir = os.path.join(qa_dir, "raw")
    reports_dir = os.path.join(qa_dir, "reports")

    loaded = {}
    missing = []
    for name in SCANNERS:
        p = os.path.join(raw_dir, f"{name}.json")
        if os.path.isfile(p):
            loaded[name] = load_json(p)
        else:
            missing.append(name)

    md_reports = []
    if os.path.isdir(reports_dir):
        for fn in sorted(os.listdir(reports_dir)):
            if fn.endswith(".md"):
                fp = os.path.join(reports_dir, fn)
                md_reports.append({"agent": fn[:-3], "path": f".release-qa/reports/{fn}", "bytes": os.path.getsize(fp)})

    manifest = {
        "schema_version": "1.0",
        "generated_at": datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat(),
        "merge_metadata": {"scanners_loaded": sorted(loaded.keys()), "scanners_missing": missing},
        "static_scan": load_json(os.path.join(raw_dir, "static-scan.json")),
        "narrative_reports": md_reports,
        "scanners": loaded,
    }

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
        f.write("\n")
    return manifest


def main() -> int:
    ap = argparse.ArgumentParser(description="Merge engineering-release-qa raw JSON + MD index.")
    ap.add_argument("--qa-dir", default=".release-qa")
    ap.add_argument("--output", default=None)
    args = ap.parse_args()
    out = args.output or os.path.join(args.qa_dir, "release-manifest.json")
    m = merge_release(args.qa_dir, out)
    print(
        f"Merged into {out} (loaded={len(m['merge_metadata']['scanners_loaded'])}, "
        f"missing={len(m['merge_metadata']['scanners_missing'])}, md_reports={len(m['narrative_reports'])})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
