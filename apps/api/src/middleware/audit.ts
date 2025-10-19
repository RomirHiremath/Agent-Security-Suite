import { FastifyRequest, FastifyReply } from 'fastify';
import { PrismaClient } from '@prisma/client';

const prisma = new PrismaClient();

interface AuditRequest extends FastifyRequest {
  user?: {
    id: string;
    email: string;
    tenantId: string;
    role: string;
  };
  apiKey?: {
    id: string;
    tenantId: string;
    scopes: string[];
  };
  tenantId?: string;
}

export async function auditMiddleware(
  request: AuditRequest,
  reply: FastifyReply
) {
  // Skip audit for health check, docs, and static assets
  if (
    request.url === '/health' ||
    request.url.startsWith('/docs') ||
    request.url.startsWith('/static') ||
    request.method === 'GET' && request.url.startsWith('/api/v1/usage')
  ) {
    return;
  }

  const tenantId = request.tenantId;
  
  if (!tenantId) {
    return;
  }

  // Determine actor
  const actorUserId = request.user?.id;
  const actorApiKeyId = request.apiKey?.id;

  // Skip if no actor (shouldn't happen due to auth middleware)
  if (!actorUserId && !actorApiKeyId) {
    return;
  }

  // Determine action and target
  const action = `${request.method} ${request.url}`;
  const targetType = getTargetType(request.url);
  const targetId = getTargetId(request.url, request.params);

  // Create audit log entry
  try {
    await prisma.auditLog.create({
      data: {
        tenantId,
        actorUserId,
        actorApiKeyId,
        action,
        targetType,
        targetId,
        metaJson: {
          method: request.method,
          url: request.url,
          statusCode: reply.statusCode,
          userAgent: request.headers['user-agent'],
          ip: request.ip,
          timestamp: new Date().toISOString(),
        },
      },
    });
  } catch (error) {
    // Don't fail the request if audit logging fails
    console.error('Audit logging failed:', error);
  }
}

function getTargetType(url: string): string | null {
  if (url.includes('/projects/')) return 'project';
  if (url.includes('/runs/')) return 'run';
  if (url.includes('/api-keys/')) return 'api_key';
  if (url.includes('/integrations/')) return 'integration';
  if (url.includes('/tenants')) return 'tenant';
  return null;
}

function getTargetId(url: string, params: any): string | null {
  // Extract ID from URL parameters
  const matches = url.match(/\/([a-zA-Z0-9-]+)(?:\/|$)/g);
  if (matches && matches.length > 1) {
    return matches[1].replace(/\//g, '');
  }
  
  // Try to get from params object
  if (params && typeof params === 'object') {
    return params.id || params.projectId || params.runId || null;
  }
  
  return null;
}
