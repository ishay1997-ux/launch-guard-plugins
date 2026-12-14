#!/usr/bin/env python3
"""9-check deterministic self-test suite for delivery-tree-orchestrator v1.1 (Python 3 stdlib only)."""

import argparse
import json
import os
import subprocess
import sys
import tempfile


def run_tests(root: str) -> dict:
    checks = []

    def add(cid: str, ok: bool, detail: str):
        checks.append({"id": cid, "status": "PASS" if ok else "FAIL", "detail": detail})

    is_claude = os.path.isfile(os.path.join(root, ".claude-plugin", "plugin.json"))
    ingest_py = os.path.join(root, "scripts", "ingest-upstream-outputs.py")
    spec_lint = os.path.join(root, "scripts", "spec-lint.py")
    tree_ver = os.path.join(root, "scripts", "verify-ticket-tree.py")
    ticket_gate = os.path.join(root, "scripts", "check-ticket-gate.py")
    retro_gate = os.path.join(root, "scripts", "check-retro-gate.py")
    block_sh = os.path.join(root, "hooks", "block-secrets.sh")
    hygiene_sh = os.path.join(root, "hooks", "check-tree-hygiene.sh")

    # DT-01: Manifests, JSON, YAML frontmatter & clean Claude namespace
    json_errs, fm_errs = [], []
    for r, dirs, fns in os.walk(root):
        rel_r = os.path.relpath(r, root).replace("\\", "/")
        if rel_r.startswith("tests/fixtures"):
            continue
        dirs[:] = sorted(d for d in dirs if d not in (".git", "__pycache__"))
        for fn in sorted(fns):
            fp = os.path.join(r, fn)
            rel = os.path.relpath(fp, root).replace("\\", "/")
            if fn.endswith(".json"):
                try:
                    json.load(open(fp, encoding="utf-8"))
                except Exception as e:
                    json_errs.append(f"{rel}: {e}")
            elif fn.endswith(".md") and (fn == "SKILL.md" or rel.startswith("agents/") or rel.startswith(".agents/rules/")):
                txt = open(fp, encoding="utf-8").read()
                if not txt.startswith("---\n") or "\n---\n" not in txt:
                    fm_errs.append(f"{rel}: missing frontmatter")
    no_dup = not (is_claude and os.path.isdir(os.path.join(root, "skills", "delivery-tree-orchestrator")))
    add("DT-01-MANIFESTS-AND-YAML", not json_errs and not fm_errs and no_dup,
        "All JSON/YAML valid and clean namespace" if (not json_errs and not fm_errs and no_dup) else f"json={json_errs} fm={fm_errs}")

    # DT-02: EARS Spec Linter
    good_t = os.path.join(root, "tests", "fixtures", "good-tree", "epics", "E01-auth-hardening", "tickets", "E01-T01-rate-limit.md")
    bad_t = os.path.join(root, "tests", "fixtures", "bad-ticket.md")
    pg = subprocess.run([sys.executable, spec_lint, "--file", good_t, "--type", "ticket", "--json"], text=True, capture_output=True)
    pb = subprocess.run([sys.executable, spec_lint, "--file", bad_t, "--type", "ticket", "--json"], text=True, capture_output=True)
    add("DT-02-EARS-SPEC-LINTER", pg.returncode == 0 and pb.returncode != 0,
        f"good_rc={pg.returncode}, bad_rc={pb.returncode}")

    # DT-03: Ticket Tree DAG + File collisions + DB serialization + Orphaned BLOCKER
    good_tree = os.path.join(root, "tests", "fixtures", "good-tree")
    p3_ok = subprocess.run([sys.executable, tree_ver, "--tree-dir", good_tree, "--no-write", "--json"], text=True, capture_output=True)
    r3_ok = json.loads(p3_ok.stdout) if p3_ok.stdout.strip() else {}
    bad_tree = os.path.join(root, "tests", "fixtures", "bad-tree")
    p3_bad = subprocess.run([sys.executable, tree_ver, "--tree-dir", bad_tree, "--no-write", "--json"], text=True, capture_output=True)
    r3_bad = json.loads(p3_bad.stdout) if p3_bad.stdout.strip() else {}
    bad_joined = " | ".join(r3_bad.get("issues", []))
    ok3 = (
        p3_ok.returncode == 0
        and len(r3_ok.get("waves", [])) == 2
        and p3_bad.returncode != 0
        and "parallel file collision" in bad_joined
        and "must be 'serialized_db'" in bad_joined
        and "Orphaned high-priority source_id" in bad_joined
    )
    add("DT-03-TREE-DAG-COLLISION-TRACE", ok3,
        f"good_waves={len(r3_ok.get('waves', []))}, bad_issues={len(r3_bad.get('issues', []))}")

    # DT-04: Builder-Never-Reviews Ticket Gate
    t_ok_json = os.path.join(good_tree, "epics", "E01-auth-hardening", "tickets", "E01-T01.json")
    p4_ok = subprocess.run([sys.executable, ticket_gate, "--ticket-json", t_ok_json, "--json"], text=True, capture_output=True)
    with tempfile.TemporaryDirectory() as tmp:
        tdir = os.path.join(tmp, "tickets")
        rdir = os.path.join(tdir, "reviews")
        os.makedirs(rdir, exist_ok=True)
        tj = os.path.join(tdir, "E01-T99.json")
        json.dump({
            "ticket_id": "E01-T99", "epic_id": "E01", "allowed_files": ["src/a.ts"],
            "builder_agent": "dev-ticket-builder", "reviewer_tier": 1, "reviewers": ["code-and-spec-reviewer"], "status": "IN_REVIEW"
        }, open(tj, "w"))
        open(os.path.join(rdir, "E01-T99-handoff.md"), "w").write("# Handoff\n")
        json.dump({"verify_exit_code": 0, "changed_files": ["src/a.ts", "src/secret-other.ts"], "fix_rounds": 1}, open(os.path.join(rdir, "E01-T99-handoff.json"), "w"))
        open(os.path.join(rdir, "E01-T99-review-1.md"), "w").write("# Review\n")
        json.dump({"reviewer_agent": "dev-ticket-builder", "verdict": "PASS"}, open(os.path.join(rdir, "E01-T99-review-1.json"), "w"))
        p4_viol = subprocess.run([sys.executable, ticket_gate, "--ticket-json", tj, "--json"], text=True, capture_output=True)
        r4_viol = json.loads(p4_viol.stdout)
        json.dump({"verify_exit_code": 0, "changed_files": ["src/a.ts"], "fix_rounds": 3}, open(os.path.join(rdir, "E01-T99-handoff.json"), "w"))
        p4_esc = subprocess.run([sys.executable, ticket_gate, "--ticket-json", tj, "--json"], text=True, capture_output=True)
        r4_esc = json.loads(p4_esc.stdout)
    v_str = " | ".join(r4_viol.get("issues", []))
    ok4 = p4_ok.returncode == 0 and "outside allowed_files" in v_str and "reviewed own ticket" in v_str and r4_esc.get("verdict") == "ESCALATED_TO_HUMAN"
    add("DT-04-BUILDER-REVIEWER-GATE", ok4, "Valid 2-reviewer PASS; caught out-of-bounds, self-review, and >2 fix-round escalation")

    # DT-05: Step-Based Incremental Retrospective Gate
    good_epic = os.path.join(good_tree, "epics", "E01-auth-hardening")
    p5_ok = subprocess.run([sys.executable, retro_gate, "--epic-dir", good_epic, "--json"], text=True, capture_output=True)
    with tempfile.TemporaryDirectory() as tmp:
        ep = os.path.join(tmp, "E02-incomplete")
        os.makedirs(os.path.join(ep, "tickets"), exist_ok=True)
        json.dump({"ticket_id": "E02-T01", "status": "IN_PROGRESS"}, open(os.path.join(ep, "tickets", "E02-T01.json"), "w"))
        open(os.path.join(ep, "retrospective.md"), "w").write("---\nepic_id: E02\nstepsCompleted:\n  - step-1-discovery-and-trace\n---\n# Partial\n")
        json.dump({"epic_verdict": "REOPEN_REQUIRED", "verified_source_ids": [], "next_epic_adjustments": []}, open(os.path.join(ep, "retrospective.json"), "w"))
        p5_bad = subprocess.run([sys.executable, retro_gate, "--epic-dir", ep, "--json"], text=True, capture_output=True)
        r5_bad = json.loads(p5_bad.stdout)
    b5 = " | ".join(r5_bad.get("issues", []))
    ok5 = p5_ok.returncode == 0 and p5_bad.returncode != 0 and "missing stepsCompleted" in b5 and "unfinished tickets" in b5 and "REOPEN_REQUIRED" in b5
    add("DT-05-STEP-RETROSPECTIVE-GATE", ok5, f"good_rc={p5_ok.returncode}, bad caught {len(r5_bad.get('issues', []))} retro gate violations")

    # DT-06: Secret hook cross-platform POSIX + Windows
    sec_ok = True
    for bad in ({"tool_input": {"file_path": ".env"}}, {"tool_input": {"TargetFile": r"C:\app\.env.production"}}, {"tool_input": {"path": "secrets/prod.key"}}):
        pr = subprocess.run(["bash", block_sh], input=json.dumps(bad), text=True, capture_output=True)
        if is_claude:
            if not (pr.returncode == 2 and "BLOCK" in pr.stderr and pr.stdout.strip() == ""):
                sec_ok = False
        else:
            try:
                j = json.loads(pr.stdout.strip())
                if not (pr.returncode == 0 and j.get("decision") == "deny"):
                    sec_ok = False
            except Exception:
                sec_ok = False
    for good in ({"tool_input": {"file_path": ".env.example"}}, {"tool_input": {"TargetFile": r"C:\app\.delivery-tree\00-master-prd.md"}}):
        pr = subprocess.run(["bash", block_sh], input=json.dumps(good), text=True, capture_output=True)
        if not (pr.returncode == 0 and pr.stdout.strip() == "" and pr.stderr.strip() == ""):
            sec_ok = False
    add("DT-06-SECRET-HOOK", sec_ok, "Blocked POSIX+Windows secrets and allowed .env.example and delivery-tree docs")

    # DT-07: Tree hygiene hook
    ph1 = subprocess.run(["bash", hygiene_sh], input=json.dumps({"tool_input": {"TargetFile": r"C:\proj\.delivery-tree\epics\E01-auth\retrospective.md"}}), text=True, capture_output=True)
    ph2 = subprocess.run(["bash", hygiene_sh], input=json.dumps({"tool_input": {"file_path": "src/utils/math.ts"}}), text=True, capture_output=True)
    ok7 = ph1.returncode == 0 and "GATE" in ph1.stderr and ph1.stdout.strip() == "" and ph2.stderr.strip() == ""
    add("DT-07-TREE-HYGIENE-HOOK", ok7, "Alerts via stderr only on delivery-tree docs, silent on normal code")

    # DT-08: All 10 personas present + 5 Read-Only enforced
    expected_ro = {"code-and-spec-reviewer.md", "security-and-data-reviewer.md", "ux-compliance-reviewer.md", "adversarial-red-team.md", "delivery-standards-researcher.md"}
    agents_dir = os.path.join(root, "agents")
    present = set(os.listdir(agents_dir)) if os.path.isdir(agents_dir) else set()
    ro_ok = expected_ro <= present and len(present) == 10
    for fn in sorted(expected_ro):
        txt = open(os.path.join(agents_dir, fn), encoding="utf-8").read()
        fm = txt.split("\n---\n", 1)[0]
        if is_claude:
            if "disallowedTools:" not in fm or "Write" not in fm.split("disallowedTools:")[1].splitlines()[0]:
                ro_ok = False
        else:
            if "commandExecutionPolicy: off" not in fm or "write_to_file" in fm:
                ro_ok = False
    add("DT-08-PERSONA-ROSTER-AND-RO-ENFORCEMENT", ro_ok, f"All {len(present)} personas present; all 5 reviewers/researcher strictly Read-Only")

    # DT-09: End-to-End Upstream Intake from ALL 3 plugins -> traceability -> verify-ticket-tree integrity!
    with tempfile.TemporaryDirectory() as tmp:
        # 1. legal-compliance outputs (privacy-manifest.json + red-team-report.md with explicit & unnumbered gaps)
        os.makedirs(os.path.join(tmp, "compliance"), exist_ok=True)
        json.dump({
            "blocking_gaps": [{"title": "Missing Clickwrap consent checkbox on signup (src/pages/Signup.tsx:42)", "severity": "BLOCKER"}]
        }, open(os.path.join(tmp, "compliance", "privacy-manifest.json"), "w"))
        open(os.path.join(tmp, "compliance", "red-team-report.md"), "w", encoding="utf-8").write(
            "# Legal Red-Team\n- **LEG-01** (`HIGH`): Add account deletion endpoint.\n- BLOCKER: Analytics tracker fires before cookie consent (`src/analytics.ts:12`).\n"
        )
        # 2. public-launch-readiness outputs
        os.makedirs(os.path.join(tmp, ".launch-readiness"), exist_ok=True)
        json.dump({"schema_version": "2.0"}, open(os.path.join(tmp, ".launch-readiness", "launch-manifest.json"), "w"))
        open(os.path.join(tmp, ".launch-readiness", "public-launch-prd.md"), "w", encoding="utf-8").write(
            "# PRD\n- **REQ-PUB-01** (`P0`, `index.html:8`): Fix `og:image` to HTTPS PNG.\n- **REQ-PUB-02** (`P2`, `src/Footer.tsx:5`): Polish footer spacing.\n"
        )
        # 3. engineering-release-qa outputs
        os.makedirs(os.path.join(tmp, ".release-qa"), exist_ok=True)
        json.dump({"schema_version": "1.0"}, open(os.path.join(tmp, ".release-qa", "release-manifest.json"), "w"))
        open(os.path.join(tmp, ".release-qa", "release-readiness-report.md"), "w", encoding="utf-8").write(
            "# Release QA\n- **REL-QA-01** (`BLOCKER`, `src/api/signup.ts:19`): Add Turnstile + Rate Limiting (`429`).\n"
        )

        # Run deterministic ingest script
        tdir = os.path.join(tmp, ".delivery-tree")
        pi = subprocess.run([sys.executable, ingest_py, "--project-root", tmp, "--tree-dir", tdir, "--json"], text=True, capture_output=True)
        ri = json.loads(pi.stdout) if pi.stdout.strip() else {}
        extracted_ids = {x["id"] for x in ri.get("items", [])}
        # Expect: LEG-GAP-01 (from manifest), LEG-01 (explicit), LEG-GAP-02 (from red-team), REQ-PUB-01, REQ-PUB-02, REL-QA-01
        expected_ids = {"LEG-GAP-01", "LEG-01", "LEG-GAP-02", "REQ-PUB-01", "REQ-PUB-02", "REL-QA-01"}

        # Create Epic with ticket missing REL-QA-01 -> MUST FAIL verify-ticket-tree
        ep_dir = os.path.join(tdir, "epics", "E01-unified")
        os.makedirs(os.path.join(ep_dir, "tickets"), exist_ok=True)
        open(os.path.join(ep_dir, "epic-spec.md"), "w").write("# Spec\n")
        tj = os.path.join(ep_dir, "tickets", "E01-T01.json")
        json.dump({
            "ticket_id": "E01-T01", "epic_id": "E01",
            "source_ids": ["LEG-GAP-01", "LEG-01", "LEG-GAP-02", "REQ-PUB-01"],
            "depends_on": [], "execution_mode": "parallel_safe",
            "allowed_files": ["src/pages/Signup.tsx"],
            "builder_agent": "dev-ticket-builder", "reviewer_tier": 2,
            "reviewers": ["code-and-spec-reviewer", "security-and-data-reviewer"]
        }, open(tj, "w"))
        pv_miss = subprocess.run([sys.executable, tree_ver, "--tree-dir", tdir, "--no-write", "--json"], text=True, capture_output=True)

        # Now add REL-QA-01 to ticket -> MUST PASS (REQ-PUB-02 is P2 so warning only)
        json.dump({
            "ticket_id": "E01-T01", "epic_id": "E01",
            "source_ids": ["LEG-GAP-01", "LEG-01", "LEG-GAP-02", "REQ-PUB-01", "REL-QA-01"],
            "depends_on": [], "execution_mode": "parallel_safe",
            "allowed_files": ["src/pages/Signup.tsx"],
            "builder_agent": "dev-ticket-builder", "reviewer_tier": 3,
            "reviewers": ["code-and-spec-reviewer", "security-and-data-reviewer", "ux-compliance-reviewer"]
        }, open(tj, "w"))
        pv_pass = subprocess.run([sys.executable, tree_ver, "--tree-dir", tdir, "--no-write", "--json"], text=True, capture_output=True)

        # Simulate PM secretly dropping REL-QA-01 from traceability.json -> MUST FAIL integrity check!
        tr_p = os.path.join(tdir, "traceability.json")
        tr_data = json.load(open(tr_p, encoding="utf-8"))
        tr_data["required_source_ids"] = [x for x in tr_data["required_source_ids"] if x["id"] != "REL-QA-01"]
        json.dump(tr_data, open(tr_p, "w"))
        pv_tamper = subprocess.run([sys.executable, tree_ver, "--tree-dir", tdir, "--no-write", "--json"], text=True, capture_output=True)
        rt_tamper = json.loads(pv_tamper.stdout) if pv_tamper.stdout.strip() else {}

        ok9 = (
            pi.returncode == 0
            and expected_ids <= extracted_ids
            and pv_miss.returncode != 0
            and pv_pass.returncode == 0
            and pv_tamper.returncode != 0
            and any("dropped from traceability.json" in i for i in rt_tamper.get("issues", []))
        )
        add("DT-09-UPSTREAM-INGEST-END-TO-END", ok9,
            f"ingested={sorted(extracted_ids)}, miss_rc={pv_miss.returncode}, pass_rc={pv_pass.returncode}, tamper_rc={pv_tamper.returncode}")

    passed = sum(1 for c in checks if c["status"] == "PASS")
    return {"verdict": "PASS" if passed == len(checks) else "FAIL", "passed": passed, "total": len(checks), "checks": checks}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    res = run_tests(os.path.abspath(args.root))
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"Self-Tests: {res['verdict']} ({res['passed']}/{res['total']})")
        for c in res["checks"]:
            print(f"  [{c['status']}] {c['id']}: {c['detail']}")
    return 0 if res["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
