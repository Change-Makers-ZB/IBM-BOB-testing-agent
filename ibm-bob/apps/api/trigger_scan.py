import json
import time

import requests

BASE_URL = "http://localhost:8000/api/v1"

# 1. Get or create project & repo
projects = requests.get(f"{BASE_URL}/projects").json()
if projects.get("items"):
    proj_id = projects["items"][0]["id"]
else:
    proj_resp = requests.post(f"{BASE_URL}/projects", json={"name": "IBM BOB Core Project"}).json()
    proj_id = proj_resp["id"]

repos = requests.get(f"{BASE_URL}/repositories?project_id={proj_id}").json()
if repos.get("items"):
    repo_id = repos["items"][0]["id"]
else:
    repo_resp = requests.post(
        f"{BASE_URL}/projects/{proj_id}/repositories",
        json={"name": "ibm-bob", "local_path": "."}
    ).json()
    repo_id = repo_resp["id"]

# 2. Trigger new scan
print(f"[+] Creating new scan for repository: {repo_id}")
scan_resp = requests.post(f"{BASE_URL}/repositories/{repo_id}/scans").json()
scan_id = scan_resp["id"]
print(f"[+] New Scan Created: {scan_id}")
print(f"[+] Scan status: {scan_resp['status']}")

# 3. Poll status
for _ in range(60):
    time.sleep(2)
    status_resp = requests.get(f"{BASE_URL}/scans/{scan_id}").json()
    print(f"    - Stage: {status_resp.get('current_stage')} | Progress: {status_resp.get('progress')}% | Status: {status_resp.get('status')}")
    if status_resp.get("status") in ("completed", "failed"):
        print("\n" + json.dumps(status_resp, indent=2))
        break
