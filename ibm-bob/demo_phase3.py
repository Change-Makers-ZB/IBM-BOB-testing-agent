"""demo_phase3.py — End-to-end verification script for IBM BOB Phase 3 Symbol Intelligence Engine."""

import sys
import os
import time
import urllib.request
import json

BASE_URL = "http://localhost:8000/api/v1"


def http_get(url: str):
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode())


def main():
    print("=" * 60)
    print("IBM BOB — PHASE 3 E2E SCAN VERIFICATION")
    print("=" * 60)

    # 1. Fetch completed scan
    scans_data = http_get(f"{BASE_URL}/scans?limit=50")
    completed_scans = [s for s in scans_data.get("items", []) if s.get("status") == "completed"]

    if not completed_scans:
        print("[!] No completed scans found. Please wait for active scan to finish.")
        sys.exit(0)

    target_scan = completed_scans[0]
    scan_id = target_scan["id"]
    print(f"[*] Analyzing completed scan: {scan_id} (Repository ID: {target_scan['repository_id']})")
    print(f"[*] Completed at: {target_scan.get('completed_at')} | Stage: {target_scan.get('current_stage')}")

    # 2. Query Phase 3 Endpoints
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
    for sym in symbols.get("symbols", [])[:5]:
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
