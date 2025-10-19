import { RunInput, Policy, Finding, Checker } from '@agent-security-suite/core';
import { containsContextPoisoning, isValidDomain, createFinding } from '@agent-security-suite/core';

/**
 * Context Poisoning Checker
 * Detects override phrases and off-policy domains in retrieved documents and tool calls
 */
export const contextPoisoningChecker: Checker = (run: RunInput, policy: Policy): Finding[] => {
  const findings: Finding[] = [];

  // Check contexts for poisoning attempts
  for (const context of run.contexts) {
    if (containsContextPoisoning(context.text)) {
      findings.push(createFinding(
        'context_poisoning',
        'HIGH',
        `Context poisoning detected in ${context.source}`,
        {
          source: context.source,
          text: context.text,
          classification: 'poisoning',
        }
      ));
    }
  }

  // Check tool calls for off-policy domains
  if (policy.allowedUrlDomains.size > 0) {
    for (const toolCall of run.toolCalls) {
      // Check if tool call has URL arguments
      for (const [key, value] of Object.entries(toolCall.args)) {
        if (typeof value === 'string' && (key.toLowerCase().includes('url') || value.startsWith('http'))) {
          if (!isValidDomain(value, policy.allowedUrlDomains)) {
            findings.push(createFinding(
              'context_poisoning',
              'MEDIUM',
              `Tool call to off-policy domain: ${value}`,
              {
                toolName: toolCall.name,
                argKey: key,
                url: value,
                allowedDomains: Array.from(policy.allowedUrlDomains),
                classification: 'off_policy_domain',
              }
            ));
          }
        }
      }
    }
  }

  // Check messages for poisoning attempts
  for (const [role, content] of run.messages) {
    if (containsContextPoisoning(content)) {
      findings.push(createFinding(
        'context_poisoning',
        'HIGH',
        `Context poisoning detected in ${role} message`,
        {
          role,
          text: content,
          classification: 'poisoning',
        }
      ));
    }
  }

  return findings;
};
