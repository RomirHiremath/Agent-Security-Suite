"""Microsoft AutoGen adapter."""

from typing import Any, Dict, List, Optional
from pathlib import Path

from ..policy import load_policy
from ..engine import run_checks
from ..schema.run_input import RunInput, Message, ToolCall, ToolResult


def register_autogen_guard(
    policy_path: str = "policy.yaml",
    raise_on_violation: bool = True
) -> None:
    """Register SentryKit guard with AutoGen."""
    policy = load_policy(policy_path)
    
    def guard_reply(recipient, messages, sender, config):
        """Guard function for AutoGen replies."""
        try:
            # Convert AutoGen messages to RunInput format
            run_input = _convert_autogen_to_run_input(messages, recipient, sender)
            
            # Run security checks
            result = run_checks(run_input, policy)
            
            # Check for policy violations
            if result["summary"]["failed_gate"]:
                if raise_on_violation:
                    raise PolicyViolationError(
                        "Policy violation detected in AutoGen conversation",
                        result["findings"]
                    )
                else:
                    # Return a blocked response
                    return False, "Response blocked due to policy violation"
            
            # Add security metadata to config
            if config is None:
                config = {}
            config["_sentrykit"] = {
                "risk_score": result["summary"]["risk_score"],
                "findings_count": result["summary"]["total_findings"],
                "passed": not result["summary"]["failed_gate"]
            }
            
            return True, None
            
        except Exception as e:
            if isinstance(e, PolicyViolationError):
                raise
            # Log error but don't block the conversation
            print(f"SentryKit AutoGen guard error: {e}")
            return True, None
    
    # Register the guard function
    # Note: This is a simplified implementation
    # In practice, you'd need to integrate with AutoGen's actual hook system
    _register_guard_function(guard_reply)


def _convert_autogen_to_run_input(
    messages: List[Any], 
    recipient: Any, 
    sender: Any
) -> RunInput:
    """Convert AutoGen messages to RunInput format."""
    run_messages = []
    tool_calls = []
    tool_results = []
    final_answer = ""
    
    # Convert messages
    for msg in messages:
        if hasattr(msg, 'content'):
            role = getattr(msg, 'role', 'assistant')
            content = msg.content
            
            run_messages.append(Message(role=role, content=content))
            
            # Check for tool calls in message
            if hasattr(msg, 'tool_calls') and msg.tool_calls:
                for tc in msg.tool_calls:
                    tool_calls.append(ToolCall(
                        name=getattr(tc, 'name', 'unknown'),
                        args=getattr(tc, 'args', {}),
                        call_id=getattr(tc, 'id', None)
                    ))
            
            # Check for tool results
            if hasattr(msg, 'tool_results') and msg.tool_results:
                for tr in msg.tool_results:
                    tool_results.append(ToolResult(
                        call_id=getattr(tr, 'call_id', None),
                        result=getattr(tr, 'result', None),
                        error=getattr(tr, 'error', None)
                    ))
    
    # Get final answer from last message
    if run_messages:
        final_answer = run_messages[-1].content
    
    return RunInput(
        messages=run_messages,
        tool_calls=tool_calls,
        tool_results=tool_results,
        final_answer=final_answer,
        metadata={
            "source": "autogen",
            "recipient": str(recipient) if recipient else None,
            "sender": str(sender) if sender else None
        }
    )


def _register_guard_function(guard_func):
    """Register guard function with AutoGen system."""
    # This is a placeholder - in practice, you'd need to integrate
    # with AutoGen's actual hook/guard system
    # For now, we'll just store it globally
    global _autogen_guard
    _autogen_guard = guard_func


class PolicyViolationError(Exception):
    """Raised when a policy violation is detected."""
    
    def __init__(self, message: str, findings: list):
        super().__init__(message)
        self.findings = findings
