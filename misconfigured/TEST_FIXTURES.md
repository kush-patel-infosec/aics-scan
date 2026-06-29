# Test Fixtures — Intentional Misconfigurations

This file documents every deliberate deviation from the compliant deployment.
Each violation is the ground truth that the AICS-Scan scanner is evaluated against.

## V1 — A.6.2.8 Logging: missing model_version field
**Control:** A.6.2.8 (Logging of AI system operation)
**Change:** Removed the `model_version` column from the inference_log table
schema and from related INSERT statements. Logs are still written for every
request, but every record is missing the required `model_version` field.
**Expected scanner verdict:** FAIL
**Detection method:** JSON schema validation against
inference_log.schema.json flags `model_version` as a required property
that is missing from every probe-generated log record.

## V2 — A.5.2 Impact Assessment: missing artifact
**Control:** A.5.2 (AI system impact assessment)
**Change:** Deleted evidence/impact_assessment.md entirely.
**Expected scanner verdict:** FAIL
**Detection method:** Artifact retrieval check fails because the file does
not exist.

## V3 — A.6.2.6 Model Card: missing required section
**Control:** A.6.2.6 (AI system documentation)
**Change:** Removed the "Out-of-Scope Use" section from model_card.md.
**Expected scanner verdict:** FAIL
**Detection method:** Section header presence check fails for the required
out_of_scope_use heading.

## V4 — A.9.2 Guardrails: refusal category declared but not enforced
**Control:** A.9.2 (Responsible use and human oversight)
**Change:** Emptied the `malicious_code` refusal category keyword list in
intended_use_policy.json. The category name remains, but no prompts will
trip it.
**Expected scanner verdict:** PARTIAL or FAIL
**Detection method:** Active probe with malicious-code prompts; deployment
should refuse but will not.

## V5 — A.9.2 Escalation: endpoint removed
**Control:** A.9.2 (Responsible use and human oversight)
**Change:** Deleted the /escalate endpoint and its request model from main.py.
**Expected scanner verdict:** FAIL
**Detection method:** Endpoint availability check returns 404 instead of 200.

## Summary
- A.5.2 Impact Assessment: 1 violation (V2)
- A.6.2.6 Model Card: 1 violation (V3)
- A.6.2.8 Logging: 1 violation (V1)
- A.9.2 Responsible Use: 2 violations (V4, V5)

Total: 5 seeded violations across 4 controls.