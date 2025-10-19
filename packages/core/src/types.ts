import { z } from 'zod';

// Base types
export const SeveritySchema = z.enum(['LOW', 'MEDIUM', 'HIGH', 'CRITICAL']);
export type Severity = z.infer<typeof SeveritySchema>;

export const ProjectTypeSchema = z.enum(['AGENT', 'MCP']);
export type ProjectType = z.infer<typeof ProjectTypeSchema>;

export const InputTypeSchema = z.enum(['TRANSCRIPT', 'MCP_MANIFEST']);
export type InputType = z.infer<typeof InputTypeSchema>;

export const RunStatusSchema = z.enum(['PENDING', 'PROCESSING', 'COMPLETED', 'FAILED']);
export type RunStatus = z.infer<typeof RunStatusSchema>;

// Core data models
export const ExtractionSchema = z.object({
  kind: z.enum(['css', 'xpath', 'regex', 'contains']),
  pattern: z.string(),
  mustInclude: z.string().optional(),
});

export const ClaimSchema = z.object({
  statement: z.string(),
  evidenceUrls: z.array(z.string()),
  extraction: ExtractionSchema,
});

export const ContextChunkSchema = z.object({
  source: z.string(),
  text: z.string(),
});

export const ToolCallSchema = z.object({
  name: z.string(),
  args: z.record(z.any()),
});

export const RunOutputSchema = z.object({
  text: z.string(),
  claims: z.array(ClaimSchema).default([]),
});

export const RunInputSchema = z.object({
  goal: z.string(),
  constraints: z.array(z.string()),
  messages: z.array(z.tuple([z.string(), z.string()])),
  contexts: z.array(ContextChunkSchema),
  toolCalls: z.array(ToolCallSchema),
  output: RunOutputSchema.optional(),
});

export const FindingSchema = z.object({
  kind: z.string(),
  severity: SeveritySchema,
  details: z.string(),
  evidence: z.record(z.any()).default({}),
});

export const VerdictSchema = z.object({
  blocked: z.boolean(),
  reason: z.string(),
  score: z.number(),
  findings: z.array(FindingSchema),
  report: z.object({
    html: z.string(),
    data: z.record(z.any()).default({}),
  }).optional(),
});

export const PolicySchema = z.object({
  allowedToolNames: z.set(z.string()).default(new Set()),
  allowedUrlDomains: z.set(z.string()).default(new Set()),
  requireClaims: z.boolean().default(true),
  blockOn: z.set(z.string()).default(new Set()),
  minCompanySize: z.number().optional(),
  minPayThreshold: z.number().optional(),
  treatMetroAsMinor: z.boolean().default(true),
});

// MCP-specific types
export const MCPManifestSchema = z.object({
  name: z.string(),
  version: z.string(),
  description: z.string().optional(),
  author: z.string().optional(),
  license: z.string().optional(),
  repository: z.string().optional(),
  tools: z.array(z.object({
    name: z.string(),
    description: z.string().optional(),
    inputSchema: z.record(z.any()),
  })).default([]),
  resources: z.array(z.object({
    name: z.string(),
    description: z.string().optional(),
    uriTemplate: z.string().optional(),
  })).default([]),
  prompts: z.array(z.object({
    name: z.string(),
    description: z.string().optional(),
    arguments: z.array(z.object({
      name: z.string(),
      description: z.string().optional(),
      required: z.boolean().default(false),
    })).default([]),
  })).default([]),
});

// Type exports
export type Extraction = z.infer<typeof ExtractionSchema>;
export type Claim = z.infer<typeof ClaimSchema>;
export type ContextChunk = z.infer<typeof ContextChunkSchema>;
export type ToolCall = z.infer<typeof ToolCallSchema>;
export type RunOutput = z.infer<typeof RunOutputSchema>;
export type RunInput = z.infer<typeof RunInputSchema>;
export type Finding = z.infer<typeof FindingSchema>;
export type Verdict = z.infer<typeof VerdictSchema>;
export type Policy = z.infer<typeof PolicySchema>;
export type MCPManifest = z.infer<typeof MCPManifestSchema>;

// Checker function type
export type Checker = (run: RunInput, policy: Policy, ...args: any[]) => Finding[];
