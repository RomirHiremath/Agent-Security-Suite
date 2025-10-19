import { FastifyInstance, FastifyRequest, FastifyReply } from 'fastify';
import { z } from 'zod';
import { PrismaClient } from '@prisma/client';
import { createDefaultGuardEngine } from '@agent-security-suite/policies';

const prisma = new PrismaClient();

// Request schemas
const CreateRunSchema = z.object({
  projectId: z.string().cuid(),
  inputType: z.enum(['TRANSCRIPT', 'MCP_MANIFEST']),
  inputData: z.any(),
});

const RunParamsSchema = z.object({
  id: z.string().cuid(),
});

const RunQuerySchema = z.object({
  page: z.coerce.number().min(1).default(1),
  limit: z.coerce.number().min(1).max(100).default(20),
  sort: z.string().default('createdAt'),
  order: z.enum(['asc', 'desc']).default('desc'),
});

interface CreateRunRequest extends FastifyRequest {
  body: z.infer<typeof CreateRunSchema>;
  tenantId: string;
}

interface RunParamsRequest extends FastifyRequest {
  params: z.infer<typeof RunParamsSchema>;
  tenantId: string;
}

interface RunQueryRequest extends FastifyRequest {
  query: z.infer<typeof RunQuerySchema>;
  tenantId: string;
}

export default async function runRoutes(fastify: FastifyInstance) {
  // Create a new run
  fastify.post('/', {
    schema: {
      body: CreateRunSchema,
      response: {
        201: {
          type: 'object',
          properties: {
            id: { type: 'string' },
            status: { type: 'string' },
            startedAt: { type: 'string' },
          },
        },
      },
    },
  }, async (request: CreateRunRequest, reply: FastifyReply) => {
    const { projectId, inputType, inputData } = request.body;
    const tenantId = request.tenantId;

    // Verify project belongs to tenant
    const project = await prisma.project.findFirst({
      where: {
        id: projectId,
        tenantId,
      },
    });

    if (!project) {
      return reply.status(404).send({
        error: {
          code: 'NOT_FOUND',
          message: 'Project not found',
        },
      });
    }

    // Create run record
    const run = await prisma.run.create({
      data: {
        projectId,
        inputType,
        inputData,
        status: 'PENDING',
      },
    });

    // TODO: Queue job for background processing
    // await queue.add('run_evaluation', { runId: run.id });

    return reply.status(201).send({
      id: run.id,
      status: run.status,
      startedAt: run.startedAt.toISOString(),
    });
  });

  // Get runs for a project
  fastify.get('/', {
    schema: {
      querystring: RunQuerySchema,
      response: {
        200: {
          type: 'object',
          properties: {
            data: {
              type: 'array',
              items: {
                type: 'object',
                properties: {
                  id: { type: 'string' },
                  projectId: { type: 'string' },
                  inputType: { type: 'string' },
                  status: { type: 'string' },
                  startedAt: { type: 'string' },
                  completedAt: { type: 'string' },
                  createdAt: { type: 'string' },
                },
              },
            },
            pagination: {
              type: 'object',
              properties: {
                page: { type: 'number' },
                limit: { type: 'number' },
                total: { type: 'number' },
                pages: { type: 'number' },
              },
            },
          },
        },
      },
    },
  }, async (request: RunQueryRequest, reply: FastifyReply) => {
    const { page, limit, sort, order } = request.query;
    const tenantId = request.tenantId;

    const skip = (page - 1) * limit;

    const [runs, total] = await Promise.all([
      prisma.run.findMany({
        where: {
          project: {
            tenantId,
          },
        },
        include: {
          project: {
            select: {
              id: true,
              name: true,
            },
          },
        },
        orderBy: {
          [sort]: order,
        },
        skip,
        take: limit,
      }),
      prisma.run.count({
        where: {
          project: {
            tenantId,
          },
        },
      }),
    ]);

    return reply.send({
      data: runs.map(run => ({
        id: run.id,
        projectId: run.projectId,
        inputType: run.inputType,
        status: run.status,
        startedAt: run.startedAt.toISOString(),
        completedAt: run.completedAt?.toISOString(),
        createdAt: run.createdAt.toISOString(),
        project: run.project,
      })),
      pagination: {
        page,
        limit,
        total,
        pages: Math.ceil(total / limit),
      },
    });
  });

  // Get run details
  fastify.get('/:id', {
    schema: {
      params: RunParamsSchema,
      response: {
        200: {
          type: 'object',
          properties: {
            id: { type: 'string' },
            projectId: { type: 'string' },
            inputType: { type: 'string' },
            status: { type: 'string' },
            inputData: { type: 'object' },
            startedAt: { type: 'string' },
            completedAt: { type: 'string' },
            createdAt: { type: 'string' },
            findings: {
              type: 'array',
              items: {
                type: 'object',
                properties: {
                  id: { type: 'string' },
                  policyId: { type: 'string' },
                  passed: { type: 'boolean' },
                  evidenceJson: { type: 'object' },
                  remediation: { type: 'string' },
                  severity: { type: 'string' },
                  scoreImpact: { type: 'number' },
                },
              },
            },
            scorecard: {
              type: 'object',
              properties: {
                id: { type: 'string' },
                totalScore: { type: 'number' },
                breakdownJson: { type: 'object' },
              },
            },
          },
        },
      },
    },
  }, async (request: RunParamsRequest, reply: FastifyReply) => {
    const { id } = request.params;
    const tenantId = request.tenantId;

    const run = await prisma.run.findFirst({
      where: {
        id,
        project: {
          tenantId,
        },
      },
      include: {
        findings: {
          include: {
            policy: {
              select: {
                id: true,
                key: true,
                title: true,
                severity: true,
              },
            },
          },
        },
        scorecards: true,
        project: {
          select: {
            id: true,
            name: true,
          },
        },
      },
    });

    if (!run) {
      return reply.status(404).send({
        error: {
          code: 'NOT_FOUND',
          message: 'Run not found',
        },
      });
    }

    return reply.send({
      id: run.id,
      projectId: run.projectId,
      inputType: run.inputType,
      status: run.status,
      inputData: run.inputData,
      startedAt: run.startedAt.toISOString(),
      completedAt: run.completedAt?.toISOString(),
      createdAt: run.createdAt.toISOString(),
      project: run.project,
      findings: run.findings.map(finding => ({
        id: finding.id,
        policyId: finding.policyId,
        passed: finding.passed,
        evidenceJson: finding.evidenceJson,
        remediation: finding.remediation,
        severity: finding.severity,
        scoreImpact: finding.scoreImpact,
        policy: finding.policy,
      })),
      scorecard: run.scorecards[0] ? {
        id: run.scorecards[0].id,
        totalScore: run.scorecards[0].totalScore,
        breakdownJson: run.scorecards[0].breakdownJson,
      } : null,
    });
  });

  // Get run report
  fastify.get('/:id/report', {
    schema: {
      params: RunParamsSchema,
    },
  }, async (request: RunParamsRequest, reply: FastifyReply) => {
    const { id } = request.params;
    const tenantId = request.tenantId;

    const run = await prisma.run.findFirst({
      where: {
        id,
        project: {
          tenantId,
        },
      },
      include: {
        findings: {
          include: {
            policy: true,
          },
        },
        scorecards: true,
        project: true,
      },
    });

    if (!run) {
      return reply.status(404).send({
        error: {
          code: 'NOT_FOUND',
          message: 'Run not found',
        },
      });
    }

    // Generate HTML report
    const reportHtml = generateReportHtml(run);

    reply.type('text/html');
    return reply.send(reportHtml);
  });
}

function generateReportHtml(run: any): string {
  // Simple HTML report generation
  // In production, this would use a proper templating engine
  return `
    <!DOCTYPE html>
    <html>
    <head>
      <title>Security Report - ${run.id}</title>
      <style>
        body { font-family: Arial, sans-serif; margin: 40px; }
        .header { border-bottom: 2px solid #333; padding-bottom: 20px; }
        .finding { margin: 20px 0; padding: 15px; border-left: 4px solid #ff6b6b; background: #f8f9fa; }
        .passed { border-left-color: #51cf66; }
        .score { font-size: 24px; font-weight: bold; color: #333; }
      </style>
    </head>
    <body>
      <div class="header">
        <h1>Security Report</h1>
        <p><strong>Run ID:</strong> ${run.id}</p>
        <p><strong>Project:</strong> ${run.project.name}</p>
        <p><strong>Status:</strong> ${run.status}</p>
        <p><strong>Started:</strong> ${run.startedAt}</p>
        ${run.completedAt ? `<p><strong>Completed:</strong> ${run.completedAt}</p>` : ''}
      </div>
      
      ${run.scorecards[0] ? `
        <div class="score">
          <h2>Security Score: ${run.scorecards[0].totalScore.toFixed(2)}</h2>
        </div>
      ` : ''}
      
      <h2>Findings</h2>
      ${run.findings.map((finding: any) => `
        <div class="finding ${finding.passed ? 'passed' : ''}">
          <h3>${finding.policy.title} (${finding.severity})</h3>
          <p><strong>Status:</strong> ${finding.passed ? 'PASSED' : 'FAILED'}</p>
          <p><strong>Evidence:</strong> ${JSON.stringify(finding.evidenceJson, null, 2)}</p>
          ${finding.remediation ? `<p><strong>Remediation:</strong> ${finding.remediation}</p>` : ''}
        </div>
      `).join('')}
    </body>
    </html>
  `;
}
