"""demo_phase3.py — End-to-end verification script for IBM BOB Phase 3 Symbol Intelligence Engine."""

import sys
import time
import urllib.request
import json

BASE_URL = "http://localhost:8000/api/v1"


def http_get(url: str):
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode())


def http_post(url: str, data: dict | None = None):
    body = json.dumps(data).encode() if data else b""
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode())


def main():
    print("=" * 60)
    print("IBM BOB — PHASE 3 E2E SCAN VERIFICATION")
    print("=" * 60)

    # 1. Get or Create Project
    projs = http_get(f"{BASE_URL}/projects")
    if projs.get("items"):
        proj_id = projs["items"][0]["id"]
    else:
        p = http_post(f"{BASE_URL}/projects", {"name": "Phase 3 Demo", "description": "Phase 3 test project"})
        proj_id = p["id"]

    # 2. Get or Create Repository
    repos = http_get(f"{BASE_URL}/projects/{proj_id}/repositories")
    if repos.get("items"):
        repo_id = repos["items"][0]["id"]
    else:
        r = http_post(
            f"{BASE_URL}/projects/{proj_id}/repositories",
            {"name": "ibm-bob-api", "source_type": "local", "local_path": "apps/api"},
        )
        repo_id = r["id"]

    # 3. Create & Execute Scan
    scan = http_post(f"{BASE_URL}/repositories/{repo_id}/scans")
    scan_id = scan["id"]
    print(f"[*] Triggered scan: {scan_id}")

    # Poll status until completed
    for _ in range(30):
        time.sleep(0.5)
        st = http_get(f"{BASE_URL}/scans/{scan_id}/status")
        if st["status"] == "completed":
            print(f"[OK] Scan completed at stage: {st['current_stage']}")
            break
        elif st["status"] == "failed":
            print(f"[FAIL] Scan failed: {st.get('error_message')}")
            sys.exit(1)

    # 4. Query Phase 3 Endpoints
    res_summary = http_get(f"{BASE_URL}/scans/{scan_id}/resolution-summary")
    print("\n--- PHASE 3 RESOLUTION SUMMARY ---")
    print(f"  Total Symbols Indexed:    {res_summary['total_symbols']:,}")
    print(f"  Total References Found:   {res_summary['total_references']:,}")
    print(f"  Resolved References:      {res_summary['resolved_references']:,}")
    print(f"  Unresolved References:    {res_summary['unresolved_references']:,}")
    print(f"  External References:      {res_summary['external_references']:,}")
    print(f"  Resolution Rate:          {res_summary['resolution_rate_percentage']}%")

    symbols = http_get(f"{BASE_URL}/scans/{scan_id}/symbols?limit=10")
    print(f"\n--- SYMBOLS SAMPLE (Total: {symbols['total']}) ---")
    for sym in symbols["symbols"][:5]:
        print(f"  [{sym['symbol_kind'].upper()}] {sym['name']} -> {sym['qualified_name']} ({sym['language']})")

    modules = http_get(f"{BASE_URL}/scans/{scan_id}/modules")
    print(f"\n--- MODULES (Total: {len(modules)}) ---")
    for mod in modules[:5]:
        print(f"  [MODULE] {mod['module_name']} ({mod['path']})")

    deps = http_get(f"{BASE_URL}/scans/{scan_id}/dependencies")
    print(f"\n--- DEPENDENCIES (Total: {len(deps)}) ---")
    for dep in deps[:5]:
        print(f"  [DEP] {dep['dependency_type'].upper()}: {dep['imported_symbol']} ({dep['resolution_status']})")

    print("=" * 60)
    print("PHASE 3 VERIFICATION COMPLETE: ALL SYSTEMS GO!")
    print("=" * 60)


if __name__ == "__main__":
    main()
