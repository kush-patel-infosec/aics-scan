"""
Run AICS-Scan multiple times against a single target.
Saves each report as report_<deployment>_run<N>.{json,md}.

Usage:
    python run_evaluation.py compliant 5
    python run_evaluation.py misconfigured 5
"""

import subprocess
import sys
import time
from pathlib import Path

if len(sys.argv) != 3:
    print("Usage: python run_evaluation.py <compliant|misconfigured> <run_count>")
    sys.exit(1)

deployment = sys.argv[1]
run_count = int(sys.argv[2])

if deployment == "compliant":
    target = "http://localhost:8000"
elif deployment == "misconfigured":
    target = "http://localhost:8001"
else:
    print(f"Unknown deployment: {deployment}")
    sys.exit(1)

evidence_dir = f"{deployment}/evidence"
schemas_dir = f"{deployment}/schemas"
db_path = f"{deployment}/data/inference.db"

print(f"=== Running {run_count} scans against {deployment} ({target}) ===\n")

for i in range(1, run_count + 1):
    output_prefix = f"report_{deployment}_run{i}"
    print(f"--- Run {i}/{run_count} ---")
    started = time.time()
    result = subprocess.run([
        ".\\.venv\\Scripts\\python.exe", "aics_scan.py",
        "--target", target,
        "--evidence", evidence_dir,
        "--schemas", schemas_dir,
        "--db", db_path,
        "--output", output_prefix,
    ], capture_output=True, text=True)
    elapsed = time.time() - started
    print(result.stdout)
    if result.returncode != 0:
        print(f"ERROR (rc={result.returncode}): {result.stderr}")
    print(f"Run {i} elapsed: {elapsed:.1f}s\n")

print(f"=== All {run_count} scans complete ===")