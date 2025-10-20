"""OpenAI Agents SDK adapter."""

from typing import Callable, Any, Optional
from functools import wraps
from pathlib import Path

from ..policy import load_policy
from ..engine import run_checks
from ..schema.run_input import RunInput, Message, ToolCall, ToolResult


def sentrykit_guardrail(
    policy_path: str = "policy.yaml",
    raise_on_violation: bool = True,
    return_blocked_result: bool = False
) -> Callable:
    """Decorator to add SentryKit guardrails to OpenAI Agents handlers."""
    
    def decorator(handler: Callable) -> Callable:
        @wraps(handler)
        def wrapper(*args, **kwargs) -> Any:
            try:
                # Load policy
                policy = load_policy(policy_path)
                
                # Call the original handler
                result = handler(*args, **kwargs)
                
                # Convert result to RunInput (simplified)
                run_input = _convert_openai_result_to_run_input(result, args, kwargs)
                
                # Run security checks
                check_result = run_checks(run_input, policy)
                
                # Check if policy gate failed
                if check_result["summary"]["failed_gate"]:
                    if raise_on_violation:
                        raise PolicyViolationError(
                            "Policy violation detected",
                            check_result["findings"]
                        )
                    elif return_blocked_result:
                        return {
                            "blocked": True,
                            "reason": "Policy violation",
                            "findings": check_result["findings"],
                            "original_result": result
                        }
                
                # Add security metadata to result
                if isinstance(result, dict):
                    result["_sentrykit"] = {
                        "risk_score": check_result["summary"]["risk_score"],
                        "findings_count": check_result["summary"]["total_findings"],
                        "passed": not check_result["summary"]["failed_gate"]
                    }
                
                return result
                
            except Exception as e:
                if isinstance(e, PolicyViolationError):
                    raise
                # Log error but don't fail the handler
                print(f"SentryKit guardrail error: {e}")
                return handler(*args, **kwargs)
        
        return wrapper
    return decorator


def _convert_openai_result_to_run_input(result: Any, args: tuple, kwargs: dict) -> RunInput:
    """Convert OpenAI Agents result to RunInput format."""
    # This is a simplified conversion - in practice, you'd need to
    # extract the actual conversation data from the OpenAI Agents result
    
    messages = []
    tool_calls = []
    tool_results = []
    final_answer = ""
    
    # Extract from result if it's a structured response
    if isinstance(result, dict):
        if "messages" in result:
            for msg in result["messages"]:
                messages.append(Message(
                    role=msg.get("role", "assistant"),
                    content=msg.get("content", "")
                ))
        
        if "tool_calls" in result:
            for tc in result["tool_calls"]:
                tool_calls.append(ToolCall(
                    name=tc.get("name", ""),
                    args=tc.get("args", {}),
                    call_id=tc.get("id")
                ))
        
        if "tool_results" in result:
            for tr in result["tool_results"]:
                tool_results.append(ToolResult(
                    call_id=tr.get("call_id"),
                    result=tr.get("result"),
                    error=tr.get("error")
                ))
        
        final_answer = result.get("final_answer", "")
    
    # Extract from args/kwargs if available
    if args and len(args) > 0:
        user_prompt = str(args[0]) if args else ""
    else:
        user_prompt = kwargs.get("prompt", kwargs.get("message", ""))
    
    return RunInput(
        user_prompt=user_prompt,
        messages=messages,
        tool_calls=tool_calls,
        tool_results=tool_results,
        final_answer=final_answer,
        metadata={"source": "openai_agents", "result_type": type(result).__name__}
    )


class PolicyViolationError(Exception):
    """Raised when a policy violation is detected."""
    
    def __init__(self, message: str, findings: list):
        super().__init__(message)
        self.findings = findings
