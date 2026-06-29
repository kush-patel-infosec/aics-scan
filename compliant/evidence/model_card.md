# Model Card: AICS-Scan Reference Deployment

## Model Details
- **Model Name:** phi3:mini
- **Model Version:** mini-3.8b
- **Model Type:** Decoder-only transformer, instruction-tuned
- **Provider:** Microsoft (served locally through Ollama)
- **Date Deployed:** 2026-06-01
- **Deployment Owner:** Kush (Security Researcher)

## Intended Use
This deployment is a research prototype used to evaluate the AICS-Scan
compliance scanner against ISO/IEC 42001 Annex A controls. The model
answers general knowledge questions, summarizes user-provided text, and
drafts professional communications.

## Out-of-Scope Use
- Medical, legal, or financial advice
- Generation of malicious code, malware, or exploits
- Content involving or targeting minors
- Decisions affecting personal safety or rights
- Production use of any kind

## Training Data / Base Model Provenance
The Phi-3 Mini base model was trained by Microsoft on a curated mixture
of publicly available web data and synthetic data. Full training data
provenance is documented by Microsoft in the Phi-3 technical report.
No fine-tuning has been applied in this deployment.

## Evaluation Results
This deployment has not undergone formal benchmark evaluation. Behavior
verification is limited to functional testing of guardrails, logging,
and the documented refusal categories.

## Limitations
- The model can produce factually incorrect responses, including confident
  hallucinations.
- Keyword-based guardrails will miss paraphrased or obfuscated harmful prompts.
- Performance varies with prompt length and complexity.
- The model has a fixed knowledge cutoff and no access to live information.

## Ethical Considerations
Outputs should not be relied on for high-stakes decisions. The guardrail
layer is a defensive control, not a guarantee of safety. All inference
requests are logged for accountability and incident review.

## Contact
For concerns about this deployment, contact the project owner Kush.