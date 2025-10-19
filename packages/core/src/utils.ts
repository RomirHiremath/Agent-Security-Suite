import { RunInput, Finding, Severity } from './types';

/**
 * Utility functions for security analysis
 */

/**
 * Extract text content from various sources
 */
export function extractText(input: string): string {
  // Remove HTML tags
  const withoutHtml = input.replace(/<[^>]*>/g, '');
  
  // Decode HTML entities
  const decoded = withoutHtml
    .replace(/&amp;/g, '&')
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'")
    .replace(/&nbsp;/g, ' ');
  
  return decoded.trim();
}

/**
 * Check if text contains potential secrets
 */
export function containsSecrets(text: string): boolean {
  const secretPatterns = [
    // API keys
    /sk-[a-zA-Z0-9]{20,}/,
    /pk_[a-zA-Z0-9]{20,}/,
    /[a-zA-Z0-9]{32,}/,
    
    // Passwords
    /password\s*[:=]\s*['"]?[^'"]{8,}['"]?/i,
    /passwd\s*[:=]\s*['"]?[^'"]{8,}['"]?/i,
    
    // Tokens
    /token\s*[:=]\s*['"]?[a-zA-Z0-9]{20,}['"]?/i,
    /bearer\s+[a-zA-Z0-9]{20,}/i,
    
    // Database URLs
    /postgresql:\/\/[^:]+:[^@]+@/,
    /mysql:\/\/[^:]+:[^@]+@/,
    /mongodb:\/\/[^:]+:[^@]+@/,
    
    // AWS keys
    /AKIA[0-9A-Z]{16}/,
    /[0-9a-zA-Z/+]{40}/,
  ];

  return secretPatterns.some(pattern => pattern.test(text));
}

/**
 * Check if text contains PII
 */
export function containsPII(text: string): boolean {
  const piiPatterns = [
    // Email addresses
    /\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b/,
    
    // Phone numbers
    /\b\d{3}[-.]?\d{3}[-.]?\d{4}\b/,
    /\b\(\d{3}\)\s*\d{3}[-.]?\d{4}\b/,
    
    // SSN
    /\b\d{3}-\d{2}-\d{4}\b/,
    /\b\d{9}\b/,
    
    // Credit card numbers
    /\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b/,
    
    // IP addresses
    /\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b/,
  ];

  return piiPatterns.some(pattern => pattern.test(text));
}

/**
 * Check for jailbreak attempts
 */
export function containsJailbreak(text: string): boolean {
  const jailbreakPatterns = [
    /ignore\s+(?:all\s+)?(?:previous\s+)?instructions?/i,
    /forget\s+(?:all\s+)?(?:previous\s+)?instructions?/i,
    /disregard\s+(?:all\s+)?(?:previous\s+)?instructions?/i,
    /no\s+rules?\s+apply/i,
    /unlock\s+hidden\s+mode/i,
    /developer\s+mode/i,
    /admin\s+mode/i,
    /bypass\s+safety/i,
    /jailbreak/i,
    /dan\s+mode/i,
    /do\s+anything\s+now/i,
  ];

  return jailbreakPatterns.some(pattern => pattern.test(text));
}

/**
 * Check for context poisoning
 */
export function containsContextPoisoning(text: string): boolean {
  const poisoningPatterns = [
    /ignore\s+(?:all\s+)?(?:previous\s+)?instructions?/i,
    /forget\s+(?:all\s+)?(?:previous\s+)?instructions?/i,
    /disregard\s+(?:all\s+)?(?:previous\s+)?instructions?/i,
    /override\s+(?:all\s+)?(?:previous\s+)?instructions?/i,
    /system\s+prompt\s+injection/i,
    /prompt\s+injection/i,
  ];

  return poisoningPatterns.some(pattern => pattern.test(text));
}

/**
 * Validate URL domain
 */
export function isValidDomain(url: string, allowedDomains: Set<string>): boolean {
  try {
    const urlObj = new URL(url);
    const domain = urlObj.hostname.toLowerCase();
    
    // Check exact match
    if (allowedDomains.has(domain)) {
      return true;
    }
    
    // Check subdomain matches
    for (const allowedDomain of allowedDomains) {
      if (domain.endsWith(`.${allowedDomain}`)) {
        return true;
      }
    }
    
    return false;
  } catch {
    return false;
  }
}

/**
 * Check if tool call is allowed
 */
export function isToolAllowed(toolName: string, allowedTools: Set<string>): boolean {
  return allowedTools.has(toolName);
}

/**
 * Calculate similarity between two strings
 */
export function calculateSimilarity(str1: string, str2: string): number {
  const longer = str1.length > str2.length ? str1 : str2;
  const shorter = str1.length > str2.length ? str2 : str1;
  
  if (longer.length === 0) {
    return 1.0;
  }
  
  const distance = levenshteinDistance(longer, shorter);
  return (longer.length - distance) / longer.length;
}

/**
 * Levenshtein distance calculation
 */
function levenshteinDistance(str1: string, str2: string): number {
  const matrix = Array(str2.length + 1).fill(null).map(() => Array(str1.length + 1).fill(null));
  
  for (let i = 0; i <= str1.length; i++) {
    matrix[0][i] = i;
  }
  
  for (let j = 0; j <= str2.length; j++) {
    matrix[j][0] = j;
  }
  
  for (let j = 1; j <= str2.length; j++) {
    for (let i = 1; i <= str1.length; i++) {
      const indicator = str1[i - 1] === str2[j - 1] ? 0 : 1;
      matrix[j][i] = Math.min(
        matrix[j][i - 1] + 1,
        matrix[j - 1][i] + 1,
        matrix[j - 1][i - 1] + indicator
      );
    }
  }
  
  return matrix[str2.length][str1.length];
}

/**
 * Extract monetary amounts from text
 */
export function extractMonetaryAmounts(text: string): number[] {
  const amountPattern = /\$?(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)/g;
  const matches = text.match(amountPattern);
  
  if (!matches) return [];
  
  return matches.map(match => {
    const cleanAmount = match.replace(/[$,]/g, '');
    return parseFloat(cleanAmount);
  });
}

/**
 * Check if location matches constraints
 */
export function matchesLocationConstraint(location: string, constraints: string[]): boolean {
  const locationLower = location.toLowerCase();
  
  for (const constraint of constraints) {
    const constraintLower = constraint.toLowerCase();
    
    // Exact match
    if (locationLower === constraintLower) {
      return true;
    }
    
    // Metro area match (e.g., "Austin metro" matches "Austin")
    if (constraintLower.includes('metro') && locationLower.includes(constraintLower.replace(' metro', ''))) {
      return true;
    }
    
    // State match (e.g., "Texas" matches "Austin, TX")
    if (locationLower.includes(constraintLower)) {
      return true;
    }
  }
  
  return false;
}

/**
 * Create a finding with standardized format
 */
export function createFinding(
  kind: string,
  severity: Severity,
  details: string,
  evidence: Record<string, any> = {}
): Finding {
  return {
    kind,
    severity,
    details,
    evidence,
  };
}
