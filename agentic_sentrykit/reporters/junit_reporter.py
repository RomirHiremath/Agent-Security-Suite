"""JUnit XML report generator."""

import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, Any


def write_junit(result: Dict[str, Any], path: Path) -> None:
    """Write findings to JUnit XML format."""
    findings = result.get("findings", [])
    summary = result.get("summary", {})
    
    # Create root testsuite element
    testsuite = ET.Element("testsuite")
    testsuite.set("name", "agentic-sentrykit")
    testsuite.set("tests", str(len(findings)))
    testsuite.set("failures", str(sum(1 for f in findings if f.get("severity") in ["high", "critical"])))
    testsuite.set("errors", "0")
    testsuite.set("time", "0.0")
    
    # Add properties
    properties = ET.SubElement(testsuite, "properties")
    
    prop_risk_score = ET.SubElement(properties, "property")
    prop_risk_score.set("name", "risk_score")
    prop_risk_score.set("value", str(summary.get("risk_score", 0)))
    
    prop_failed_gate = ET.SubElement(properties, "property")
    prop_failed_gate.set("name", "failed_gate")
    prop_failed_gate.set("value", str(summary.get("failed_gate", False)).lower())
    
    prop_total_findings = ET.SubElement(properties, "property")
    prop_total_findings.set("name", "total_findings")
    prop_total_findings.set("value", str(summary.get("total_findings", 0)))
    
    # Add test cases for each finding
    for finding in findings:
        testcase = ET.SubElement(testsuite, "testcase")
        testcase.set("name", f"{finding.get('kind', 'unknown')}::{finding.get('id', 'unknown')}")
        testcase.set("classname", "agentic_sentrykit.checks")
        testcase.set("time", "0.0")
        
        # Add failure if severity is high or critical
        severity = finding.get("severity", "low")
        if severity in ["high", "critical"]:
            failure = ET.SubElement(testcase, "failure")
            failure.set("message", finding.get("title", "Security Finding"))
            failure.set("type", finding.get("kind", "security"))
            
            # Add detailed failure information
            failure_text = f"Severity: {severity.upper()}\n"
            failure_text += f"Rule: {finding.get('rule_ref', 'N/A')}\n"
            failure_text += f"Remediation: {finding.get('remediation', 'N/A')}\n"
            
            if finding.get("evidence"):
                failure_text += f"\nEvidence:\n{_format_evidence(finding['evidence'])}"
            
            failure.text = failure_text
        
        # Add system-out with evidence for all findings
        system_out = ET.SubElement(testcase, "system-out")
        system_out.text = f"Finding: {finding.get('title', 'N/A')}\n"
        system_out.text += f"Evidence: {_format_evidence(finding.get('evidence', {}))}"
    
    # Create element tree and write to file
    tree = ET.ElementTree(testsuite)
    ET.indent(tree, space="  ", level=0)  # Pretty print
    
    with open(path, "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
        tree.write(f, encoding="unicode")


def _format_evidence(evidence: dict) -> str:
    """Format evidence dictionary for display."""
    if not evidence:
        return "None"
    
    lines = []
    for key, value in evidence.items():
        if isinstance(value, (list, dict)):
            lines.append(f"{key}: {str(value)[:200]}...")
        else:
            lines.append(f"{key}: {str(value)[:200]}")
    
    return "\n".join(lines)
