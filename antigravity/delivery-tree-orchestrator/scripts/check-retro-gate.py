#!/usr/bin/env python3
"""Deterministic BMAD-inspired Step-Based Epic Retrospective Gate (Python 3 stdlib only).

Blocks opening Epic E0(X+1) until Epic E0X has a completed 4-step incremental retrospective,
verbatim ID verification, an ACCEPTED verdict, and next-epic action items.
"""

import argparse
import json
import os
import re

REQUIRED_STEPS = [
    "step-1-discovery-and-trace",
    "step-2-review-triage",
    "step-3-verification-and-verdict",
    "step-4-next-epic-actions",
]


def parse_retro_frontmatter(md_path: str) -> tuple:
    txt = open(md_path, encoding="utf-8").read()
    if not txt.startswith("---\n") or "\n---\n" not in txt:
        return {}, ["retrospective.md missing YAML frontmatter (must track stepsCompleted for resumability)"]
    fm_block = txt.split("\n---\n", 1)[0][4:]
    steps = []
    meta = {}
    in_steps = False
    for line in fm_block.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith("stepsCompleted:"):
            in_steps = True
            inline = s.split(":", 1)[1].strip()
            if inline.startswith("[") and inline.endswith("]"):
                steps.extend([x.strip().strip("\"'") for x in inline[1:-1].split(",") if x.strip()])
                in_steps = False
            continue
        if in_steps and s.startswith("- "):
            steps.append(s[2:].strip().strip("\"'"))
            continue
        in_steps = False
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip("\"'")
    meta["stepsCompleted"] = steps
    return meta, []


def check_retro(epic_dir: str) -> dict:
    issues = []
    warnings = []

    if not os.path.isdir(epic_dir):
        return {"verdict": "FAIL", "issues": [f"Epic directory not found: {epic_dir}"], "warnings": []}

    # 1. Verify all tickets in this epic are DONE (or explicitly DEFERRED_WITH_SIGNOFF)
    tdir = os.path.join(epic_dir, "tickets")
    unfinished = []
    if os.path.isdir(tdir):
        for fn in sorted(os.listdir(tdir)):
            if fn.endswith(".json"):
                t = json.load(open(os.path.join(tdir, fn), encoding="utf-8"))
                st = t.get("status", "PENDING")
                if st not in ("DONE", "DEFERRED_WITH_SIGNOFF"):
                    unfinished.append(f"{t.get('ticket_id', fn)}={st}")
    if unfinished:
        issues.append(f"Epic has unfinished tickets before retrospective closure: {unfinished}")

    # 2. Verify incremental retrospective.md + stepsCompleted
    rmd = os.path.join(epic_dir, "retrospective.md")
    rjson = os.path.join(epic_dir, "retrospective.json")
    if not os.path.isfile(rmd):
        issues.append(f"Missing incremental retrospective.md in {epic_dir}")
    else:
        meta, fm_errs = parse_retro_frontmatter(rmd)
        issues.extend(fm_errs)
        completed = set(meta.get("stepsCompleted", []))
        missing_steps = [s for s in REQUIRED_STEPS if s not in completed]
        if missing_steps:
            issues.append(f"retrospective.md incomplete — missing stepsCompleted entries: {missing_steps}")

    # 3. Verify retrospective.json verdict & next-epic feed-forward
    verdict_val = None
    if not os.path.isfile(rjson):
        issues.append(f"Missing retrospective.json in {epic_dir}")
    else:
        rdata = json.load(open(rjson, encoding="utf-8"))
        verdict_val = rdata.get("epic_verdict")
        if verdict_val not in ("ACCEPTED", "ACCEPTED_WITH_FOLLOWUPS"):
            issues.append(f"Epic verdict is '{verdict_val}' — cannot unlock next epic until ACCEPTED or ACCEPTED_WITH_FOLLOWUPS")
        if not isinstance(rdata.get("verified_source_ids"), list) or not rdata.get("verified_source_ids"):
            issues.append("retrospective.json must list verbatim verified_source_ids traced through this epic")
        if not isinstance(rdata.get("next_epic_adjustments"), list):
            issues.append("retrospective.json must include 'next_epic_adjustments' list (empty list allowed only if explicitly verified)")
        if not rdata.get("process_lessons"):
            warnings.append("retrospective.json has empty process_lessons — capture at least one reusable lesson")

    return {
        "verdict": "PASS" if not issues else "FAIL",
        "epic_dir": epic_dir,
        "epic_verdict": verdict_val,
        "issues": issues,
        "warnings": warnings,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify BMAD-style step-based epic retrospective before unlocking next epic.")
    ap.add_argument("--epic-dir", required=True)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    res = check_retro(os.path.abspath(args.epic_dir))
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"Retrospective Gate: {res['verdict']} (epic_verdict={res['epic_verdict']}, issues={len(res['issues'])})")
    return 0 if res["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
