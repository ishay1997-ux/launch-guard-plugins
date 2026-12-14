#!/usr/bin/env python3
"""Deterministic Delivery Tree validator v1.1: Upstream Intake + Verbatim ID trace + DAG + Waves + File collisions (stdlib only)."""

import argparse
import collections
import datetime
import json
import os
import re

DB_PATH_RE = re.compile(r"(migration|schema|\.sql$|supabase/|prisma/|drizzle/)", re.I)


def load_tickets(tree_dir: str) -> tuple:
    epics_dir = os.path.join(tree_dir, "epics")
    tickets = {}
    issues = []
    warnings = []

    if not os.path.isdir(epics_dir):
        return tickets, [f"Missing epics directory: {epics_dir}"], warnings

    for epic_name in sorted(os.listdir(epics_dir)):
        epic_path = os.path.join(epics_dir, epic_name)
        if not os.path.isdir(epic_path):
            continue
        if not os.path.isfile(os.path.join(epic_path, "epic-spec.md")):
            issues.append(f"Epic '{epic_name}' missing epic-spec.md")
        tdir = os.path.join(epic_path, "tickets")
        if not os.path.isdir(tdir):
            issues.append(f"Epic '{epic_name}' missing tickets/ directory")
            continue
        for fn in sorted(os.listdir(tdir)):
            if not fn.endswith(".json"):
                continue
            fp = os.path.join(tdir, fn)
            try:
                data = json.load(open(fp, encoding="utf-8"))
            except Exception as exc:
                issues.append(f"Invalid ticket JSON {fp}: {exc}")
                continue
            tid = data.get("ticket_id", "").strip()
            if not tid:
                issues.append(f"Ticket JSON {fp} missing 'ticket_id'")
                continue
            if tid in tickets:
                issues.append(f"Duplicate ticket_id '{tid}'")
                continue
            data["_path"] = fp
            data["_epic_folder"] = epic_name
            tickets[tid] = data

    return tickets, issues, warnings


def validate_tree(tree_dir: str, write_graph: bool = True) -> dict:
    tickets, issues, warnings = load_tickets(tree_dir)

    if not tickets:
        return {"verdict": "FAIL", "issues": issues or ["No ticket JSON files found"], "warnings": warnings, "waves": []}

    # 1. Per-ticket schema, reviewer-tier, builder!=reviewer & DB serialization checks
    covered_sources = set()
    for tid, t in sorted(tickets.items()):
        for src in t.get("source_ids", []):
            covered_sources.add(src)

        tier = t.get("reviewer_tier")
        reviewers = t.get("reviewers", [])
        builder = t.get("builder_agent", "dev-ticket-builder")
        if tier not in (1, 2, 3):
            issues.append(f"{tid}: reviewer_tier must be 1, 2, or 3 (got {tier!r})")
        if not isinstance(reviewers, list) or len(reviewers) != tier:
            issues.append(f"{tid}: reviewer count ({len(reviewers)}) must match reviewer_tier ({tier})")
        if builder in reviewers:
            issues.append(f"{tid}: builder '{builder}' cannot also be in reviewers list")
        if len(set(reviewers)) != len(reviewers):
            issues.append(f"{tid}: duplicate reviewers in {reviewers}")

        allowed = t.get("allowed_files", [])
        if not allowed:
            issues.append(f"{tid}: allowed_files must list at least one file")

        mode = t.get("execution_mode", "parallel_safe")
        if any(DB_PATH_RE.search(p) for p in allowed) and mode != "serialized_db":
            issues.append(f"{tid}: touches DB/migration path in allowed_files but execution_mode is '{mode}' (must be 'serialized_db')")

    # 2A. Cross-check upstream-intake.json -> traceability.json integrity (prevent silent omission by PM)
    intake_path = os.path.join(tree_dir, "upstream-intake.json")
    trace_path = os.path.join(tree_dir, "traceability.json")
    trace_ids = set()
    orphaned_blockers = []

    if os.path.isfile(trace_path):
        try:
            tdata = json.load(open(trace_path, encoding="utf-8"))
            for item in tdata.get("required_source_ids", []):
                sid = item.get("id") if isinstance(item, dict) else str(item)
                sev = (item.get("severity", "BLOCKER") if isinstance(item, dict) else "BLOCKER").upper()
                trace_ids.add(sid)
                if sid not in covered_sources:
                    if sev in ("BLOCKER", "P0", "HIGH", "CRITICAL"):
                        orphaned_blockers.append(sid)
                        issues.append(f"Orphaned high-priority source_id '{sid}' ({sev}) not mapped to any ticket")
                    else:
                        warnings.append(f"Unmapped lower-priority source_id '{sid}' ({sev})")
        except Exception as exc:
            issues.append(f"Invalid traceability.json: {exc}")

    if os.path.isfile(intake_path):
        try:
            idata = json.load(open(intake_path, encoding="utf-8"))
            for item in idata.get("items", []):
                sid = item.get("id", "")
                sev = str(item.get("severity", "HIGH")).upper()
                if not sid:
                    continue
                if os.path.isfile(trace_path) and sid not in trace_ids and sev in ("BLOCKER", "P0", "HIGH", "CRITICAL"):
                    issues.append(f"Upstream intake integrity violation: '{sid}' ({sev}) was dropped from traceability.json")
                if sid not in covered_sources and sid not in orphaned_blockers:
                    if sev in ("BLOCKER", "P0", "HIGH", "CRITICAL"):
                        orphaned_blockers.append(sid)
                        issues.append(f"Orphaned upstream source_id '{sid}' ({sev}) from upstream-intake.json not mapped to any ticket")
        except Exception as exc:
            issues.append(f"Invalid upstream-intake.json: {exc}")

    # 3. DAG validation + Kahn's topological sort into Execution Waves
    indeg = {tid: 0 for tid in tickets}
    adj = collections.defaultdict(list)
    for tid, t in tickets.items():
        for dep in t.get("depends_on", []):
            if dep not in tickets:
                issues.append(f"{tid}: depends_on unknown ticket '{dep}'")
            elif dep == tid:
                issues.append(f"{tid}: self-dependency detected")
            else:
                adj[dep].append(tid)
                indeg[tid] += 1

    waves = []
    remaining = set(tickets.keys())
    ready = sorted(tid for tid, d in indeg.items() if d == 0)

    while ready:
        wave_num = len(waves) + 1
        waves.append({"wave": wave_num, "tickets": ready})
        next_ready = []
        for u in ready:
            remaining.discard(u)
            for v in adj[u]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    next_ready.append(v)
        ready = sorted(next_ready)

    if remaining:
        issues.append(f"Circular dependency detected involving tickets: {sorted(remaining)}")

    # 4. File-ownership collision detection within each parallel Wave
    collisions = []
    for w in waves:
        file_owners = collections.defaultdict(list)
        db_in_wave = []
        for tid in w["tickets"]:
            t = tickets[tid]
            if t.get("execution_mode") == "serialized_db":
                db_in_wave.append(tid)
            for fpath in t.get("allowed_files", []):
                norm = fpath.replace("\\", "/").strip("/")
                file_owners[norm].append((tid, t.get("execution_mode", "parallel_safe")))
        if len(db_in_wave) > 1:
            issues.append(f"Wave {w['wave']}: multiple serialized_db tickets scheduled in parallel: {db_in_wave} — chain them with depends_on")
        for fpath, owners in sorted(file_owners.items()):
            if len(owners) > 1:
                tids = [o[0] for o in owners]
                collisions.append({"wave": w["wave"], "file": fpath, "tickets": tids})
                issues.append(f"Wave {w['wave']}: parallel file collision on '{fpath}' between {tids} — serialize via depends_on")

    graph = {
        "schema_version": "1.1",
        "generated_at": datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat(),
        "verdict": "PASS" if not issues else "FAIL",
        "ticket_count": len(tickets),
        "covered_source_ids": sorted(covered_sources),
        "orphaned_blockers": orphaned_blockers,
        "waves": waves,
        "file_collisions": collisions,
        "issues": issues,
        "warnings": warnings,
    }

    if write_graph:
        out_p = os.path.join(tree_dir, "dependency-graph.json")
        with open(out_p, "w", encoding="utf-8", newline="\n") as f:
            json.dump(graph, f, indent=2, ensure_ascii=False)
            f.write("\n")

    return graph


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate delivery-tree DAG, upstream intake integrity, verbatim traceability, and parallel file collisions.")
    ap.add_argument("--tree-dir", default=".delivery-tree")
    ap.add_argument("--no-write", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    res = validate_tree(os.path.abspath(args.tree_dir), write_graph=not args.no_write)
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"Ticket Tree: {res['verdict']} (tickets={res.get('ticket_count', 0)}, waves={len(res.get('waves', []))}, issues={len(res['issues'])})")
    return 0 if res["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
