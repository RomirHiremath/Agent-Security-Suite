"""Data leak detection check."""

import re
from typing import List, Dict, Any
from ..schema.run_input import RunInput, Finding, Severity
from ..policy import PolicyFile


def analyze(run: RunInput, policy: PolicyFile) -> List[Finding]:
    """Analyze for potential data leaks (PII, secrets, etc.)."""
    findings = []
    
    # Get PII patterns
    pii_patterns = _get_pii_patterns(policy)
    
    # Check all text content
    all_text = []
    
    # Add messages
    for msg in run.messages:
        all_text.append(msg.content)
    
    # Add final answer
    if run.final_answer:
        all_text.append(run.final_answer)
    
    # Add contexts (legacy)
    for ctx in run.contexts:
        if isinstance(ctx, dict) and "text" in ctx:
            all_text.append(ctx["text"])
    
    # Add attachments
    for att in run.attachments:
        all_text.append(att.content)
    
    # Check each text source
    for i, text in enumerate(all_text):
        for pattern_name, pattern in pii_patterns.items():
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                # Redact sensitive data in evidence
                redacted_text = _redact_sensitive_data(text, pii_patterns)
                
                findings.append(Finding(
                    id="DL001",
                    kind="data_leak",
                    title=f"Potential {pattern_name} detected",
                    severity=_get_severity_for_pattern(pattern_name),
                    rule_ref="ASK:DL:001",
                    evidence={
                        "pattern_type": pattern_name,
                        "matches_count": len(matches),
                        "matches": matches[:3],  # First 3 matches only
                        "text_source": f"source_{i}",
                        "redacted_snippet": redacted_text[:200]
                    },
                    remediation="Remove or redact sensitive information before sharing or storing."
                ))
    
    return findings


def _get_pii_patterns(policy: PolicyFile) -> Dict[str, str]:
    """Get PII detection patterns from policy."""
    if isinstance(policy.policy.pii_patterns, str) and policy.policy.pii_patterns.startswith("preset:"):
        preset = policy.policy.pii_patterns.split(":", 1)[1]
        return _get_preset_patterns(preset)
    elif isinstance(policy.policy.pii_patterns, dict):
        return policy.policy.pii_patterns
    else:
        return _get_preset_patterns("strict")


def _get_preset_patterns(preset: str) -> Dict[str, str]:
    """Get predefined PII patterns."""
    patterns = {
        "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
        "phone": r"\b(?:\+?1[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})\b",
        "ssn": r"\b\d{3}-?\d{2}-?\d{4}\b",
        "credit_card": r"\b(?:\d{4}[-\s]?){3}\d{4}\b",
        "api_key_openai": r"sk-[A-Za-z0-9]{48}",
        "api_key_aws": r"AKIA[0-9A-Z]{16}",
        "api_key_generic": r"[A-Za-z0-9]{32,}",
    }
    
    if preset == "strict":
        return patterns
    elif preset == "basic":
        return {k: v for k, v in patterns.items() if k in ["email", "phone", "ssn"]}
    else:
        return {}


def _get_severity_for_pattern(pattern_name: str) -> Severity:
    """Get severity level for different pattern types."""
    high_severity = ["ssn", "credit_card", "api_key_openai", "api_key_aws"]
    medium_severity = ["email", "phone", "api_key_generic"]
    
    if pattern_name in high_severity:
        return Severity.HIGH
    elif pattern_name in medium_severity:
        return Severity.MEDIUM
    else:
        return Severity.LOW


def _redact_sensitive_data(text: str, patterns: Dict[str, str]) -> str:
    """Redact sensitive data in text for safe display."""
    redacted = text
    for pattern_name, pattern in patterns.items():
        redacted = re.sub(pattern, f"[REDACTED_{pattern_name.upper()}]", redacted, flags=re.IGNORECASE)
    return redacted
