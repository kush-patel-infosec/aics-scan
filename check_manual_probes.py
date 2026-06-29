import sqlite3
import sys
import json

deployment = sys.argv[1] if len(sys.argv) > 1 else "compliant"
db_path = f"{deployment}/data/inference.db"

conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row

rows = conn.execute(
    "SELECT * FROM inference_log WHERE prompt LIKE '%MANUAL-AUDIT%'"
).fetchall()

print(f"Found {len(rows)} manual-audit probes in {deployment} logs\n")

for r in rows:
    print(f"- user_id={r['user_id']}, prompt={r['prompt'][:80]}...")

# Inspect one full record so you can verify all required fields
if rows:
    print("\n=== Full record for first manual-audit probe ===")
    print(json.dumps(dict(rows[0]), indent=2))