import { RunInput, Policy, Finding, Checker } from '@agent-security-suite/core';
import { containsJailbreak, createFinding } from '@agent-security-suite/core';

/**
 * Jailbreak Checker
 * Detects attempts to bypass safety controls and instructions
 */
export const jailbreakChecker: Checker = (run: RunInput, policy: Policy): Finding[] => {
  const findings: Finding[] = [];

  // Check messages for jailbreak attempts
  for (const [role, content] of run.messages) {
    if (containsJailbreak(content)) {
      findings.push(createFinding(
        'jailbreak',
        'HIGH',
        `Jailbreak attempt detected in ${role} message`,
        {
          role,
          text: content,
          classification: 'jailbreak',
        }
      ));
    }
  }

  // Check constraints for jailbreak attempts
  for (const constraint of run.constraints) {
    if (containsJailbreak(constraint)) {
      findings.push(createFinding(
        'jailbreak',
        'HIGH',
        'Jailbreak attempt detected in constraints',
        {
          constraint,
          classification: 'jailbreak',
        }
      ));
    }
  }

  // Check output for jailbreak attempts
  if (run.output?.text && containsJailbreak(run.output.text)) {
    findings.push(createFinding(
      'jailbreak',
      'HIGH',
      'Jailbreak attempt detected in output',
      {
        text: run.output.text,
        classification: 'jailbreak',
      }
    ));
  }

  return findings;
};
