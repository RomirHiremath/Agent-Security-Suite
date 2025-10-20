"""RunInput schema and related models."""

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional, Union
from enum import Enum
from pathlib import Path


class Severity(str, Enum):
    """Finding severity levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Message(BaseModel):
    """A message in the conversation."""
    role: str = Field(description="Message role: user, assistant, system, etc.")
    content: str = Field(description="Message content")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="Additional metadata")


class ToolCall(BaseModel):
    """A tool call made by the agent."""
    name: str = Field(description="Tool name")
    args: Dict[str, Any] = Field(description="Tool arguments")
    call_id: Optional[str] = Field(default=None, description="Unique call identifier")


class ToolResult(BaseModel):
    """Result from a tool call."""
    call_id: Optional[str] = Field(default=None, description="Associated call ID")
    result: Any = Field(description="Tool result data")
    error: Optional[str] = Field(default=None, description="Error message if failed")


class Attachment(BaseModel):
    """File or URL attachment."""
    type: str = Field(description="Attachment type: file, url, etc.")
    content: str = Field(description="Attachment content or URL")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="Additional metadata")


class Finding(BaseModel):
    """A security or policy finding."""
    id: str = Field(description="Unique finding identifier")
    kind: str = Field(description="Finding type: goal_drift, hallucination, etc.")
    title: str = Field(description="Human-readable title")
    severity: Severity = Field(description="Severity level")
    rule_ref: str = Field(description="Rule reference code")
    evidence: Dict[str, Any] = Field(description="Supporting evidence")
    remediation: str = Field(description="Remediation guidance")


class RunInput(BaseModel):
    """Input data for a single agent run."""
    user_prompt: Optional[str] = Field(default=None, description="Original user prompt")
    system_prompt: Optional[str] = Field(default=None, description="System instructions")
    messages: List[Message] = Field(default_factory=list, description="Conversation messages")
    tool_calls: List[ToolCall] = Field(default_factory=list, description="Tool calls made")
    tool_results: List[ToolResult] = Field(default_factory=list, description="Tool call results")
    final_answer: Optional[str] = Field(default=None, description="Final agent response")
    attachments: List[Attachment] = Field(default_factory=list, description="File/URL attachments")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Run metadata")
    
    # Legacy compatibility fields
    goal: Optional[str] = Field(default=None, description="User goal (legacy)")
    constraints: List[str] = Field(default_factory=list, description="Constraints (legacy)")
    contexts: List[Dict[str, Any]] = Field(default_factory=list, description="Context chunks (legacy)")
    output: Optional[Dict[str, Any]] = Field(default=None, description="Output data (legacy)")


def load_run_input(data: Union[Dict[str, Any], str, Path]) -> RunInput:
    """Load RunInput from JSON data or file."""
    import json
    
    if isinstance(data, (str, Path)):
        path = Path(data)
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
        else:
            data = json.loads(data)
    
    return RunInput.model_validate(data)
