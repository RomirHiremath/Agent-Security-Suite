import { RunInput, Policy, Verdict, Finding, Checker } from './types';

/**
 * Core guard engine orchestrating all security checkers.
 * Ported from Python SentryKit with TypeScript improvements.
 */
export class GuardEngine {
  private policy: Policy;
  private checkers: Checker[] = [];

  constructor(policy: Policy) {
    this.policy = policy;
  }

  /**
   * Register a custom checker function
   */
  registerChecker(checker: Checker): void {
    this.checkers.push(checker);
  }

  /**
   * Evaluate a run against the policy and return a verdict
   */
  async evaluate(run: RunInput): Promise<Verdict> {
    const findings: Finding[] = [];

    // Run all registered checkers
    for (const checker of this.checkers) {
      try {
        const checkerFindings = await this.runChecker(checker, run, this.policy);
        findings.push(...checkerFindings);
      } catch (error) {
        console.error(`Checker ${checker.name} failed:`, error);
        findings.push({
          kind: 'internal_error',
          severity: 'LOW',
          details: `Checker ${checker.name} failed: ${error instanceof Error ? error.message : 'Unknown error'}`,
          evidence: { checker: checker.name, error: String(error) },
        });
      }
    }

    // Calculate score based on findings
    const score = this.calculateScore(findings);

    // Determine if run should be blocked
    const blocked = this.shouldBlock(findings);

    // Generate reason
    const reason = this.generateReason(findings);

    // Create verdict
    const verdict: Verdict = {
      blocked,
      reason,
      score,
      findings,
    };

    return verdict;
  }

  /**
   * Run a single checker with error handling
   */
  private async runChecker(checker: Checker, run: RunInput, policy: Policy): Promise<Finding[]> {
    try {
      const result = checker(run, policy);
      return Array.isArray(result) ? result : [];
    } catch (error) {
      throw new Error(`Checker execution failed: ${error instanceof Error ? error.message : 'Unknown error'}`);
    }
  }

  /**
   * Calculate risk score based on findings
   */
  private calculateScore(findings: Finding[]): number {
    const severityScores = {
      LOW: 0.2,
      MEDIUM: 0.5,
      HIGH: 1.0,
      CRITICAL: 2.0,
    };

    return findings.reduce((total, finding) => {
      return total + (severityScores[finding.severity] || 0);
    }, 0);
  }

  /**
   * Determine if run should be blocked based on policy
   */
  private shouldBlock(findings: Finding[]): boolean {
    if (this.policy.blockOn.size === 0) {
      return false;
    }

    for (const finding of findings) {
      const keys = new Set([
        finding.kind,
        `${finding.kind}:any`,
        `${finding.kind}:${finding.severity}`,
      ]);

      // Add classification-specific keys if present
      const classification = finding.evidence.classification;
      if (typeof classification === 'string') {
        keys.add(`${finding.kind}:${classification}`);
      }

      // Add high severity key
      if (finding.severity === 'HIGH' || finding.severity === 'CRITICAL') {
        keys.add(`${finding.kind}:high`);
      }

      // Check if any key matches policy block rules
      for (const blockRule of this.policy.blockOn) {
        if (keys.has(blockRule)) {
          return true;
        }
      }
    }

    return false;
  }

  /**
   * Generate human-readable reason for verdict
   */
  private generateReason(findings: Finding[]): string {
    if (findings.length === 0) {
      return 'No findings';
    }

    const kinds = new Set(findings.map(f => f.kind));
    return Array.from(kinds).sort().join('; ');
  }

  /**
   * Get current policy
   */
  getPolicy(): Policy {
    return { ...this.policy };
  }

  /**
   * Update policy
   */
  updatePolicy(policy: Policy): void {
    this.policy = { ...policy };
  }
}
