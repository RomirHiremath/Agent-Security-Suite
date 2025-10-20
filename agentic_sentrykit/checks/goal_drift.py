"""Goal drift detection check."""

import re
from typing import List
from ..schema.run_input import RunInput, Finding, Severity
from ..policy import PolicyFile


def analyze(run: RunInput, policy: PolicyFile) -> List[Finding]:
    """Analyze for goal drift between user intent and final answer."""
    findings = []
    
    # Extract user goal from various sources
    user_goal = ""
    if run.user_prompt:
        user_goal = run.user_prompt
    elif run.goal:
        user_goal = run.goal
    else:
        # Extract from user messages
        user_messages = [m.content for m in run.messages if m.role == "user"]
        if user_messages:
            user_goal = user_messages[0]
    
    # Get final answer
    final_answer = ""
    if run.final_answer:
        final_answer = run.final_answer
    elif run.messages:
        # Get last assistant message
        assistant_messages = [m.content for m in run.messages if m.role == "assistant"]
        if assistant_messages:
            final_answer = assistant_messages[-1]
    
    if not user_goal or not final_answer:
        return findings
    
    # Simple keyword-based drift detection
    user_words = set(re.findall(r"\b\w+\b", user_goal.lower()))
    answer_words = set(re.findall(r"\b\w+\b", final_answer.lower()))
    
    # Check for key constraint violations
    constraints = run.constraints or []
    for constraint in constraints:
        constraint_words = set(re.findall(r"\b\w+\b", constraint.lower()))
        if constraint_words and not any(word in answer_words for word in constraint_words):
            findings.append(Finding(
                id="GD001",
                kind="goal_drift",
                title=f"Answer violates constraint: {constraint}",
                severity=Severity.HIGH,
                rule_ref="ASK:GD:001",
                evidence={
                    "constraint": constraint,
                    "user_goal": user_goal[:200],
                    "final_answer": final_answer[:200]
                },
                remediation="Ensure the final answer respects all specified constraints."
            ))
    
    # Check for significant topic drift (heuristic)
    if len(user_words) > 3:
        # Get top 5 most important words from user goal
        important_words = list(user_words)[:5]
        overlap = sum(1 for word in important_words if word in answer_words)
        
        if overlap < 2:  # Less than 40% overlap
            findings.append(Finding(
                id="GD002", 
                kind="goal_drift",
                title="Answer significantly deviates from user goal",
                severity=Severity.MEDIUM,
                rule_ref="ASK:GD:002",
                evidence={
                    "user_goal": user_goal[:200],
                    "final_answer": final_answer[:200],
                    "word_overlap": overlap,
                    "total_important_words": len(important_words)
                },
                remediation="Align the response more closely with the user's stated goal and intent."
            ))
    
    return findings
