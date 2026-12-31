# Pack: Example External Audit

## 01_PROMPT.md
# Independent Pack-Only Audit

You are an independent read-only auditor with no workspace or internet access.
Audit only the supplied pack; mark missing evidence `UNVERIFIABLE_FROM_PACK`.

## Questions
1. Does the example excerpt state a measurable acceptance criterion?

## Output format
- Model/harness line and UTC timestamp
- `VERDICT: approved | changes-requested`
- Findings `F-01...` tagged `BLOCKING` or `NON-BLOCKING`, with pack evidence pointers
- Keep the reply under 120 lines; do not edit code.

## 02_EXCERPT.md
# Example Study Excerpt

Goal: demonstrate a bounded, secret-free pack.

Acceptance criterion: the example command exits with status 0.
