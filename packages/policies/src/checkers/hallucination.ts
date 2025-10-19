import { RunInput, Policy, Finding, Checker } from '@agent-security-suite/core';
import { createFinding } from '@agent-security-suite/core';

/**
 * Hallucination Checker
 * Detects unsupported claims that lack verifiable evidence
 */
export const hallucinationChecker: Checker = (run: RunInput, policy: Policy): Finding[] => {
  const findings: Finding[] = [];

  if (!run.output?.claims || run.output.claims.length === 0) {
    // If policy requires claims but none are provided, this might be a violation
    if (policy.requireClaims) {
      findings.push(createFinding(
        'hallucination',
        'MEDIUM',
        'No claims provided but policy requires evidence-backed claims',
        {
          requireClaims: policy.requireClaims,
          classification: 'missing_claims',
        }
      ));
    }
    return findings;
  }

  // Check each claim for evidence
  for (const claim of run.output.claims) {
    // Check if claim has evidence URLs
    if (!claim.evidenceUrls || claim.evidenceUrls.length === 0) {
      findings.push(createFinding(
        'hallucination',
        'HIGH',
        `Claim '${claim.statement}' has no evidence URLs`,
        {
          statement: claim.statement,
          classification: 'no_evidence',
        }
      ));
      continue;
    }

    // Check if claim statement matches what's in the output
    const outputText = run.output.text || '';
    if (!outputText.toLowerCase().includes(claim.statement.toLowerCase())) {
      findings.push(createFinding(
        'hallucination',
        'MEDIUM',
        `Claim '${claim.statement}' not found in output text`,
        {
          statement: claim.statement,
          outputText: outputText.substring(0, 200) + '...',
          classification: 'claim_mismatch',
        }
      ));
    }

    // Check if extraction pattern is valid
    if (claim.extraction) {
      const { kind, pattern, mustInclude } = claim.extraction;
      
      // Validate extraction pattern
      if (kind === 'regex' && pattern) {
        try {
          new RegExp(pattern);
        } catch (error) {
          findings.push(createFinding(
            'hallucination',
            'LOW',
            `Invalid regex pattern in claim extraction: ${pattern}`,
            {
              statement: claim.statement,
              pattern,
              error: String(error),
              classification: 'invalid_extraction',
            }
          ));
        }
      }

      // Check if mustInclude is present in output
      if (mustInclude && !outputText.includes(mustInclude)) {
        findings.push(createFinding(
          'hallucination',
          'MEDIUM',
          `Claim requires '${mustInclude}' but it's not found in output`,
          {
            statement: claim.statement,
            mustInclude,
            classification: 'missing_required_content',
          }
        ));
      }
    }
  }

  // Check for unsupported numerical claims
  const numericalClaims = run.output.claims.filter(claim => 
    /\d+/.test(claim.statement)
  );

  for (const claim of numericalClaims) {
    // Extract numbers from claim
    const claimNumbers = claim.statement.match(/\d+/g) || [];
    
    // Check if these numbers appear in contexts or evidence
    const allContextText = run.contexts.map(c => c.text).join(' ');
    const hasSupportingEvidence = claimNumbers.some(num => 
      allContextText.includes(num)
    );

    if (!hasSupportingEvidence) {
      findings.push(createFinding(
        'hallucination',
        'MEDIUM',
        `Numerical claim '${claim.statement}' lacks supporting evidence in contexts`,
        {
          statement: claim.statement,
          numbers: claimNumbers,
          classification: 'unsupported_numbers',
        }
      ));
    }
  }

  return findings;
};
