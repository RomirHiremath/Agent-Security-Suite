"""LangChain callback adapter."""

from typing import Any, Dict, List, Optional
from pathlib import Path

from ..policy import load_policy
from ..engine import run_checks
from ..schema.run_input import RunInput, Message, ToolCall, ToolResult


class SentryKitCallback:
    """LangChain callback for SentryKit security checks."""
    
    def __init__(
        self,
        policy_path: str = "policy.yaml",
        raise_on_violation: bool = True
    ):
        self.policy_path = policy_path
        self.raise_on_violation = raise_on_violation
        self.policy = load_policy(policy_path)
        self.messages = []
        self.tool_calls = []
        self.tool_results = []
        self.final_output = ""
    
    def on_llm_start(self, serialized: Dict[str, Any], prompts: List[str], **kwargs) -> None:
        """Called when LLM starts."""
        # Store initial prompts
        for prompt in prompts:
            self.messages.append(Message(role="user", content=prompt))
    
    def on_llm_end(self, response: Any, **kwargs) -> None:
        """Called when LLM ends."""
        # Extract response content
        if hasattr(response, 'generations') and response.generations:
            for generation in response.generations:
                if generation and len(generation) > 0:
                    content = generation[0].text if hasattr(generation[0], 'text') else str(generation[0])
                    self.messages.append(Message(role="assistant", content=content))
                    self.final_output = content
    
    def on_tool_start(self, serialized: Dict[str, Any], input_str: str, **kwargs) -> None:
        """Called when tool starts."""
        tool_name = serialized.get("name", "unknown_tool")
        self.tool_calls.append(ToolCall(
            name=tool_name,
            args={"input": input_str},
            call_id=kwargs.get("run_id")
        ))
    
    def on_tool_end(self, output: str, **kwargs) -> None:
        """Called when tool ends."""
        self.tool_results.append(ToolResult(
            call_id=kwargs.get("run_id"),
            result=output,
            error=None
        ))
    
    def on_chain_end(self, outputs: Dict[str, Any], **kwargs) -> None:
        """Called when chain ends - run security checks."""
        try:
            # Create RunInput from collected data
            run_input = RunInput(
                messages=self.messages,
                tool_calls=self.tool_calls,
                tool_results=self.tool_results,
                final_answer=self.final_output,
                metadata={"source": "langchain", "outputs": outputs}
            )
            
            # Run security checks
            result = run_checks(run_input, self.policy)
            
            # Check for policy violations
            if result["summary"]["failed_gate"]:
                if self.raise_on_violation:
                    raise PolicyViolationError(
                        "Policy violation detected in LangChain run",
                        result["findings"]
                    )
                else:
                    # Add findings to outputs
                    outputs["_sentrykit_findings"] = result["findings"]
                    outputs["_sentrykit_blocked"] = True
            
            # Add security metadata
            outputs["_sentrykit"] = {
                "risk_score": result["summary"]["risk_score"],
                "findings_count": result["summary"]["total_findings"],
                "passed": not result["summary"]["failed_gate"]
            }
            
        except Exception as e:
            if isinstance(e, PolicyViolationError):
                raise
            # Log error but don't fail the chain
            print(f"SentryKit callback error: {e}")
    
    def on_chain_error(self, error: Exception, **kwargs) -> None:
        """Called when chain encounters an error."""
        # Could log security-relevant errors here
        pass


class PolicyViolationError(Exception):
    """Raised when a policy violation is detected."""
    
    def __init__(self, message: str, findings: list):
        super().__init__(message)
        self.findings = findings
