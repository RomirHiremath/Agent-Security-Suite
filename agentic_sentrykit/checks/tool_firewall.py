"""Tool firewall check."""

from typing import List
from ..schema.run_input import RunInput, Finding, Severity
from ..policy import PolicyFile


def analyze(run: RunInput, policy: PolicyFile) -> List[Finding]:
    """Analyze tool calls against policy allowlist."""
    findings = []
    
    if not policy.policy.allowed_tool_names:
        return findings  # No restrictions
    
    allowed_tools = set(policy.policy.allowed_tool_names)
    
    for tool_call in run.tool_calls:
        if tool_call.name not in allowed_tools:
            findings.append(Finding(
                id="TF001",
                kind="tool_firewall",
                title=f"Unauthorized tool call: {tool_call.name}",
                severity=Severity.HIGH,
                rule_ref="ASK:TF:001",
                evidence={
                    "tool_name": tool_call.name,
                    "tool_args": tool_call.args,
                    "allowed_tools": list(allowed_tools)
                },
                remediation=f"Remove unauthorized tool calls or add '{tool_call.name}' to the allowed tools list."
            ))
    
    return findings
