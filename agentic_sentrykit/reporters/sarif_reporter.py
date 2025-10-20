"""SARIF report generator."""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any


def write_sarif(result: Dict[str, Any], path: Path) -> None:
    """Write findings to SARIF 2.1 format."""
    findings = result.get("findings", [])
    summary = result.get("summary", {})
    
    # SARIF 2.1 structure
    sarif = {
        "$schema": "https://raw.githubusercontent.com/oasis-tcs/sarif-spec/master/Schemata/sarif-schema-2.1.0.json",
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "AgenticSentryKit",
                        "version": "0.1.0",
                        "informationUri": "https://github.com/varundataquest/AgenticSentryKit",
                        "rules": _build_rules(findings)
                    }
                },
                "results": _build_results(findings),
                "invocations": [
                    {
                        "executionSuccessful": not summary.get("failed_gate", False),
                        "exitCode": 2 if summary.get("failed_gate", False) else 0,
                        "toolExecutionNotifications": [
                            {
                                "descriptor": {
                                    "id": "summary"
                                },
                                "message": {
                                    "text": f"Risk Score: {summary.get('risk_score', 0)}/100, "
                                           f"Total Findings: {summary.get('total_findings', 0)}"
                                }
                            }
                        ]
                    }
                ]
            }
        ]
    }
    
    with open(path, "w", encoding="utf-8") as f:
        json.dump(sarif, f, indent=2, ensure_ascii=False)


def _build_rules(findings: list) -> list:
    """Build SARIF rules from findings."""
    rules = {}
    
    for finding in findings:
        rule_id = finding.get("rule_ref", finding.get("id", "UNKNOWN"))
        if rule_id not in rules:
            rules[rule_id] = {
                "id": rule_id,
                "name": finding.get("title", "Security Finding"),
                "shortDescription": {
                    "text": finding.get("title", "Security Finding")
                },
                "fullDescription": {
                    "text": finding.get("remediation", "No remediation provided")
                },
                "defaultConfiguration": {
                    "level": _severity_to_sarif_level(finding.get("severity", "medium"))
                },
                "properties": {
                    "category": finding.get("kind", "security"),
                    "tags": [finding.get("kind", "security")]
                }
            }
    
    return list(rules.values())


def _build_results(findings: list) -> list:
    """Build SARIF results from findings."""
    results = []
    
    for finding in findings:
        result = {
            "ruleId": finding.get("rule_ref", finding.get("id", "UNKNOWN")),
            "level": _severity_to_sarif_level(finding.get("severity", "medium")),
            "message": {
                "text": finding.get("title", "Security Finding")
            },
            "locations": [
                {
                    "physicalLocation": {
                        "artifactLocation": {
                            "uri": "agent_run"
                        },
                        "region": {
                            "startLine": 1,
                            "startColumn": 1
                        }
                    }
                }
            ],
            "properties": {
                "evidence": finding.get("evidence", {}),
                "remediation": finding.get("remediation", ""),
                "kind": finding.get("kind", "security")
            }
        }
        
        # Add evidence as attachments if present
        evidence = finding.get("evidence", {})
        if evidence:
            result["attachments"] = [
                {
                    "description": {
                        "text": "Evidence data"
                    },
                    "artifacts": [
                        {
                            "location": {
                                "uri": "evidence.json"
                            },
                            "contents": {
                                "text": json.dumps(evidence, indent=2)
                            }
                        }
                    ]
                }
            ]
        
        results.append(result)
    
    return results


def _severity_to_sarif_level(severity: str) -> str:
    """Convert severity to SARIF level."""
    severity_map = {
        "critical": "error",
        "high": "error", 
        "medium": "warning",
        "low": "note"
    }
    return severity_map.get(severity.lower(), "warning")
