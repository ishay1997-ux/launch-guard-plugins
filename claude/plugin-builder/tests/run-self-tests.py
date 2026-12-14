#!/usr/bin/env python3
"""Comprehensive 8-check deterministic self-test suite for plugin-builder v4.0 (Python 3 stdlib only)."""

import argparse
import json
import os
import subprocess
import sys
import tempfile
import zipfile


def run_suite(root: str) -> dict:
    checks = []

    def add(cid: str, ok: bool, detail: str):
        checks.append({"id": cid, "status": "PASS" if ok else "FAIL", "detail": detail})

    is_claude = os.path.isfile(os.path.join(root, ".claude-plugin", "plugin.json"))
    verifier = os.path.join(root, "scripts", "verify-plugin-bundle.py")
    scaffolder = os.path.join(root, "scripts", "scaffold-plugin.py")
    packager = os.path.join(root, "scripts", "package-knowledge-pack.py")
    merger = os.path.join(root, "scripts", "merge-builder-artifacts.py")
    block_sh = os.path.join(root, "hooks", "block-secrets.sh")
    hygiene_sh = os.path.join(root, "hooks", "check-bundle-hygiene.sh")

    p1 = subprocess.run([sys.executable, verifier, "--target", root, "--json"], text=True, capture_output=True)
    r1 = json.loads(p1.stdout) if p1.stdout.strip() else {}
    add("PB-01-SELF-VERIFY", p1.returncode == 0 and r1.get("verdict") == "PASS" and not r1.get("warnings"),
        f"verdict={r1.get('verdict')}, issues={len(r1.get('issues', []))}, warnings={len(r1.get('warnings', []))}")

    bad_dir = os.path.join(root, "tests", "fixtures", "bad-claude-plugin")
    p2 = subprocess.run([sys.executable, verifier, "--target", bad_dir, "--json"], text=True, capture_output=True)
    r2 = json.loads(p2.stdout) if p2.stdout.strip() else {}
    joined_issues = " | ".join(r2.get("issues", []))
    ok2 = (
        p2.returncode != 0
        and "Double-namespace collision" in joined_issues
        and "unsafe write/exec tools" in joined_issues
        and "unquoted ': '" in joined_issues
    )
    add("PB-02-NEGATIVE-FIXTURE", ok2, f"caught {len(r2.get('issues', []))} issues")

    secret_inputs = [
        {"tool_input": {"file_path": ".env"}},
        {"tool_input": {"TargetFile": r"C:\Users\dev\proj\.env.production"}},
        {"tool_input": {"path": "config/secrets/prod-key.pem"}},
        {"tool_input": {"AbsolutePath": r"D:\backups\users.sql"}},
    ]
    allow_inputs = [
        {"tool_input": {"file_path": ".env.example"}},
        {"tool_input": {"TargetFile": r"C:\proj\.env.template"}},
        {"tool_input": {"file_path": "src/App.tsx"}},
    ]
    sec_ok = True
    sec_details = []
    for payload in secret_inputs:
        pr = subprocess.run(["bash", block_sh], input=json.dumps(payload), text=True, capture_output=True)
        if is_claude:
            if not (pr.returncode == 2 and "BLOCK" in pr.stderr and pr.stdout.strip() == ""):
                sec_ok = False
                sec_details.append(f"Claude fail on {payload}: rc={pr.returncode} out={pr.stdout!r} err={pr.stderr!r}")
        else:
            try:
                out_j = json.loads(pr.stdout.strip())
                if not (pr.returncode == 0 and out_j.get("decision") == "deny"):
                    sec_ok = False
                    sec_details.append(f"AG fail on {payload}: rc={pr.returncode} out={pr.stdout!r}")
            except Exception as e:
                sec_ok = False
                sec_details.append(f"AG non-JSON stdout on {payload}: {e} out={pr.stdout!r}")
    for payload in allow_inputs:
        pr = subprocess.run(["bash", block_sh], input=json.dumps(payload), text=True, capture_output=True)
        if not (pr.returncode == 0 and pr.stdout.strip() == "" and pr.stderr.strip() == ""):
            sec_ok = False
            sec_details.append(f"False block on {payload}: rc={pr.returncode} out={pr.stdout!r} err={pr.stderr!r}")
    add("PB-03-SECRET-HOOK-CROSS-PLATFORM", sec_ok, "All POSIX+Windows secrets blocked and templates allowed" if sec_ok else "; ".join(sec_details))

    ph1 = subprocess.run(["bash", hygiene_sh], input=json.dumps({"tool_input": {"TargetFile": r"C:\repo\skills\audit\SKILL.md"}}), text=True, capture_output=True)
    ph2 = subprocess.run(["bash", hygiene_sh], input=json.dumps({"tool_input": {"file_path": "src/index.ts"}}), text=True, capture_output=True)
    ok4 = (ph1.returncode == 0 and "HYGIENE" in ph1.stderr and ph1.stdout.strip() == "" and ph2.stderr.strip() == "")
    add("PB-04-HYGIENE-HOOK", ok4, "Triggers on plugin definition paths (stderr only), silent on app code")

    with tempfile.TemporaryDirectory() as tmp:
        ps = subprocess.run(
            [sys.executable, scaffolder, "--name", "engineering-release-qa", "--platform", "both", "--out-dir", tmp],
            text=True, capture_output=True
        )
        vc = subprocess.run([sys.executable, verifier, "--target", os.path.join(tmp, "engineering-release-qa-claude"), "--json"], text=True, capture_output=True)
        va = subprocess.run([sys.executable, verifier, "--target", os.path.join(tmp, "engineering-release-qa-antigravity"), "--json"], text=True, capture_output=True)
        ok5 = ps.returncode == 0 and vc.returncode == 0 and va.returncode == 0
        add("PB-05-SCAFFOLD-BOTH-PASS", ok5, "Scaffolded claude & antigravity bundles both passed verifier")

    with tempfile.TemporaryDirectory() as tmp:
        kp_zip = os.path.join(tmp, "kp.zip")
        pk = subprocess.run([sys.executable, packager, "--source", root, "--output", kp_zip, "--json"], text=True, capture_output=True)
        with zipfile.ZipFile(kp_zip, "r") as zf:
            names = zf.namelist()
        no_noise = all(n.endswith((".md", ".txt")) for n in names) and not any(
            bad in n for n in names for bad in ("hooks", "scripts", "fixtures", "GEMINI.md", "agents__")
        )
        ok6 = pk.returncode == 0 and len(names) >= 5 and no_noise
        add("PB-06-NOTEBOOKLM-PACKAGER", ok6, f"Packed {len(names)} clean files: {names[:3]}...")

    with tempfile.TemporaryDirectory() as tmp:
        ws = os.path.join(tmp, ".plugin-builder")
        os.makedirs(os.path.join(ws, "raw"), exist_ok=True)
        os.makedirs(os.path.join(ws, "reports"), exist_ok=True)
        with open(os.path.join(ws, "raw", "plugin-evolve-reviewer.json"), "w", encoding="utf-8") as f:
            json.dump({"improvements": ["added research gate"]}, f)
        with open(os.path.join(ws, "reports", "plugin-evolve-reviewer.md"), "w", encoding="utf-8") as f:
            f.write("# Evolve Report\n")
        pm = subprocess.run([sys.executable, merger, "--workspace", ws], text=True, capture_output=True)
        mf = os.path.join(ws, "builder-manifest.json")
        mdata = json.load(open(mf, encoding="utf-8")) if os.path.isfile(mf) else {}
        ok7 = pm.returncode == 0 and len(mdata.get("raw_artifacts_loaded", [])) == 1 and len(mdata.get("narrative_reports", [])) == 1
        add("PB-07-DUAL-ARTIFACT-MERGE", ok7, pm.stdout.strip() or pm.stderr.strip())

    with tempfile.TemporaryDirectory() as tmp:
        ws = os.path.join(tmp, ".plugin-builder")
        os.makedirs(ws, exist_ok=True)
        pg_fail = subprocess.run([sys.executable, verifier, "--check-workspace", ws, "--json"], text=True, capture_output=True)
        pg_skip = subprocess.run([sys.executable, verifier, "--check-workspace", ws, "--skip-research", "--json"], text=True, capture_output=True)
        with open(os.path.join(ws, "research-brief.md"), "w", encoding="utf-8") as f:
            f.write("# Research Brief\nVerified sources.\n")
        with open(os.path.join(ws, "research-findings.json"), "w", encoding="utf-8") as f:
            json.dump({
                "schema_version": "4.0",
                "generated_at": "2026-12-13T19:50:00Z",
                "modes_executed": ["platform"],
                "sources": [{"title": "Official Docs", "url": "https://example.com/docs", "retrieved_at": "2026-12-13"}],
                "platform_specs": {},
                "pitfalls": [],
                "interview_questions": [],
            }, f)
        pg_pass = subprocess.run([sys.executable, verifier, "--check-workspace", ws, "--json"], text=True, capture_output=True)
        ok8 = pg_fail.returncode != 0 and pg_skip.returncode == 0 and pg_pass.returncode == 0
        add("PB-08-RESEARCH-HARD-GATE", ok8, f"empty_rc={pg_fail.returncode}, skip_rc={pg_skip.returncode}, valid_rc={pg_pass.returncode}")

    passed = sum(1 for c in checks if c["status"] == "PASS")
    return {"verdict": "PASS" if passed == len(checks) else "FAIL", "passed": passed, "total": len(checks), "checks": checks}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    res = run_suite(os.path.abspath(args.root))
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"Self-Tests: {res['verdict']} ({res['passed']}/{res['total']})")
        for c in res["checks"]:
            print(f"  [{c['status']}] {c['id']}: {c['detail']}")
    return 0 if res["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
