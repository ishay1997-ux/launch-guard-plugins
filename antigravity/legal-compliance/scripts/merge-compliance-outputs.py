#!/usr/bin/env python3
"""Deterministic Dual-Artifact merger for legal-compliance v11.0 (Python 3 stdlib only)."""

import argparse
import datetime
import json
import os

SCANNERS = [
    "pii-and-dataflow-scanner",
    "processors-and-ai-scanner",
    "consent-and-commerce-scanner",
    "security-regulations-scanner",
]


def load_json(path: str) -> dict:
    if not os.path.isfile(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def merge_compliance(comp_dir: str, output_path: str) -> dict:
    raw_dir = os.path.join(comp_dir, "raw")
    reports_dir = os.path.join(comp_dir, "reports")

    loaded = {}
    missing = []
    normalized_gaps = []
    seen_ids = set()
    seq = 1

    for name in SCANNERS:
        p = os.path.join(raw_dir, f"{name}.json")
        if os.path.isfile(p):
            data = load_json(p)
            loaded[name] = data
            for g in data.get("gaps", []):
                if not isinstance(g, dict):
                    continue
                gid = str(g.get("id") or "").strip().upper()
                if not gid or not gid.startswith("LEG-"):
                    gid = f"LEG-{seq:02d}"
                    seq += 1
                if gid in seen_ids:
                    gid = f"LEG-{seq:02d}"
                    seq += 1
                seen_ids.add(gid)
                normalized_gaps.append({
                    "id": gid,
                    "scanner": name,
                    "severity": str(g.get("severity") or "HIGH").upper(),
                    "law_reference": g.get("law_reference", ""),
                    "location": g.get("location", ""),
                    "title": g.get("title", ""),
                    "remediation": g.get("remediation", ""),
                })
        else:
            missing.append(name)

    md_reports = []
    if os.path.isdir(reports_dir):
        for fn in sorted(os.listdir(reports_dir)):
            if fn.endswith(".md"):
                fp = os.path.join(reports_dir, fn)
                md_reports.append({"agent": fn[:-3], "path": f"compliance/reports/{fn}", "bytes": os.path.getsize(fp)})

    manifest = {
        "schema_version": "11.0",
        "generated_at": datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat(),
        "merge_metadata": {"scanners_loaded": sorted(loaded.keys()), "scanners_missing": missing},
        "static_scan": load_json(os.path.join(raw_dir, "static-scan.json")),
        "narrative_reports": md_reports,
        "gaps": normalized_gaps,
        "scanners": loaded,
    }

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
        f.write("\n")
    return manifest


def main() -> int:
    ap = argparse.ArgumentParser(description="Merge legal-compliance raw JSON + MD index into privacy-manifest.json.")
    ap.add_argument("--compliance-dir", default="compliance")
    ap.add_argument("--output", default=None)
    args = ap.parse_args()
    out = args.output or os.path.join(args.compliance_dir, "privacy-manifest.json")
    m = merge_compliance(args.compliance_dir, out)
    print(
        f"Merged into {out} (loaded={len(m['merge_metadata']['scanners_loaded'])}, "
        f"gaps={len(m['gaps'])}, md_reports={len(m['narrative_reports'])})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
