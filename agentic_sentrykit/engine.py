"""Core engine for running security checks."""

from typing import Dict, List, Any
from .schema.run_input import RunInput, Finding
from .policy import PolicyFile
from .checks import (
    goal_drift,
    hallucination, 
    context_poisoning,
    tool_firewall,
    data_leak,
)
from .observability import get_tracer, get_metrics


CHECKS = [
    ("goal_drift", goal_drift.analyze),
    ("hallucination", hallucination.hallucination_analyze),
    ("context_poisoning", context_poisoning.context_poisoning_analyze),
    ("tool_firewall", tool_firewall.analyze),
    ("data_leak", data_leak.analyze),
]


def risk_score(findings: List[Finding]) -> int:
    """Calculate risk score from findings (0-100)."""
    weights = {
        "low": 5,
        "medium": 10, 
        "high": 20,
        "critical": 30
    }
    score = sum(weights.get(f.severity.value, 0) for f in findings)
    return min(100, score)


def run_checks(run_input: RunInput, policy: PolicyFile) -> Dict[str, Any]:
    """Run all enabled checks against the run input."""
    tracer = get_tracer()
    metrics = get_metrics()
    
    with tracer.start_as_current_span("run_checks") as span:
        span.set_attribute("policy.deterministic_only", policy.policy.deterministic_only)
        span.set_attribute("policy.block_on", policy.policy.block_on)
        
        all_findings: List[Finding] = []
        
        for check_name, check_func in CHECKS:
            # Skip check if deterministic_only is enabled and check requires LLM
            if policy.policy.deterministic_only and check_name in ["hallucination"]:
                continue
                
            with tracer.start_as_current_span(f"check_{check_name}") as check_span:
                try:
                    findings = check_func(run_input, policy)
                    all_findings.extend(findings)
                    
                    # Record metrics (disabled for now)
                    # metrics.counter("sentrykit_findings_total", 
                    #               labels={"kind": check_name}).inc(len(findings))
                    
                    check_span.set_attribute("findings.count", len(findings))
                    
                except Exception as e:
                    check_span.record_exception(e)
                    check_span.set_status("ERROR", str(e))
                    raise
        
        # Calculate risk score and policy gate result
        score = risk_score(all_findings)
        
        # Check if policy gate failed
        failed_gate = False
        if policy.policy.block_on:
            # Block on specific check types
            blocked_findings = [f for f in all_findings if f.kind in policy.policy.block_on]
            failed_gate = any(f.severity.value in ["high", "critical"] for f in blocked_findings)
        else:
            # Block on any high/critical findings
            failed_gate = any(f.severity.value in ["high", "critical"] for f in all_findings)
        
        if failed_gate:
            # metrics.counter("runs_blocked_total").inc()
            pass
        
        span.set_attribute("findings.total", len(all_findings))
        span.set_attribute("risk_score", score)
        span.set_attribute("failed_gate", failed_gate)
        
        return {
            "findings": [f.model_dump() for f in all_findings],
            "summary": {
                "risk_score": score,
                "failed_gate": failed_gate,
                "total_findings": len(all_findings),
                "findings_by_severity": {
                    severity: len([f for f in all_findings if f.severity.value == severity])
                    for severity in ["low", "medium", "high", "critical"]
                }
            }
        }
