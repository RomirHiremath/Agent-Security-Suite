import { FastifyRequest, FastifyReply } from 'fastify';
import { PrismaClient } from '@prisma/client';
import jwt from 'jsonwebtoken';

const prisma = new PrismaClient();

interface AuthenticatedRequest extends FastifyRequest {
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
}

export async function authMiddleware(
  request: AuthenticatedRequest,
  reply: FastifyReply
) {
  // Skip auth for health check and docs
  if (request.url === '/health' || request.url.startsWith('/docs')) {
    return;
  }

  const authHeader = request.headers.authorization;
  
  if (!authHeader || !authHeader.startsWith('Bearer ')) {
    return reply.status(401).send({
      error: {
        code: 'UNAUTHORIZED',
        message: 'Missing or invalid authorization header',
      },
    });
  }

  const token = authHeader.substring(7);

  try {
    // Try JWT token first
    const decoded = jwt.verify(token, process.env.JWT_SECRET || 'your-secret-key') as any;
    
    if (decoded.type === 'user') {
      // User token
      const user = await prisma.user.findUnique({
        where: { id: decoded.userId },
        include: {
          memberships: {
            where: { tenantId: decoded.tenantId },
            include: { tenant: true },
          },
        },
      });

      if (!user || user.memberships.length === 0) {
        return reply.status(401).send({
          error: {
            code: 'UNAUTHORIZED',
            message: 'Invalid user token',
          },
        });
      }

      const membership = user.memberships[0];
      request.user = {
        id: user.id,
        email: user.email,
        tenantId: membership.tenantId,
        role: membership.role,
      };
    } else if (decoded.type === 'api_key') {
      // API key token
      const apiKey = await prisma.apiKey.findUnique({
        where: { id: decoded.apiKeyId },
        include: { tenant: true },
      });

      if (!apiKey || apiKey.expiresAt && apiKey.expiresAt < new Date()) {
        return reply.status(401).send({
          error: {
            code: 'UNAUTHORIZED',
            message: 'Invalid or expired API key',
          },
        });
      }

      // Update last used timestamp
      await prisma.apiKey.update({
        where: { id: apiKey.id },
        data: { lastUsedAt: new Date() },
      });

      request.apiKey = {
        id: apiKey.id,
        tenantId: apiKey.tenantId,
        scopes: apiKey.scopes,
      };
    }
  } catch (error) {
    return reply.status(401).send({
      error: {
        code: 'UNAUTHORIZED',
        message: 'Invalid token',
      },
    });
  }
}
