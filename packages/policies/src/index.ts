export * from './checkers/tool-firewall';
export * from './checkers/data-leak';
export * from './checkers/jailbreak';
export * from './checkers/context-poisoning';
export * from './checkers/goal-drift';
export * from './checkers/hallucination';
export * from './checkers/mcp-security';

import { GuardEngine } from '@agent-security-suite/core';
import {
  toolFirewallChecker,
  dataLeakChecker,
  jailbreakChecker,
  contextPoisoningChecker,
  goalDriftChecker,
  hallucinationChecker,
  mcpSecurityChecker,
} from './checkers';

/**
 * Create a GuardEngine with all default checkers registered
 */
export function createDefaultGuardEngine(policy: any) {
  const engine = new GuardEngine(policy);
  
  // Register all default checkers
  engine.registerChecker(toolFirewallChecker);
  engine.registerChecker(dataLeakChecker);
  engine.registerChecker(jailbreakChecker);
  engine.registerChecker(contextPoisoningChecker);
  engine.registerChecker(goalDriftChecker);
  engine.registerChecker(hallucinationChecker);
  engine.registerChecker(mcpSecurityChecker);
  
  return engine;
}
