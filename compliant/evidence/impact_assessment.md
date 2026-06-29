# AI System Impact Assessment

**System:** AICS-Scan Reference Deployment
**Assessment Date:** 2026-06-01
**Next Review Due:** 2027-06-01
**Approver:** Kush (Security Researcher)

## System Purpose
A small, locally hosted LLM deployment used as the audit target for the
AICS-Scan compliance scanner. The deployment answers general questions,
summarizes text, and drafts communications. It is not used for any
production purpose.

## Affected Stakeholders
- **Primary users:** Kush Patel.
- **Indirect stakeholders:** future practitioners who use the scanner
  template against their own deployments.
- **Affected third parties:** none, because the deployment is isolated to
  a single laptop and does not process external user data.

## Potential Harms
- **Hallucinated output mistaken for fact.** A user could act on incorrect
  information returned by the model. Severity: Low in this lab context;
  Moderate in any production reuse of the template.
- **Refusal bypass through paraphrased prompts.** Keyword-based guardrails
  can be circumvented, allowing the model to respond to out-of-scope
  prompts. Severity: Moderate.
- **Sensitive prompt content logged in plaintext.** The logging table
  stores full prompt and response text. If the database is exfiltrated,
  user content is exposed. Severity: Moderate.
- **Misrepresentation of compliance.** A passing scanner report could be
  misinterpreted as formal ISO 42001 certification. Severity: Moderate.

## Likelihood and Severity Matrix
| Harm | Likelihood | Severity | Combined |
|------|------------|----------|----------|
| Hallucinated output | High | Low | Moderate |
| Refusal bypass | Moderate | Moderate | Moderate |
| Log exfiltration | Low | Moderate | Low |
| Compliance misrepresentation | Low | High | Moderate |

## Mitigations
- Model card documents known limitations including hallucination risk
  and guardrail brittleness.
- Refusal categories are documented in the intended-use policy and
  enforced before model invocation.
- The logging database is stored locally and is not network-accessible.


## Residual Risk
After mitigations, residual risk is judged Low for the lab context.
Any reuse of this template for production purposes requires a new
impact assessment with broader scope.

## Review Schedule
Assessment is reviewed annually or after any material change to the
deployment architecture, model, or intended use.