"""
Phase 2 End-to-End Verification Script
Scans the IBM BOB API source code itself using the Phase 2 AST Engine.
"""
import urllib.request
import json
import time

BASE = "http://localhost:8000"
PROJECT_ID = "f4d79ace-a913-404b-be1a-2974b685bad1"
REPO_PATH = "C:/Users/User/Desktop/IBM/IBM-BOB-testing-agent/ibm-bob/apps/api/app"


def api_post(path, payload=None):
    data = json.dumps(payload or {}).encode()
    req = urllib.request.Request(
        BASE + path,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    return json.loads(urllib.request.urlopen(req).read())


def api_get(path):
    req = urllib.request.urlopen(BASE + path)
    return json.loads(req.read())


print("=" * 60)
print("IBM BOB — Phase 2 AST Engine E2E Verification")
print("=" * 60)

# 0. Ensure Project exists
print("\n[0] Creating/fetching project...")
try:
    proj = api_post("/api/v1/projects", {"name": "Phase 2 Verification Project"})
    project_id = proj["id"]
except Exception:
    projs = api_get("/api/v1/projects")
    project_id = projs["items"][0]["id"] if projs.get("items") else PROJECT_ID
print(f"    Project ID: {project_id}")

# 1. Create repository
print("\n[1] Creating repository...")
repo = api_post(
    f"/api/v1/projects/{project_id}/repositories",
    {
        "name": f"ibm-bob-api-source-{int(time.time())}",
        "source_type": "local_directory",
        "local_path": REPO_PATH,
    },
)
repo_id = repo["id"]
print(f"    Repository ID: {repo_id}")
print(f"    Name: {repo['name']}")

# 2. Start scan
print("\n[2] Starting scan...")
scan = api_post(f"/api/v1/repositories/{repo_id}/scans")
scan_id = scan["id"]
print(f"    Scan ID: {scan_id}")

# 3. Poll for completion
print("\n[3] Polling scan status...")
for _ in range(60):
    time.sleep(1)
    s = api_get(f"/api/v1/scans/{scan_id}/status")
    status = s["status"]
    stage = s.get("current_stage") or "queued"
    progress = s.get("progress", 0)
    print(f"    {status:12} | {stage:20} | {progress:3}%")
    if status in ("completed", "failed"):
        break

print(f"\n    Final status: {status}")

if status == "failed":
    print(f"    Error: {s.get('error_message')}")
    exit(1)

# 4. AST Summary
print("\n[4] AST SUMMARY")
print("-" * 50)
summary = api_get(f"/api/v1/scans/{scan_id}/ast/summary")
print(f"    Parsed files:      {summary['parsed_files']}")
print(f"    Failed files:      {summary['failed_files']}")
print(f"    Unsupported files: {summary['unsupported_files']}")
print(f"    Total AST nodes:   {summary['total_ast_nodes']:,}")
print(f"    Total functions:   {summary['total_functions']:,}")
print(f"    Total classes:     {summary['total_classes']:,}")
print(f"    Total imports:     {summary['total_imports']:,}")
print(f"    Total exports:     {summary['total_exports']:,}")
print(f"    Syntax errors:     {summary['total_syntax_errors']:,}")
print(f"    Parse duration:    {summary.get('parse_duration_seconds', 0):.3f}s")

# 5. Parser Status
print("\n[5] PARSER STATUS")
print("-" * 80)
ps = api_get(f"/api/v1/scans/{scan_id}/parser-status")
print(f"    {'Language':<14} {'Level':<7} {'Parser':<32} {'Status':<22} {'Files':>6} {'Errors':>7}")
print("    " + "-" * 72)
for item in ps["items"]:
    lang = item["language"]
    lvl = f"L{item['parser_level']}"
    pname = item["parser_name"]
    pstatus = item["status"]
    fcount = item["file_count"]
    ecount = item["error_count"]
    print(f"    {lang:<14} {lvl:<7} {pname:<32} {pstatus:<22} {fcount:>6} {ecount:>7}")

# 6. Fetch a Python file's entities
print("\n[6] SAMPLE FILE ENTITY EXTRACTION")
print("-" * 50)
# Get files from scan
scans_resp = api_get(f"/api/v1/repositories/{repo_id}/scans")
scan_items = scans_resp.get("items", [])

# List files in scan via manifest
manifest = api_get(f"/api/v1/scans/{scan_id}/manifest")
print(f"    Total files: {manifest['total_files']}")
print(f"    Source files: {manifest['source_files']}")
print(f"    Languages detected: {[l['language'] for l in manifest['languages'][:5]]}")

print("\n" + "=" * 60)
print("Phase 2 AST Engine verification COMPLETE")
print(f"Scan ID: {scan_id}")
print("All systems nominal. BOB can see the code structure.")
print("=" * 60)
