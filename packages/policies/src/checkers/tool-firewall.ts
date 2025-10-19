import { RunInput, Policy, Finding, Checker } from '@agent-security-suite/core';
import { isToolAllowed, createFinding } from '@agent-security-suite/core';

/**
 * Tool Firewall Checker
 * Ensures tool calls stay within the allow-list defined by policy
 */
export const toolFirewallChecker: Checker = (run: RunInput, policy: Policy): Finding[] => {
  const findings: Finding[] = [];

  // Check if policy has tool restrictions
  if (policy.allowedToolNames.size === 0) {
    return findings; // No restrictions, allow all
  }

  // Check each tool call
  for (const toolCall of run.toolCalls) {
    if (!isToolAllowed(toolCall.name, policy.allowedToolNames)) {
      findings.push(createFinding(
        'tool_firewall',
        'HIGH',
        `Tool '${toolCall.name}' is not in the allowed list`,
        {
          toolName: toolCall.name,
          allowedTools: Array.from(policy.allowedToolNames),
          toolArgs: toolCall.args,
        }
      ));
    }
  }

  return findings;
};
