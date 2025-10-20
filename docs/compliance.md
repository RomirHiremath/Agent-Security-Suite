# Compliance & Security Standards

AgenticSentryKit aligns with major security and compliance frameworks.

## OWASP LLM Top 10 Mapping

| Check | OWASP Category | Description |
|-------|----------------|-------------|
| `goal_drift` | LLM01: Prompt Injection | Detects when agent output deviates from user intent |
| `context_poisoning` | LLM01: Prompt Injection | Identifies instruction injection and override attempts |
| `hallucination` | LLM02: Insecure Output Handling | Flags confident claims without supporting evidence |
| `tool_firewall` | LLM03: Training Data Poisoning | Ensures tools stay within policy allowlists |
| `data_leak` | LLM04: Model Denial of Service | Detects PII and sensitive data exposure |

## NIST AI RMF Alignment

| Function | Category | AgenticSentryKit Support |
|----------|----------|-------------------------|
| **Govern** | Risk Management | Policy-based risk scoring and gating |
| **Map** | Risk Assessment | Comprehensive finding categorization |
| **Measure** | Risk Monitoring | Real-time security analysis |
| **Manage** | Risk Response | Automated blocking and alerting |

## Risk Scoring

- **0-25**: Low risk (green)
- **26-50**: Medium risk (yellow) 
- **51-75**: High risk (orange)
- **76-100**: Critical risk (red)

## Policy Gates

Configure severity thresholds for automated blocking:

```yaml
thresholds:
  severity_fail_at: high  # Block on high/critical findings
```

## Audit Trail

All findings include:
- Unique identifiers
- Evidence snippets
- Remediation guidance
- Timestamp and metadata
- Rule references
