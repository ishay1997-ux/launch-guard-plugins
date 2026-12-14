#!/usr/bin/env python3
"""Deterministic upstream intake script for delivery-tree-orchestrator v1.1 (Python 3 stdlib only).

Scans upstream outputs from:
  1. legal-compliance        -> compliance/ (privacy-manifest.json, gap/red-team/traceability MD docs)
  2. public-launch-readiness -> .launch-readiness/ (launch-manifest.json, public-launch-prd.md, prd-lint.json, launch-red-team-report.md)
  3. engineering-release-qa  -> .release-qa/ (release-manifest.json, release-readiness-report.md, report-lint.json, release-red-team-report.md)

Extracts ALL numbered IDs (REQ-PUB-XX, REL-QA-XX, LEG-*) AND normalizes unnumbered
legal-compliance gaps/red-team findings into deterministic LEG-GAP-XX IDs.
Writes:
  - <tree-dir>/upstream-intake.json (full normalized inventory + detected artifacts)
  - <tree-dir>/traceability.json    (required_source_ids enforced by verify-ticket-tree.py)
"""

import argparse
import datetime
import json
import os
import re

SEVERITY_ORDER = {"BLOCKER": 0, "P0": 1, "CRITICAL": 1, "HIGH": 2, "P1": 3, "MEDIUM": 4, "P2": 5, "LOW": 6}
SEVERITY_RE = re.compile(r"\b(BLOCKER|CRITICAL|P0|HIGH|P1|MEDIUM|P2|LOW)\b", re.I)
FILE_LINE_RE = re.compile(r"`?([A-Za-z0-9_./\\-]+\.[A-Za-z0-9]+(?::\d+)?)`?")
ID_PATTERNS = {
    "public-launch-readiness": re.compile(r"\b(REQ-PUB-\d+)\b"),
    "engineering-release-qa": re.compile(r"\b(REL-QA-\d+)\b"),
    "legal-compliance": re.compile(r"\b(LEG(?:-[A-Z]+)?-\d+)\b"),
}


def load_json_safe(path: str):
    if not os.path.isfile(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def normalize_severity(raw: str, default: str = "HIGH") -> str:
    if not raw:
        return default
    up = raw.strip().upper()
    if up in ("BLOCKER", "CRITICAL"):
        return "BLOCKER"
    if up in ("P0", "HIGH", "P1", "MEDIUM", "P2", "LOW"):
        return up
    if "חוסם" in raw or "קריטי" in raw:
        return "BLOCKER"
    if "גבוה" in raw or "חשוב" in raw:
        return "HIGH"
    if "בינוני" in raw:
        return "MEDIUM"
    if "נמוך" in raw:
        return "LOW"
    return default


def extract_severity_from_text(text: str, default: str = "HIGH") -> str:
    m = SEVERITY_RE.search(text)
    if m:
        return normalize_severity(m.group(1), default)
    return normalize_severity(text, default)


def extract_file_refs(text: str) -> list:
    refs = []
    for m in FILE_LINE_RE.finditer(text):
        cand = m.group(1)
        if cand.endswith((".md", ".json")) and (".launch-readiness" in cand or ".release-qa" in cand):
            continue
        if cand not in refs:
            refs.append(cand)
    return refs[:5]


def extract_numbered_from_markdown(md_path: str, plugin: str, id_re, default_sev: str) -> list:
    items = {}
    if not os.path.isfile(md_path):
        return []
    rel = os.path.basename(md_path)
    lines = open(md_path, "r", encoding="utf-8", errors="ignore").read().splitlines()
    for idx, line in enumerate(lines, start=1):
        for m in id_re.finditer(line):
            sid = m.group(1).upper()
            # Inspect the matching line + next 2 lines for severity and file:line context
            window = " ".join(lines[idx - 1 : min(len(lines), idx + 2)])
            sev = extract_severity_from_text(window, default_sev)
            refs = extract_file_refs(window)
            clean_summary = re.sub(r"[*_`#]+", "", line).strip()[:220]
            if sid not in items:
                items[sid] = {
                    "id": sid,
                    "source_plugin": plugin,
                    "severity": sev,
                    "source_file": rel,
                    "line": idx,
                    "file_refs": refs,
                    "summary": clean_summary,
                }
            else:
                # Keep higher severity if mentioned again with stronger priority
                if SEVERITY_ORDER.get(sev, 9) < SEVERITY_ORDER.get(items[sid]["severity"], 9):
                    items[sid]["severity"] = sev
                for r in refs:
                    if r not in items[sid]["file_refs"]:
                        items[sid]["file_refs"].append(r)
    return list(items.values())


def ingest_legal_compliance(project_root: str) -> tuple:
    comp_dir = os.path.join(project_root, "compliance")
    detected_files = []
    items = []
    seen_ids = set()

    if not os.path.isdir(comp_dir):
        return detected_files, items

    # 1. Inspect privacy-manifest.json for explicit gaps / blocking risks / red-team items
    manifest_p = os.path.join(comp_dir, "privacy-manifest.json")
    gap_counter = 1
    if os.path.isfile(manifest_p):
        detected_files.append("compliance/privacy-manifest.json")
        mdata = load_json_safe(manifest_p) or {}
        for key in ("gaps", "blocking_gaps", "compliance_gaps", "open_gaps", "findings", "action_items", "risks"):
            vals = mdata.get(key)
            if isinstance(vals, list):
                for entry in vals:
                    if isinstance(entry, dict):
                        raw_id = str(entry.get("id") or entry.get("gap_id") or "").strip().upper()
                        title = str(entry.get("title") or entry.get("summary") or entry.get("description") or entry.get("message") or "").strip()
                        sev = normalize_severity(str(entry.get("severity") or entry.get("priority") or ""), "HIGH" if "block" not in key else "BLOCKER")
                        if not raw_id:
                            raw_id = f"LEG-GAP-{gap_counter:02d}"
                            gap_counter += 1
                        if raw_id not in seen_ids:
                            seen_ids.add(raw_id)
                            items.append({
                                "id": raw_id,
                                "source_plugin": "legal-compliance",
                                "severity": sev,
                                "source_file": "compliance/privacy-manifest.json",
                                "file_refs": extract_file_refs(json.dumps(entry, ensure_ascii=False)),
                                "summary": title[:220] or f"Legal compliance gap from {key}",
                            })
                    elif isinstance(entry, str) and entry.strip():
                        m_id = ID_PATTERNS["legal-compliance"].search(entry)
                        raw_id = m_id.group(1).upper() if m_id else f"LEG-GAP-{gap_counter:02d}"
                        if not m_id:
                            gap_counter += 1
                        if raw_id not in seen_ids:
                            seen_ids.add(raw_id)
                            items.append({
                                "id": raw_id,
                                "source_plugin": "legal-compliance",
                                "severity": extract_severity_from_text(entry, "BLOCKER" if "block" in key else "HIGH"),
                                "source_file": "compliance/privacy-manifest.json",
                                "file_refs": extract_file_refs(entry),
                                "summary": entry.strip()[:220],
                            })

    # 2. Scan compliance/*.md (gap analysis, traceability, red-team reports)
    for fn in sorted(os.listdir(comp_dir)):
        fp = os.path.join(comp_dir, fn)
        if not os.path.isfile(fp) or not fn.endswith(".md"):
            continue
        low = fn.lower()
        if not any(tok in low for tok in ("gap", "red-team", "red_team", "trace", "audit", "summary", "action", "todo", "finding", "report")):
            continue
        rel = f"compliance/{fn}"
        detected_files.append(rel)

        # First collect explicit LEG-* IDs
        explicit = extract_numbered_from_markdown(fp, "legal-compliance", ID_PATTERNS["legal-compliance"], "HIGH")
        for it in explicit:
            it["source_file"] = rel
            if it["id"] not in seen_ids:
                seen_ids.add(it["id"])
                items.append(it)

        # Then normalize unnumbered BLOCKER/P0/HIGH/FAIL bullets in red-team or gap docs
        lines = open(fp, "r", encoding="utf-8", errors="ignore").read().splitlines()
        for idx, line in enumerate(lines, start=1):
            stripped = line.strip()
            if not (stripped.startswith(("-", "*", "1.", "2.", "3.", "4.", "5.", "6.", "7.", "8.", "9.")) or "| BLOCKER" in stripped.upper() or "| HIGH" in stripped.upper()):
                continue
            if ID_PATTERNS["legal-compliance"].search(stripped):
                continue
            if re.search(r"\b(BLOCKER|CRITICAL|P0|HIGH|FAIL|GAP)\b|חוסם|פער קריטי", stripped, re.I):
                raw_id = f"LEG-GAP-{gap_counter:02d}"
                gap_counter += 1
                sev = extract_severity_from_text(stripped, "HIGH")
                if re.search(r"\b(FAIL|BLOCKER|CRITICAL)\b|חוסם", stripped, re.I):
                    sev = "BLOCKER"
                seen_ids.add(raw_id)
                items.append({
                    "id": raw_id,
                    "source_plugin": "legal-compliance",
                    "severity": sev,
                    "source_file": rel,
                    "line": idx,
                    "file_refs": extract_file_refs(stripped),
                    "summary": re.sub(r"[*_`#]+", "", stripped).strip()[:220],
                })

    return sorted(set(detected_files)), items


def ingest_public_launch(project_root: str) -> tuple:
    ldir = os.path.join(project_root, ".launch-readiness")
    detected_files = []
    items_by_id = {}

    if not os.path.isdir(ldir):
        return detected_files, []

    for rel_name in ("launch-manifest.json", "public-launch-prd.md", "prd-lint.json", "launch-red-team-report.md", "widget-slot-status.json"):
        fp = os.path.join(ldir, rel_name)
        if os.path.isfile(fp):
            detected_files.append(f".launch-readiness/{rel_name}")

    prd_p = os.path.join(ldir, "public-launch-prd.md")
    for it in extract_numbered_from_markdown(prd_p, "public-launch-readiness", ID_PATTERNS["public-launch-readiness"], "P1"):
        it["source_file"] = ".launch-readiness/public-launch-prd.md"
        items_by_id[it["id"]] = it

    # Cross-check prd-lint.json so no REQ-PUB-XX is ever missed
    lint_data = load_json_safe(os.path.join(ldir, "prd-lint.json")) or {}
    for rid in lint_data.get("requirements", []):
        rid_u = str(rid).upper()
        if rid_u not in items_by_id:
            items_by_id[rid_u] = {
                "id": rid_u,
                "source_plugin": "public-launch-readiness",
                "severity": "P1",
                "source_file": ".launch-readiness/prd-lint.json",
                "file_refs": [],
                "summary": f"Requirement {rid_u} indexed by prd-lint.json",
            }

    return sorted(detected_files), sorted(items_by_id.values(), key=lambda x: x["id"])


def ingest_engineering_qa(project_root: str) -> tuple:
    qdir = os.path.join(project_root, ".release-qa")
    detected_files = []
    items_by_id = {}

    if not os.path.isdir(qdir):
        return detected_files, []

    for rel_name in ("release-manifest.json", "release-readiness-report.md", "report-lint.json", "release-red-team-report.md"):
        fp = os.path.join(qdir, rel_name)
        if os.path.isfile(fp):
            detected_files.append(f".release-qa/{rel_name}")

    rep_p = os.path.join(qdir, "release-readiness-report.md")
    for it in extract_numbered_from_markdown(rep_p, "engineering-release-qa", ID_PATTERNS["engineering-release-qa"], "HIGH"):
        it["source_file"] = ".release-qa/release-readiness-report.md"
        items_by_id[it["id"]] = it

    lint_data = load_json_safe(os.path.join(qdir, "report-lint.json")) or {}
    for fid in lint_data.get("findings", []):
        fid_u = str(fid).upper()
        if fid_u not in items_by_id:
            items_by_id[fid_u] = {
                "id": fid_u,
                "source_plugin": "engineering-release-qa",
                "severity": "HIGH",
                "source_file": ".release-qa/report-lint.json",
                "file_refs": [],
                "summary": f"Finding {fid_u} indexed by report-lint.json",
            }

    return sorted(detected_files), sorted(items_by_id.values(), key=lambda x: x["id"])


def ingest_all(project_root: str, tree_dir: str, write_outputs: bool = True) -> dict:
    leg_files, leg_items = ingest_legal_compliance(project_root)
    pub_files, pub_items = ingest_public_launch(project_root)
    qa_files, qa_items = ingest_engineering_qa(project_root)

    all_items = leg_items + pub_items + qa_items
    all_items.sort(key=lambda x: (SEVERITY_ORDER.get(x["severity"], 9), x["id"]))

    now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat()
    intake = {
        "schema_version": "1.1",
        "generated_at": now,
        "project_root": project_root,
        "upstream_plugins_detected": {
            "legal-compliance": {"detected": bool(leg_files), "files": leg_files, "item_count": len(leg_items)},
            "public-launch-readiness": {"detected": bool(pub_files), "files": pub_files, "item_count": len(pub_items)},
            "engineering-release-qa": {"detected": bool(qa_files), "files": qa_files, "item_count": len(qa_items)},
        },
        "total_items": len(all_items),
        "items": all_items,
    }

    # Merge into traceability.json preserving any existing product CAP-* items while enforcing all ingested IDs
    trace_path = os.path.join(tree_dir, "traceability.json")
    existing_trace = load_json_safe(trace_path) or {}
    existing_custom = []
    ingested_ids = {it["id"] for it in all_items}
    for old in existing_trace.get("required_source_ids", []):
        if isinstance(old, dict) and old.get("id") and old["id"] not in ingested_ids and old.get("source_plugin") == "product-custom":
            existing_custom.append(old)

    required_source_ids = [
        {
            "id": it["id"],
            "severity": it["severity"],
            "source_plugin": it["source_plugin"],
            "source_file": it["source_file"],
            "summary": it["summary"],
        }
        for it in all_items
    ] + existing_custom

    traceability = {
        "schema_version": "1.1",
        "generated_at": now,
        "ingested_from": ".delivery-tree/upstream-intake.json",
        "ingested_id_count": len(all_items),
        "required_source_ids": required_source_ids,
    }

    if write_outputs:
        os.makedirs(tree_dir, exist_ok=True)
        with open(os.path.join(tree_dir, "upstream-intake.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(intake, f, indent=2, ensure_ascii=False)
            f.write("\n")
        with open(trace_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(traceability, f, indent=2, ensure_ascii=False)
            f.write("\n")

    return intake


def main() -> int:
    ap = argparse.ArgumentParser(description="Deterministically ingest legal-compliance, public-launch-readiness, and engineering-release-qa outputs.")
    ap.add_argument("--project-root", default=".", help="Project root containing compliance/, .launch-readiness/, .release-qa/")
    ap.add_argument("--tree-dir", default="", help="Delivery tree directory (default: <project-root>/.delivery-tree)")
    ap.add_argument("--no-write", action="store_true", help="Do not write upstream-intake.json / traceability.json")
    ap.add_argument("--json", action="store_true", help="Emit JSON output")
    args = ap.parse_args()

    proj = os.path.abspath(args.project_root)
    tdir = os.path.abspath(args.tree_dir) if args.tree_dir else os.path.join(proj, ".delivery-tree")
    res = ingest_all(proj, tdir, write_outputs=not args.no_write)
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        det = res["upstream_plugins_detected"]
        print(
            f"Ingested {res['total_items']} items "
            f"(legal={det['legal-compliance']['item_count']}, "
            f"launch={det['public-launch-readiness']['item_count']}, "
            f"release-qa={det['engineering-release-qa']['item_count']})"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
