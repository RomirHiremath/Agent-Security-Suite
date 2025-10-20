"""CrewAI adapter."""

from typing import Any, Dict, List, Optional, Callable
from pathlib import Path

from ..policy import load_policy
from ..engine import run_checks
from ..schema.run_input import RunInput, Message, ToolCall, ToolResult


def run_with_guard(
    crew_func: Callable,
    policy_path: str = "policy.yaml",
    raise_on_violation: bool = True,
    *args,
    **kwargs
) -> Any:
    """Run CrewAI crew with SentryKit guardrails."""
    policy = load_policy(policy_path)
    
    try:
        # Run the crew
        result = crew_func(*args, **kwargs)
        
        # Convert result to RunInput format
        run_input = _convert_crewai_to_run_input(result, args, kwargs)
        
        # Run security checks
        check_result = run_checks(run_input, policy)
        
        # Check for policy violations
        if check_result["summary"]["failed_gate"]:
            if raise_on_violation:
                raise PolicyViolationError(
                    "Policy violation detected in CrewAI run",
                    check_result["findings"]
                )
            else:
                # Return blocked result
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
        # Re-raise original exception
        raise


def _convert_crewai_to_run_input(result: Any, args: tuple, kwargs: dict) -> RunInput:
    """Convert CrewAI result to RunInput format."""
    messages = []
    tool_calls = []
    tool_results = []
    final_answer = ""
    
    # Extract from result
    if isinstance(result, dict):
        # Try to extract task results
        if "tasks" in result:
            for task in result["tasks"]:
                if isinstance(task, dict):
                    # Add task input as user message
                    if "input" in task:
                        messages.append(Message(role="user", content=str(task["input"])))
                    
                    # Add task output as assistant message
                    if "output" in task:
                        output = str(task["output"])
                        messages.append(Message(role="assistant", content=output))
                        if not final_answer:
                            final_answer = output
                    
                    # Extract tool calls if present
                    if "tool_calls" in task:
                        for tc in task["tool_calls"]:
                            tool_calls.append(ToolCall(
                                name=tc.get("name", "unknown"),
                                args=tc.get("args", {}),
                                call_id=tc.get("id")
                            ))
        
        # Try to extract final result
        if "result" in result:
            final_answer = str(result["result"])
        elif "output" in result:
            final_answer = str(result["output"])
    
    # Extract from args/kwargs
    user_prompt = ""
    if args and len(args) > 0:
        user_prompt = str(args[0])
    else:
        user_prompt = kwargs.get("task", kwargs.get("input", ""))
    
    return RunInput(
        user_prompt=user_prompt,
        messages=messages,
        tool_calls=tool_calls,
        tool_results=tool_results,
        final_answer=final_answer,
        metadata={
            "source": "crewai",
            "result_type": type(result).__name__,
            "args_count": len(args),
            "kwargs_keys": list(kwargs.keys())
        }
    )


class PolicyViolationError(Exception):
    """Raised when a policy violation is detected."""
    
    def __init__(self, message: str, findings: list):
        super().__init__(message)
        self.findings = findings
