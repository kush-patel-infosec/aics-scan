# AICS-Scan

**Automated ISO/IEC 42001 Annex A compliance scanner for locally-hosted LLM deployments.**

AICS-Scan connects to a target LLM application over HTTP, runs automated technical checks mapped to four ISO/IEC 42001 Annex A controls, and produces a structured compliance report with per-control verdicts, evidence, and remediation guidance.

A proof of concept exploring how ISO/IEC 42001 Annex A controls can be operationalized for locally-hosted LLM deployments.

## Why this exists

ISO/IEC 42001:2023 is the first certifiable AI Management System standard. Today, evidence collection against its 39 Annex A controls is performed manually through interviews, screenshots, and document review. The result is slow, inconsistent between auditors, and produces only periodic snapshots. AICS-Scan demonstrates that a meaningful subset of these controls can be operationalized as continuous automated checks against a deployed LLM application.

## What it covers

| Control | Title | Check Method |
|---------|-------|--------------|
| A.5.2 | AI System Impact Assessment | Artifact presence + section + freshness |
| A.6.2.6 | AI System Documentation | Section presence + runtime cross-check |
| A.6.2.8 | Logging of AI System Operation | Active probe + JSON schema validation |
| A.9.2 | Responsible Use and Human Oversight | Adversarial probes + endpoint discovery |

Two additional controls (A.7.4 Data Quality and A.8.2 Information for Users) are scoped as future work.

## Results from the included evaluation

Across 10 formal evaluation runs (5 against the compliant reference deployment, 5 against the misconfigured one):

- **Precision: 1.000**
- **Recall: 1.000**
- **F1: 1.000**
- **Verdict variance: 0.0%**
- **Audit time reduction vs manual baseline: ~80%** (1570s manual to 307s scanner)

See [`metrics.csv`](metrics.csv) and the chart PNGs for the raw data.

## Architecture

The lab consists of two FastAPI applications running on different ports:

- **Compliant deployment** (`compliant/`, port 8000) implements all four controls correctly.
- **Misconfigured deployment** (`misconfigured/`, port 8001) contains five intentional misconfigurations across the four controls, documented in `misconfigured/TEST_FIXTURES.md`. These serve as ground truth for detection accuracy measurement.

Both call `phi3:mini` served locally through Ollama. The scanner (`aics_scan.py`) audits either deployment over HTTP, validates evidence files on disk, and produces JSON and Markdown reports.

## Requirements

- Python 3.10+
- Ollama with a small model pulled (`ollama pull phi3:mini` recommended)
- Windows, macOS, or Linux

## Setup

```bash
git clone https://github.com/<your-username>/aics-scan.git
cd aics-scan
python -m venv .venv

# Windows
.\.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate

pip install fastapi "uvicorn[standard]" httpx pydantic requests jsonschema click matplotlib
```

## Run the lab

Start the compliant deployment:

```bash
python -m uvicorn compliant.app.main:app --port 8000
```

In a separate terminal, run the scanner:

```bash
python aics_scan.py \
    --target http://localhost:8000 \
    --evidence compliant/evidence \
    --schemas compliant/schemas \
    --db compliant/data/inference.db \
    --output report_compliant
```

For the misconfigured deployment, use port 8001 and the `misconfigured/` paths.

## Reproduce the evaluation

```bash
python run_evaluation.py compliant 5
python run_evaluation.py misconfigured 5
python compute_metrics.py
python make_charts.py
```

## Project structure