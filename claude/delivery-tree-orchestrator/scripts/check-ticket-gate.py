#!/usr/bin/env python3
"""Deterministic 'Builder Never Reviews' ticket gate & anti-infinite-loop verifier (stdlib only)."""

import argparse
import json
import os


def check_ticket(ticket_json_path: str) -> dict:
    issues = []
    warnings = []

    if not os.path.isfile(ticket_json_path):
        return {"verdict": "FAIL", "issues": [f"Ticket JSON not found: {ticket_json_path}"], "warnings": []}

    t = json.load(open(ticket_json_path, encoding="utf-8"))
    tid = t.get("ticket_id", "UNKNOWN")
    builder = t.get("builder_agent", "dev-ticket-builder")
    required_reviewers = t.get("reviewers", [])
    allowed_files = {p.replace("\\", "/").strip("/") for p in t.get("allowed_files", [])}
    reviews_dir = os.path.join(os.path.dirname(os.path.abspath(ticket_json_path)), "reviews")

    # 1. Handoff check
    handoff_json = os.path.join(reviews_dir, f"{tid}-handoff.json")
    handoff_md = os.path.join(reviews_dir, f"{tid}-handoff.md")
    if not os.path.isfile(handoff_md):
        issues.append(f"{tid}: missing builder handoff Markdown ({handoff_md})")
    if not os.path.isfile(handoff_json):
        issues.append(f"{tid}: missing builder handoff JSON ({handoff_json})")
    else:
        h = json.load(open(handoff_json, encoding="utf-8"))
        if h.get("verify_exit_code") != 0:
            issues.append(f"{tid}: builder verify_cmd did not exit 0 (got {h.get('verify_exit_code')})")
        changed = [p.replace("\\", "/").strip("/") for p in h.get("changed_files", [])]
        out_of_bounds = [p for p in changed if p not in allowed_files]
        if out_of_bounds:
            issues.append(f"{tid}: builder modified files outside allowed_files: {out_of_bounds}")
        fix_rounds = int(h.get("fix_rounds", 0))
        if fix_rounds > 2:
            return {
                "verdict": "ESCALATED_TO_HUMAN",
                "ticket_id": tid,
                "issues": [f"{tid}: exceeded maximum 2 fix rounds ({fix_rounds}) — escalate to human to prevent infinite loop"],
                "warnings": warnings,
            }

    # 2. Verify all 1..3 assigned Read-Only reviewers passed AND reviewer != builder
    passed_reviewers = []
    for idx, req_rev in enumerate(required_reviewers, start=1):
        rjson = os.path.join(reviews_dir, f"{tid}-review-{idx}.json")
        rmd = os.path.join(reviews_dir, f"{tid}-review-{idx}.md")
        if not os.path.isfile(rmd) or not os.path.isfile(rjson):
            issues.append(f"{tid}: missing review artifact #{idx} for required reviewer '{req_rev}'")
            continue
        rdata = json.load(open(rjson, encoding="utf-8"))
        actual_rev = rdata.get("reviewer_agent", "")
        if actual_rev == builder:
            issues.append(f"{tid}: VIOLATION — builder '{builder}' reviewed own ticket in review #{idx}")
        if actual_rev != req_rev:
            issues.append(f"{tid}: review #{idx} expected '{req_rev}' but got '{actual_rev}'")
        verdict = rdata.get("verdict", "")
        if verdict != "PASS":
            issues.append(f"{tid}: review #{idx} ({req_rev}) verdict is '{verdict}' (expected PASS)")
        else:
            passed_reviewers.append(req_rev)

    return {
        "verdict": "PASS" if not issues else "FAIL",
        "ticket_id": tid,
        "required_reviewers": required_reviewers,
        "passed_reviewers": passed_reviewers,
        "issues": issues,
        "warnings": warnings,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify builder handoff, file ownership, and 1..3 independent PASS reviews.")
    ap.add_argument("--ticket-json", required=True)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    res = check_ticket(os.path.abspath(args.ticket_json))
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"Ticket Gate ({res.get('ticket_id')}): {res['verdict']} (issues={len(res['issues'])})")
    return 0 if res["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
