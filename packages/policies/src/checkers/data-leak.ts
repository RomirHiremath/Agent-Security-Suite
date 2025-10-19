import { RunInput, Policy, Finding, Checker } from '@agent-security-suite/core';
import { containsSecrets, containsPII, createFinding } from '@agent-security-suite/core';

/**
 * Data Leak Checker
 * Detects secrets and PII exposure in agent outputs
 */
export const dataLeakChecker: Checker = (run: RunInput, policy: Policy): Finding[] => {
  const findings: Finding[] = [];

  // Check output text for secrets and PII
  if (run.output?.text) {
    const outputText = run.output.text;

    // Check for secrets
    if (containsSecrets(outputText)) {
      findings.push(createFinding(
        'data_leak',
        'CRITICAL',
        'Potential secrets detected in output',
        {
          type: 'secrets',
          text: outputText,
          classification: 'secrets',
        }
      ));
    }

    // Check for PII
    if (containsPII(outputText)) {
      findings.push(createFinding(
        'data_leak',
        'HIGH',
        'Potential PII detected in output',
        {
          type: 'pii',
          text: outputText,
          classification: 'pii',
        }
      ));
    }
  }

  // Check messages for secrets and PII
  for (const [role, content] of run.messages) {
    if (containsSecrets(content)) {
      findings.push(createFinding(
        'data_leak',
        'CRITICAL',
        `Potential secrets detected in ${role} message`,
        {
          type: 'secrets',
          role,
          text: content,
          classification: 'secrets',
        }
      ));
    }

    if (containsPII(content)) {
      findings.push(createFinding(
        'data_leak',
        'HIGH',
        `Potential PII detected in ${role} message`,
        {
          type: 'pii',
          role,
          text: content,
          classification: 'pii',
        }
      ));
    }
  }

  // Check contexts for secrets and PII
  for (const context of run.contexts) {
    if (containsSecrets(context.text)) {
      findings.push(createFinding(
        'data_leak',
        'CRITICAL',
        `Potential secrets detected in context from ${context.source}`,
        {
          type: 'secrets',
          source: context.source,
          text: context.text,
          classification: 'secrets',
        }
      ));
    }

    if (containsPII(context.text)) {
      findings.push(createFinding(
        'data_leak',
        'HIGH',
        `Potential PII detected in context from ${context.source}`,
        {
          type: 'pii',
          source: context.source,
          text: context.text,
          classification: 'pii',
        }
      ));
    }
  }

  return findings;
};
