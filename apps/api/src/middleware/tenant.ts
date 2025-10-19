import { FastifyRequest, FastifyReply } from 'fastify';
import { PrismaClient } from '@prisma/client';

const prisma = new PrismaClient();

interface TenantRequest extends FastifyRequest {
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
  tenant?: {
    id: string;
    name: string;
    slug: string;
    plan: string;
    baaFlag: boolean;
  };
}

export async function tenantMiddleware(
  request: TenantRequest,
  reply: FastifyReply
) {
  // Skip tenant middleware for health check and docs
  if (request.url === '/health' || request.url.startsWith('/docs')) {
    return;
  }

  const tenantId = request.user?.tenantId || request.apiKey?.tenantId;
  
  if (!tenantId) {
    return reply.status(401).send({
      error: {
        code: 'UNAUTHORIZED',
        message: 'No tenant context found',
      },
    });
  }

  // Load tenant information
  const tenant = await prisma.tenant.findUnique({
    where: { id: tenantId },
  });

  if (!tenant) {
    return reply.status(404).send({
      error: {
        code: 'NOT_FOUND',
        message: 'Tenant not found',
      },
    });
  }

  request.tenant = {
    id: tenant.id,
    name: tenant.name,
    slug: tenant.slug,
    plan: tenant.plan,
    baaFlag: tenant.baaFlag,
  };

  // Add tenant context to all database queries
  request.tenantId = tenantId;
}
