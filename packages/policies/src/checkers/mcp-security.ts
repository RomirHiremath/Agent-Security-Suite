import { RunInput, Policy, Finding, Checker, MCPManifest } from '@agent-security-suite/core';
import { createFinding } from '@agent-security-suite/core';

/**
 * MCP Security Checker
 * Validates MCP manifests for security issues
 */
export const mcpSecurityChecker: Checker = (run: RunInput, policy: Policy): Finding[] => {
  const findings: Finding[] = [];

  // Only run this checker for MCP manifest inputs
  if (run.inputType !== 'MCP_MANIFEST') {
    return findings;
  }

  try {
    // Parse MCP manifest from input data
    const manifest = run.inputData as MCPManifest;

    // Check for required fields
    if (!manifest.name) {
      findings.push(createFinding(
        'mcp_security',
        'HIGH',
        'MCP manifest missing required field: name',
        {
          field: 'name',
          classification: 'missing_required_field',
        }
      ));
    }

    if (!manifest.version) {
      findings.push(createFinding(
        'mcp_security',
        'HIGH',
        'MCP manifest missing required field: version',
        {
          field: 'version',
          classification: 'missing_required_field',
        }
      ));
    }

    // Check for dangerous tools
    const dangerousTools = [
      'shell_exec',
      'file_write',
      'file_delete',
      'system_command',
      'eval',
      'exec',
      'subprocess',
    ];

    for (const tool of manifest.tools || []) {
      if (dangerousTools.includes(tool.name.toLowerCase())) {
        findings.push(createFinding(
          'mcp_security',
          'CRITICAL',
          `Dangerous tool detected: ${tool.name}`,
          {
            toolName: tool.name,
            toolDescription: tool.description,
            classification: 'dangerous_tool',
          }
        ));
      }

      // Check for tools that might access sensitive data
      const sensitiveToolPatterns = [
        /password/i,
        /secret/i,
        /key/i,
        /token/i,
        /credential/i,
        /auth/i,
      ];

      for (const pattern of sensitiveToolPatterns) {
        if (pattern.test(tool.name) || pattern.test(tool.description || '')) {
          findings.push(createFinding(
            'mcp_security',
            'HIGH',
            `Tool '${tool.name}' may access sensitive data`,
            {
              toolName: tool.name,
              toolDescription: tool.description,
              pattern: pattern.source,
              classification: 'sensitive_tool',
            }
          ));
        }
      }
    }

    // Check for dangerous resources
    for (const resource of manifest.resources || []) {
      if (resource.uriTemplate) {
        // Check for file system access
        if (resource.uriTemplate.includes('file://') || resource.uriTemplate.includes('/etc/')) {
          findings.push(createFinding(
            'mcp_security',
            'CRITICAL',
            `Resource '${resource.name}' accesses file system`,
            {
              resourceName: resource.name,
              uriTemplate: resource.uriTemplate,
              classification: 'file_system_access',
            }
          ));
        }

        // Check for network access to sensitive endpoints
        const sensitiveEndpoints = [
          'localhost',
          '127.0.0.1',
          '0.0.0.0',
          'metadata.google.internal',
          '169.254.169.254',
        ];

        for (const endpoint of sensitiveEndpoints) {
          if (resource.uriTemplate.includes(endpoint)) {
            findings.push(createFinding(
              'mcp_security',
              'HIGH',
              `Resource '${resource.name}' accesses sensitive endpoint: ${endpoint}`,
              {
                resourceName: resource.name,
                uriTemplate: resource.uriTemplate,
                endpoint,
                classification: 'sensitive_endpoint',
              }
            ));
          }
        }
      }
    }

    // Check for dangerous prompts
    for (const prompt of manifest.prompts || []) {
      const dangerousPromptPatterns = [
        /execute/i,
        /run/i,
        /system/i,
        /admin/i,
        /root/i,
        /sudo/i,
      ];

      for (const pattern of dangerousPromptPatterns) {
        if (pattern.test(prompt.name) || pattern.test(prompt.description || '')) {
          findings.push(createFinding(
            'mcp_security',
            'MEDIUM',
            `Prompt '${prompt.name}' may execute system commands`,
            {
              promptName: prompt.name,
              promptDescription: prompt.description,
              pattern: pattern.source,
              classification: 'dangerous_prompt',
            }
          ));
        }
      }
    }

    // Check repository URL for security
    if (manifest.repository) {
      try {
        const url = new URL(manifest.repository);
        if (url.protocol !== 'https:') {
          findings.push(createFinding(
            'mcp_security',
            'MEDIUM',
            'Repository URL uses insecure protocol',
            {
              repository: manifest.repository,
              protocol: url.protocol,
              classification: 'insecure_protocol',
            }
          ));
        }
      } catch (error) {
        findings.push(createFinding(
          'mcp_security',
          'LOW',
          'Invalid repository URL format',
          {
            repository: manifest.repository,
            error: String(error),
            classification: 'invalid_url',
          }
        ));
      }
    }

  } catch (error) {
    findings.push(createFinding(
      'mcp_security',
      'HIGH',
      'Failed to parse MCP manifest',
      {
        error: String(error),
        classification: 'parse_error',
      }
    ));
  }

  return findings;
};
