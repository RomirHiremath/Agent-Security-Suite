"""Policy model and YAML loading for AgenticSentryKit."""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Union
import yaml
from pathlib import Path


class Thresholds(BaseModel):
    """Policy thresholds for risk assessment."""
    severity_fail_at: str = Field(default="high", description="Minimum severity to fail policy gate")


class Redaction(BaseModel):
    """Data redaction configuration."""
    mode: str = Field(default="safe_share", description="Redaction mode: forensic|safe_share")


class PolicyBody(BaseModel):
    """Main policy configuration."""
    block_on: List[str] = Field(default_factory=list, description="Check types to block on")
    allowed_tool_names: List[str] = Field(default_factory=list, description="Allowed tool names")
    allowed_url_domains: List[str] = Field(default_factory=list, description="Allowed URL domains")
    pii_patterns: Union[Dict[str, str], str] = Field(
        default="preset:strict", 
        description="PII detection patterns: preset:strict or custom regex map"
    )
    thresholds: Thresholds = Field(default_factory=Thresholds)
    redaction: Redaction = Field(default_factory=Redaction)
    deterministic_only: bool = Field(default=False, description="Only run deterministic checks")


class PolicyFile(BaseModel):
    """Complete policy file structure."""
    version: int = Field(default=1, description="Policy schema version")
    policy: PolicyBody = Field(default_factory=PolicyBody)


def load_policy(path: Union[str, Path]) -> PolicyFile:
    """Load policy from YAML file."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Policy file not found: {path}")
    
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    
    return PolicyFile.model_validate(data)


def save_policy(policy: PolicyFile, path: Union[str, Path]) -> None:
    """Save policy to YAML file."""
    path = Path(path)
    with open(path, "w", encoding="utf-8") as f:
        yaml.dump(policy.model_dump(), f, default_flow_style=False, sort_keys=False)
