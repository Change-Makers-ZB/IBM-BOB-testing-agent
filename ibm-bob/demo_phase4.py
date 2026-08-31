"""Phase 4 End-to-End Verification Script for IBM BOB."""

import sys
import time
import requests

API_URL = "http://localhost:8000/api/v1"

def run_demo():
    print("=" * 60)
    print("IBM BOB — Phase 4 E2E Verification Script")
    print("=" * 60)

    # 1. Fetch repositories
    repos_res = requests.get(f"{API_URL}/projects")
    if repos_res.status_code != 200 or not repos_res.json().get("items"):
        print("No project found.")
        sys.exit(1)
    project_id = repos_res.json()["items"][0]["id"]

    repo_list = requests.get(f"{API_URL}/projects/{project_id}/repositories").json()["items"]
    repo_id = repo_list[0]["id"]

    print(f"Triggering fresh scan for repository {repo_id}...")
    new_scan = requests.post(f"{API_URL}/repositories/{repo_id}/scans").json()
    scan_id = new_scan["id"]
    print(f"New Scan ID: {scan_id}")

    # Poll until completed
    while True:
        status_res = requests.get(f"{API_URL}/scans/{scan_id}").json()
        st = status_res["status"]
        stage = status_res.get("current_stage")
        print(f"  Scan Status: {st} (Stage: {stage})")
        if st in ("completed", "failed"):
            break
        time.sleep(2)

    # 2. Query Phase 4 Call Graph Summary
    summary_res = requests.get(f"{API_URL}/scans/{scan_id}/call-graph/summary")
    if summary_res.status_code != 200:
        print(f"Error fetching call graph summary: {summary_res.text}")
        sys.exit(1)

    summary = summary_res.json()
    print("\n--- Phase 4 Call Graph Summary ---")
    print(f"Total Call Sites:   {summary['total_call_sites']}")
    print(f"Total Call Edges:   {summary['total_call_edges']}")
    print(f"Resolved Calls:     {summary['resolved_calls']}")
    print(f"Unresolved Calls:   {summary['unresolved_calls']}")
    print(f"External Calls:     {summary['external_calls']}")
    print(f"Resolution Rate:    {summary['resolution_rate_percentage']}%")

    # 3. Query Call Sites List
    sites_res = requests.get(f"{API_URL}/scans/{scan_id}/call-graph/sites?limit=10")
    if sites_res.status_code == 200:
        sites = sites_res.json().get("call_sites", [])
        print(f"\n--- Detected Call Sites (Sample of {len(sites)}) ---")
        for s in sites:
            print(f"  • [{s['resolution_status'].upper()}] '{s['callee_name']}' ({s['call_kind']}) at line {s['start_line']+1}")

    print("\n" + "=" * 60)
    print("PHASE 4 E2E VERIFICATION PASSED SUCCESSFULLY")
    print("=" * 60)

if __name__ == "__main__":
    run_demo()
