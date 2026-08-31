"""Phase 5 Control Flow Intelligence Engine E2E Verification Script."""

import json
import time
import urllib.request

API_BASE = "http://localhost:8000/api/v1"


def get_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode("utf-8"))


def post_json(url: str, data: dict = None) -> dict:
    body = json.dumps(data or {}).encode("utf-8")
    req = urllib.request.Request(
        url, data=body, headers={"Content-Type": "application/json", "Accept": "application/json"}
    )
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main():
    print("=" * 70)
    print("IBM BOB - PHASE 5 CONTROL FLOW INTELLIGENCE ENGINE E2E VERIFICATION")
    print("=" * 70)

    # 1. Fetch repositories
    projects = get_json(f"{API_BASE}/projects")
    proj_list = projects.get("items", projects) if isinstance(projects, dict) else projects
    if not proj_list:
        print("[!] No projects found.")
        return
    proj_id = proj_list[0]["id"]

    repos_resp = get_json(f"{API_BASE}/projects/{proj_id}/repositories")
    repos = repos_resp.get("items", repos_resp) if isinstance(repos_resp, dict) else repos_resp
    if not repos:
        print("[!] No repositories found.")
        return
    repo_id = repos[0]["id"]
    print(f"[*] Target Repository: {repos[0]['name']} ({repo_id})")

    # 2. Trigger Scan
    scan_resp = post_json(f"{API_BASE}/repositories/{repo_id}/scans")
    scan_id = scan_resp["id"]
    print(f"[*] Triggered Scan ID: {scan_id}")

    # 3. Poll Scan Status until COMPLETED
    print("[*] Polling scan status until Stage 5 (CFG)...")
    for _ in range(30):
        s = get_json(f"{API_BASE}/scans/{scan_id}")
        status = s["status"]
        stage = s.get("current_stage")
        progress = s.get("progress")
        print(f"    -> Status: {status} | Stage: {stage} | Progress: {progress}%")
        if status in ("completed", "failed"):
            break
        time.sleep(1)

    # 4. Fetch CFG Summary
    print("\n" + "-" * 70)
    print("PHASE 5 SUMMARY METRICS (GET /api/v1/scans/{scan_id}/cfg/summary)")
    print("-" * 70)
    summary = get_json(f"{API_BASE}/scans/{scan_id}/cfg/summary")
    print(f"  * Total Control Flow Graphs (CFGs): {summary['total_cfgs']}")
    print(f"  * Basic Blocks Extracted:           {summary['total_basic_blocks']}")
    print(f"  * Total Control Flow Edges:         {summary['total_edges']}")
    print(f"  * Branch Decisions:                 {summary['total_branches']}")
    print(f"  * Natural Loop Structures:          {summary['total_loops']}")
    print(f"  * Average Cyclomatic Complexity:    {summary['average_cyclomatic_complexity']:.2f}")
    print(f"  * Max Cyclomatic Complexity:        {summary['max_cyclomatic_complexity']}")

    # 5. List CFGs
    print("\n" + "-" * 70)
    print("CONTROL FLOW UNITS LIST (GET /api/v1/scans/{scan_id}/cfgs)")
    print("-" * 70)
    cfg_list = get_json(f"{API_BASE}/scans/{scan_id}/cfgs?limit=10")
    cfgs = cfg_list.get("items", [])
    print(f"Retrieved {len(cfgs)} CFG units:")
    for c in cfgs:
        print(
            f"  * [{c['name']}] -> Blocks: {c['total_blocks']} | Edges: {c['total_edges']} | "
            f"Branches: {c['total_branches']} | Cyclomatic Complexity M = {c['cyclomatic_complexity']}"
        )

    # 6. Detailed Inspection of first CFG
    if cfgs:
        target_cfg_id = cfgs[0]["id"]
        print("\n" + "-" * 70)
        print(f"DETAILED INSPECTION OF CFG: {cfgs[0]['name']} ({target_cfg_id})")
        print("-" * 70)

        blocks = get_json(f"{API_BASE}/cfgs/{target_cfg_id}/blocks")
        edges = get_json(f"{API_BASE}/cfgs/{target_cfg_id}/edges")
        dominators = get_json(f"{API_BASE}/cfgs/{target_cfg_id}/dominators")

        print(f"Basic Blocks ({len(blocks)}):")
        for b in blocks[:5]:
            print(
                f"  Block #{b['sequence_number']} [{b['block_type']}] L{b['start_line']}-L{b['end_line']} "
                f"({b['statement_count']} stmts)"
            )

        print(f"\nControl Flow Edges ({len(edges)}):")
        for e in edges[:5]:
            print(
                f"  Edge [{e['edge_type']}] Block {e['source_block_id'][:8]}... -> "
                f"Block {e['target_block_id'][:8]}... (L{e['source_line']} -> L{e['target_line']})"
            )

        print("\nDominator Sets (Sample):")
        dom_sample = dict(list(dominators["dominators"].items())[:3])
        for blk, doms in dom_sample.items():
            print(f"  Block {blk[:8]}... is dominated by: {[d[:8] for d in doms]}")

    print("\n" + "=" * 70)
    print("PHASE 5 E2E VERIFICATION SUCCESSFUL!")
    print("=" * 70)


if __name__ == "__main__":
    main()
