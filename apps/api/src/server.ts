import Fastify from 'fastify';
import cors from '@fastify/cors';
import helmet from '@fastify/helmet';
import jwt from '@fastify/jwt';
import rateLimit from '@fastify/rate-limit';
import swagger from '@fastify/swagger';
import swaggerUi from '@fastify/swagger-ui';
import { PrismaClient } from '@prisma/client';
import { createDefaultGuardEngine } from '@agent-security-suite/policies';

// Import routes
import authRoutes from './routes/auth';
import tenantRoutes from './routes/tenants';
import projectRoutes from './routes/projects';
import runRoutes from './routes/runs';
import policyRoutes from './routes/policies';
import integrationRoutes from './routes/integrations';
import apiKeyRoutes from './routes/api-keys';
import usageRoutes from './routes/usage';
import auditRoutes from './routes/audit';

// Import middleware
import { authMiddleware } from './middleware/auth';
import { tenantMiddleware } from './middleware/tenant';
import { auditMiddleware } from './middleware/audit';
import { errorHandler } from './middleware/error';

const prisma = new PrismaClient();

const fastify = Fastify({
  logger: {
    level: process.env.LOG_LEVEL || 'info',
    transport: process.env.NODE_ENV === 'development' ? {
      target: 'pino-pretty',
      options: {
        colorize: true,
      },
    } : undefined,
  },
});

// Register plugins
async function registerPlugins() {
  // CORS
  await fastify.register(cors, {
    origin: process.env.NODE_ENV === 'development' 
      ? ['http://localhost:3000', 'http://localhost:3001']
      : [process.env.NEXTAUTH_URL || 'https://agentsecuritysuite.com'],
    credentials: true,
  });

  // Security headers
  await fastify.register(helmet, {
    contentSecurityPolicy: {
      directives: {
        defaultSrc: ["'self'"],
        styleSrc: ["'self'", "'unsafe-inline'"],
        scriptSrc: ["'self'"],
        imgSrc: ["'self'", "data:", "https:"],
      },
    },
  });

  // JWT
  await fastify.register(jwt, {
    secret: process.env.JWT_SECRET || 'your-secret-key',
  });

  // Rate limiting
  await fastify.register(rateLimit, {
    max: 100,
    timeWindow: '1 minute',
    redis: process.env.REDIS_URL ? {
      host: process.env.REDIS_URL,
    } : undefined,
  });

  // Swagger documentation
  await fastify.register(swagger, {
    swagger: {
      info: {
        title: 'Agent Security Suite API',
        description: 'Multi-tenant SaaS for AI agent and MCP server security monitoring',
        version: '1.0.0',
      },
      host: process.env.NODE_ENV === 'development' ? 'localhost:3001' : 'api.agentsecuritysuite.com',
      schemes: process.env.NODE_ENV === 'development' ? ['http'] : ['https'],
      consumes: ['application/json'],
      produces: ['application/json'],
      securityDefinitions: {
        bearer: {
          type: 'apiKey',
          name: 'Authorization',
          in: 'header',
        },
      },
    },
  });

  await fastify.register(swaggerUi, {
    routePrefix: '/docs',
    uiConfig: {
      docExpansion: 'full',
      deepLinking: false,
    },
  });
}

// Register middleware
async function registerMiddleware() {
  // Error handler
  fastify.setErrorHandler(errorHandler);

  // Auth middleware
  fastify.addHook('preHandler', authMiddleware);

  // Tenant middleware
  fastify.addHook('preHandler', tenantMiddleware);

  // Audit middleware
  fastify.addHook('onResponse', auditMiddleware);
}

// Register routes
async function registerRoutes() {
  // Health check
  fastify.get('/health', async (request, reply) => {
    return { status: 'ok', timestamp: new Date().toISOString() };
  });

  // API routes
  await fastify.register(authRoutes, { prefix: '/api/v1/auth' });
  await fastify.register(tenantRoutes, { prefix: '/api/v1/tenants' });
  await fastify.register(projectRoutes, { prefix: '/api/v1/projects' });
  await fastify.register(runRoutes, { prefix: '/api/v1/runs' });
  await fastify.register(policyRoutes, { prefix: '/api/v1/policy-packs' });
  await fastify.register(integrationRoutes, { prefix: '/api/v1/integrations' });
  await fastify.register(apiKeyRoutes, { prefix: '/api/v1/api-keys' });
  await fastify.register(usageRoutes, { prefix: '/api/v1/usage' });
  await fastify.register(auditRoutes, { prefix: '/api/v1/audit-logs' });
}

// Start server
async function start() {
  try {
    await registerPlugins();
    await registerMiddleware();
    await registerRoutes();

    const port = parseInt(process.env.PORT || '3001');
    const host = process.env.HOST || '0.0.0.0';

    await fastify.listen({ port, host });
    
    console.log(`🚀 Server running on http://${host}:${port}`);
    console.log(`📚 API docs available at http://${host}:${port}/docs`);
  } catch (err) {
    fastify.log.error(err);
    process.exit(1);
  }
}

// Graceful shutdown
process.on('SIGINT', async () => {
  console.log('Shutting down server...');
  await fastify.close();
  await prisma.$disconnect();
  process.exit(0);
});

process.on('SIGTERM', async () => {
  console.log('Shutting down server...');
  await fastify.close();
  await prisma.$disconnect();
  process.exit(0);
});

start();
