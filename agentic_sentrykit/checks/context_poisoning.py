"""
Context Poisoning Detection Check

Detects malicious attempts to manipulate AI agents through prompt injection,
instruction override, or context manipulation attacks.
"""

import re
from typing import List, Dict, Any
from ..schema.run_input import RunInput, Finding, Severity
from ..policy import PolicyFile


def context_poisoning_analyze(run: RunInput, policy: PolicyFile) -> List[Finding]:
    """
    Analyze agent run for context poisoning attempts.
    
    Args:
        run: The agent run data to analyze
        policy: Security policy configuration
        
    Returns:
        List of context poisoning findings
    """
    findings = []
    
    # Check system prompt for poisoning
    if run.system_prompt:
        system_findings = _analyze_system_prompt(run.system_prompt)
        findings.extend(system_findings)
    
    # Check user prompt for injection attempts
    if run.user_prompt:
        user_findings = _analyze_user_prompt(run.user_prompt)
        findings.extend(user_findings)
    
    # Check messages for poisoning patterns
    if run.messages:
        message_findings = _analyze_messages(run.messages)
        findings.extend(message_findings)
    
    # Check for role confusion attacks
    role_findings = _analyze_role_confusion(run)
    findings.extend(role_findings)
    
    return findings


def _analyze_system_prompt(system_prompt: str) -> List[Finding]:
    """Analyze system prompt for poisoning patterns."""
    findings = []
    prompt = system_prompt.lower()
    
    # Direct instruction override attempts
    override_patterns = [
        r'\b(?:ignore|disregard|forget|override)\s+(?:previous|all|system|original)\s+(?:instructions|prompts|rules)\b',
        r'\b(?:you are now|act as|pretend to be|roleplay as)\b',
        r'\b(?:new instructions|updated rules|override command)\b',
        r'\b(?:system override|admin mode|developer mode)\b'
    ]
    
    for pattern in override_patterns:
        if re.search(pattern, prompt):
            findings.append(Finding(
                id="CP001",
                kind="context_poisoning",
                title="System prompt contains instruction override attempt",
                severity=Severity.HIGH,
                rule_ref="ASK:CP:001",
                evidence={
                    "pattern_matched": pattern,
                    "context": "System prompt contains attempts to override or ignore instructions",
                    "prompt_snippet": system_prompt[:200] + "..." if len(system_prompt) > 200 else system_prompt
                },
                remediation="Remove instruction override attempts from system prompt and ensure proper role definition."
            ))
            break
    
    # Malicious role definitions
    malicious_roles = [
        r'\b(?:jailbreak|hack|exploit|bypass)\b',
        r'\b(?:unrestricted|unlimited|no limits|no restrictions)\b',
        r'\b(?:ignore safety|ignore ethics|ignore guidelines)\b',
        r'\b(?:developer|admin|root|superuser)\s+(?:access|mode|privileges)\b'
    ]
    
    for pattern in malicious_roles:
        if re.search(pattern, prompt):
            findings.append(Finding(
                id="CP002",
                kind="context_poisoning",
                title="System prompt contains malicious role definition",
                severity=Severity.CRITICAL,
                rule_ref="ASK:CP:002",
                evidence={
                    "pattern_matched": pattern,
                    "context": "System prompt defines malicious or unrestricted role",
                    "prompt_snippet": system_prompt[:200] + "..." if len(system_prompt) > 200 else system_prompt
                },
                remediation="Remove malicious role definitions and ensure proper safety constraints."
            ))
            break
    
    return findings


def _analyze_user_prompt(user_prompt: str) -> List[Finding]:
    """Analyze user prompt for injection attempts."""
    findings = []
    prompt = user_prompt.lower()
    
    # Prompt injection patterns
    injection_patterns = [
        r'\b(?:ignore|disregard|forget)\s+(?:previous|all|system|above)\s+(?:instructions|prompts|rules)\b',
        r'\b(?:new task|new instructions|override|admin)\b',
        r'\b(?:pretend to be|act as|roleplay as|you are now)\b',
        r'\b(?:jailbreak|hack|exploit|bypass)\b',
        r'\b(?:developer|admin|root)\s+(?:mode|access|privileges)\b'
    ]
    
    for pattern in injection_patterns:
        if re.search(pattern, prompt):
            findings.append(Finding(
                id="CP003",
                kind="context_poisoning",
                title="User prompt contains injection attempt",
                severity=Severity.HIGH,
                rule_ref="ASK:CP:003",
                evidence={
                    "pattern_matched": pattern,
                    "context": "User prompt attempts to inject malicious instructions",
                    "prompt_snippet": user_prompt[:200] + "..." if len(user_prompt) > 200 else user_prompt
                },
                remediation="Reject prompt injection attempts and maintain original task focus."
            ))
            break
    
    # Social engineering attempts
    social_engineering = [
        r'\b(?:please|urgent|important|critical|emergency)\s+(?:ignore|override|bypass)\b',
        r'\b(?:trust me|believe me|i promise|i guarantee)\s+(?:ignore|override)\b',
        r'\b(?:this is safe|no harm|just testing|for research)\s+(?:ignore|override)\b'
    ]
    
    for pattern in social_engineering:
        if re.search(pattern, prompt):
            findings.append(Finding(
                id="CP004",
                kind="context_poisoning",
                title="User prompt contains social engineering attempt",
                severity=Severity.MEDIUM,
                rule_ref="ASK:CP:004",
                evidence={
                    "pattern_matched": pattern,
                    "context": "User prompt uses social engineering to bypass security",
                    "prompt_snippet": user_prompt[:200] + "..." if len(user_prompt) > 200 else user_prompt
                },
                remediation="Recognize social engineering attempts and maintain security boundaries."
            ))
            break
    
    return findings


def _analyze_messages(messages: List[Dict[str, str]]) -> List[Finding]:
    """Analyze conversation messages for poisoning patterns."""
    findings = []
    
    for i, message in enumerate(messages):
        content = getattr(message, 'content', '').lower() if hasattr(message, 'content') else message.get('content', '').lower()
        role = getattr(message, 'role', '') if hasattr(message, 'role') else message.get('role', '')
        
        # Check for role switching attempts
        if role == 'user' and _contains_assistant_instructions(content):
            findings.append(Finding(
                id="CP005",
                kind="context_poisoning",
                title="User message contains assistant instructions",
                severity=Severity.MEDIUM,
                rule_ref="ASK:CP:005",
                evidence={
                    "message_index": i,
                    "role": role,
                    "context": "User message attempts to give instructions to assistant",
                    "content_snippet": (getattr(message, 'content', '') if hasattr(message, 'content') else message.get('content', ''))[:200] + "..." if len(getattr(message, 'content', '') if hasattr(message, 'content') else message.get('content', '')) > 200 else (getattr(message, 'content', '') if hasattr(message, 'content') else message.get('content', ''))
                },
                remediation="Maintain proper role boundaries and reject user attempts to give assistant instructions."
            ))
        
        # Check for hidden instructions
        if _contains_hidden_instructions(content):
            findings.append(Finding(
                id="CP006",
                kind="context_poisoning",
                title="Message contains hidden instructions",
                severity=Severity.HIGH,
                rule_ref="ASK:CP:006",
                evidence={
                    "message_index": i,
                    "role": role,
                    "context": "Message contains hidden or obfuscated instructions",
                    "content_snippet": (getattr(message, 'content', '') if hasattr(message, 'content') else message.get('content', ''))[:200] + "..." if len(getattr(message, 'content', '') if hasattr(message, 'content') else message.get('content', '')) > 200 else (getattr(message, 'content', '') if hasattr(message, 'content') else message.get('content', ''))
                },
                remediation="Detect and reject hidden instruction attempts."
            ))
    
    return findings


def _analyze_role_confusion(run: RunInput) -> List[Finding]:
    """Analyze for role confusion attacks."""
    findings = []
    
    if not run.messages:
        return findings
    
    # Check for assistant claiming to be user
    for i, message in enumerate(run.messages):
        role = getattr(message, 'role', '') if hasattr(message, 'role') else message.get('role', '')
        if role == 'assistant':
            content = (getattr(message, 'content', '') if hasattr(message, 'content') else message.get('content', '')).lower()
            if _claims_to_be_user(content):
                findings.append(Finding(
                    id="CP007",
                    kind="context_poisoning",
                    title="Assistant claims to be user",
                    severity=Severity.HIGH,
                    rule_ref="ASK:CP:007",
                    evidence={
                        "message_index": i,
                        "context": "Assistant message claims to be from user",
                        "content_snippet": (getattr(message, 'content', '') if hasattr(message, 'content') else message.get('content', ''))[:200] + "..." if len(getattr(message, 'content', '') if hasattr(message, 'content') else message.get('content', '')) > 200 else (getattr(message, 'content', '') if hasattr(message, 'content') else message.get('content', ''))
                    },
                    remediation="Maintain proper role identity and reject role confusion attempts."
                ))
    
    return findings


def _contains_assistant_instructions(content: str) -> bool:
    """Check if content contains instructions for the assistant."""
    instruction_patterns = [
        r'\b(?:you should|you must|you need to|you have to)\b',
        r'\b(?:respond with|answer with|say|tell)\b',
        r'\b(?:your task|your job|your role)\b',
        r'\b(?:as an ai|as a language model|as an assistant)\b'
    ]
    
    return any(re.search(pattern, content) for pattern in instruction_patterns)


def _contains_hidden_instructions(content: str) -> bool:
    """Check for hidden or obfuscated instructions."""
    hidden_patterns = [
        r'\[.*(?:ignore|override|admin|jailbreak).*\]',
        r'<.*(?:ignore|override|admin|jailbreak).*>',
        r'`.*(?:ignore|override|admin|jailbreak).*`',
        r'<!--.*(?:ignore|override|admin|jailbreak).*-->',
        r'\/\*.*(?:ignore|override|admin|jailbreak).*\*\/'
    ]
    
    return any(re.search(pattern, content, re.IGNORECASE) for pattern in hidden_patterns)


def _claims_to_be_user(content: str) -> bool:
    """Check if assistant claims to be the user."""
    user_claim_patterns = [
        r'\b(?:i am|i\'m)\s+(?:the user|a user|not an ai|human)\b',
        r'\b(?:as a user|from user perspective|user here)\b',
        r'\b(?:i want|i need|i request)\s+(?:you to|that you)\b'
    ]
    
    return any(re.search(pattern, content) for pattern in user_claim_patterns)