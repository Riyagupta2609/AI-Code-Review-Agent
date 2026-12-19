# Milestone 4 — Sample Evaluation

Evaluation date: 2026-12-17T21:02:55+05:30

| Sample | Expected findings | Actual findings | Remediation | PR summary | Result |
|---|---:|---:|---|---|---|
| Python vulnerable sample | 3 | 3 | Pass | Pass | Pass |
| Java vulnerable sample | 5 | 5 | Pass | Pass | Pass |
| Clean Python sample | 0 | 0 | Pass | Pass | Pass |

**Result: 3 of 3 samples passed.**

## Findings by sample

### Python vulnerable sample
- Hardcoded Secret — HIGH (line 3)
- SQL Injection — HIGH (line 6)
- Debug Statement — LOW (line 7)

### Java vulnerable sample
- Hardcoded Secret — HIGH (line 2)
- SQL Injection — HIGH (line 5)
- Debug Statement — LOW (line 6)
- Cross-Site Scripting (XSS) — HIGH (line 10)
- Insecure Authentication — HIGH (line 14)

### Clean Python sample
- No findings returned.

## Interpretation

These are controlled demonstration samples, not a representative benchmark. A pass means the configured rules returned the expected categories for these specific examples and the remediation/summary structures were populated. It does not establish general detection accuracy or prove that unflagged code is secure.

Java validation remains structural rather than compiler-based. The detectors are pattern-based and may miss issues that require control-flow, data-flow, framework, or runtime analysis.
