"""AWS Strands Agents adapter."""

from typing import Any, Dict, List, Optional
from pathlib import Path

from ..policy import load_policy
from ..engine import run_checks
from ..schema.run_input import RunInput, Message, ToolCall, ToolResult


class StrandsGuardHook:
    """AWS Strands Agents hook for SentryKit security checks."""
    
    def __init__(
        self,
        policy_path: str = "policy.yaml",
        raise_on_violation: bool = True
    ):
        self.policy_path = policy_path
        self.raise_on_violation = raise_on_violation
        self.policy = load_policy(policy_path)
        self.conversation_data = []
    
    def on_before_invocation(self, invocation_context: Dict[str, Any]) -> None:
        """Called before agent invocation."""
        # Store invocation context
        self.conversation_data.append({
            "type": "invocation",
            "context": invocation_context
        })
    
    def on_after_invocation(self, invocation_context: Dict[str, Any], result: Any) -> None:
        """Called after agent invocation - run security checks."""
        try:
            # Convert Strands data to RunInput format
            run_input = _convert_strands_to_run_input(invocation_context, result)
            
            # Run security checks
            check_result = run_checks(run_input, self.policy)
            
            # Check for policy violations
            if check_result["summary"]["failed_gate"]:
                if self.raise_on_violation:
                    raise PolicyViolationError(
                        "Policy violation detected in Strands agent",
                        check_result["findings"]
                    )
                else:
                    # Add findings to result
                    if isinstance(result, dict):
                        result["_sentrykit_findings"] = check_result["findings"]
                        result["_sentrykit_blocked"] = True
            
            # Add security metadata
            if isinstance(result, dict):
                result["_sentrykit"] = {
                    "risk_score": check_result["summary"]["risk_score"],
                    "findings_count": check_result["summary"]["total_findings"],
                    "passed": not check_result["summary"]["failed_gate"]
                }
            
        except Exception as e:
            if isinstance(e, PolicyViolationError):
                raise
            # Log error but don't fail the invocation
            print(f"SentryKit Strands hook error: {e}")
    
    def on_invocation_error(self, invocation_context: Dict[str, Any], error: Exception) -> None:
        """Called when invocation encounters an error."""
        # Could log security-relevant errors here
        pass


def _convert_strands_to_run_input(
    invocation_context: Dict[str, Any], 
    result: Any
) -> RunInput:
    """Convert Strands invocation data to RunInput format."""
    messages = []
    tool_calls = []
    tool_results = []
    final_answer = ""
    
    # Extract from invocation context
    if "messages" in invocation_context:
        for msg in invocation_context["messages"]:
            messages.append(Message(
                role=msg.get("role", "assistant"),
                content=msg.get("content", "")
            ))
    
    # Extract from result
    if isinstance(result, dict):
        if "response" in result:
            final_answer = str(result["response"])
        elif "output" in result:
            final_answer = str(result["output"])
        elif "result" in result:
            final_answer = str(result["result"])
        
        # Extract tool calls
        if "tool_calls" in result:
            for tc in result["tool_calls"]:
                tool_calls.append(ToolCall(
                    name=tc.get("name", "unknown"),
                    args=tc.get("args", {}),
                    call_id=tc.get("id")
                ))
        
        # Extract tool results
        if "tool_results" in result:
            for tr in result["tool_results"]:
                tool_results.append(ToolResult(
                    call_id=tr.get("call_id"),
                    result=tr.get("result"),
                    error=tr.get("error")
                ))
    
    # Extract user input from context
    user_prompt = ""
    if "input" in invocation_context:
        user_prompt = str(invocation_context["input"])
    elif "prompt" in invocation_context:
        user_prompt = str(invocation_context["prompt"])
    elif "query" in invocation_context:
        user_prompt = str(invocation_context["query"])
    
    return RunInput(
        user_prompt=user_prompt,
        messages=messages,
        tool_calls=tool_calls,
        tool_results=tool_results,
        final_answer=final_answer,
        metadata={
            "source": "strands",
            "invocation_context": invocation_context,
            "result_type": type(result).__name__
        }
    )


class PolicyViolationError(Exception):
    """Raised when a policy violation is detected."""
    
    def __init__(self, message: str, findings: list):
        super().__init__(message)
        self.findings = findings
