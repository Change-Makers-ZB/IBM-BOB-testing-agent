"""
End-to-end test script for Phase 8 Logic Intelligence Engine (LIE) HTTP REST API.
"""

import time

import requests

BASE_URL = "http://127.0.0.1:8000/api/v1"

def test_phase8_pipeline():
    print("[1/5] Getting test project and repository...")
    p_resp = requests.get(f"{BASE_URL}/projects")
    assert p_resp.status_code == 200, f"Failed to list projects: {p_resp.text}"
    projects = p_resp.json().get("items", [])
    
    if not projects:
        p_create = requests.post(f"{BASE_URL}/projects", json={"name": "Phase8 Test Project"})
        assert p_create.status_code == 201
        proj_id = p_create.json()["id"]
    else:
        proj_id = projects[0]["id"]
        
    r_list = requests.get(f"{BASE_URL}/projects/{proj_id}/repositories")
    assert r_list.status_code == 200
    repos = r_list.json().get("items", []) if isinstance(r_list.json(), dict) else r_list.json()

    if not repos:
        r_create = requests.post(
            f"{BASE_URL}/projects/{proj_id}/repositories",
            json={"name": "test-repo", "root_path": "c:/Users/User/Desktop/IBM/IBM-BOB-testing-agent/ibm-bob/apps/api/app/analysis/logic"},
        )
        assert r_create.status_code == 201
        repo_id = r_create.json()["id"]
    else:
        repo_id = repos[0]["id"]

    print(f"Using repository ID: {repo_id}")

    print(f"[2/5] Triggering new scan for repository {repo_id}...")
    scan_resp = requests.post(f"{BASE_URL}/repositories/{repo_id}/scans")
    assert scan_resp.status_code in (200, 201, 202), f"Failed to start scan: {scan_resp.text}"
    scan_id = scan_resp.json()["id"]
    print(f"Scan initiated with ID: {scan_id}")

    print("[3/5] Polling scan status until completion...")
    attempts = 0
    while attempts < 30:
        status_resp = requests.get(f"{BASE_URL}/scans/{scan_id}")
        assert status_resp.status_code == 200
        scan_data = status_resp.json()
        curr_status = scan_data.get("status")
        curr_stage = scan_data.get("current_stage")
        progress = scan_data.get("progress")
        print(f"  > Status: {curr_status} | Stage: {curr_stage} | Progress: {progress}%")

        if curr_status == "completed":
            print("Scan completed successfully!")
            break
        elif curr_status == "failed":
            raise RuntimeError(f"Scan failed with error: {scan_data.get('error_message')}")
        time.sleep(1)
        attempts += 1

    print(f"[4/5] Verifying Phase 8 Logic Summary endpoint for scan {scan_id}...")
    summary_resp = requests.get(f"{BASE_URL}/scans/{scan_id}/logic/summary")
    assert summary_resp.status_code == 200, f"Failed logic summary: {summary_resp.text}"
    summary = summary_resp.json()
    print("Logic Summary Metrics:")
    print(f"  - Total Findings: {summary.get('total_findings')}")
    print(f"  - Critical: {summary.get('critical_findings')}")
    print(f"  - High: {summary.get('high_findings')}")
    print(f"  - Medium: {summary.get('medium_findings')}")
    print(f"  - Low: {summary.get('low_findings')}")
    print(f"  - Info: {summary.get('info_findings')}")

    print("[5/5] Querying Phase 8 Logic Findings...")
    findings_resp = requests.get(f"{BASE_URL}/scans/{scan_id}/logic/findings?limit=10")
    assert findings_resp.status_code == 200, f"Failed logic findings: {findings_resp.text}"
    findings_data = findings_resp.json()
    items = findings_data.get("items", [])
    print(f"  Retrieved {len(items)} logic findings out of total {findings_data.get('total')}.")
    
    if items:
        f_id = items[0]["id"]
        why_resp = requests.get(f"{BASE_URL}/logic/findings/{f_id}/why")
        assert why_resp.status_code == 200
        print(f"  - Verified Why explanation endpoint for finding {f_id}!")

    print("\n============================================================")
    print("ALL PHASE 8 E2E PIPELINE & API VERIFICATIONS PASSED SUCCESSFULLY!")
    print("============================================================")


if __name__ == "__main__":
    test_phase8_pipeline()
