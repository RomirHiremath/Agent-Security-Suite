import { FastifyError, FastifyRequest, FastifyReply } from 'fastify';
import { Prisma } from '@prisma/client';

export async function errorHandler(
  error: FastifyError,
  request: FastifyRequest,
  reply: FastifyReply
) {
  const requestId = request.id;
  const timestamp = new Date().toISOString();

  // Log error
  request.log.error({
    error: {
      message: error.message,
      stack: error.stack,
      code: error.code,
    },
    request: {
      method: request.method,
      url: request.url,
      headers: request.headers,
    },
    requestId,
    timestamp,
  });

  // Handle Prisma errors
  if (error instanceof Prisma.PrismaClientKnownRequestError) {
    switch (error.code) {
      case 'P2002':
        return reply.status(409).send({
          error: {
            code: 'CONFLICT',
            message: 'Resource already exists',
            details: error.meta,
          },
          requestId,
          timestamp,
        });
      case 'P2025':
        return reply.status(404).send({
          error: {
            code: 'NOT_FOUND',
            message: 'Resource not found',
          },
          requestId,
          timestamp,
        });
      default:
        return reply.status(500).send({
          error: {
            code: 'DATABASE_ERROR',
            message: 'Database operation failed',
          },
          requestId,
          timestamp,
        });
    }
  }

  // Handle validation errors
  if (error.validation) {
    return reply.status(400).send({
      error: {
        code: 'VALIDATION_ERROR',
        message: 'Invalid request data',
        details: error.validation,
      },
      requestId,
      timestamp,
    });
  }

  // Handle rate limit errors
  if (error.statusCode === 429) {
    return reply.status(429).send({
      error: {
        code: 'RATE_LIMITED',
        message: 'Too many requests',
      },
      requestId,
      timestamp,
    });
  }

  // Handle JWT errors
  if (error.name === 'JsonWebTokenError') {
    return reply.status(401).send({
      error: {
        code: 'UNAUTHORIZED',
        message: 'Invalid token',
      },
      requestId,
      timestamp,
    });
  }

  if (error.name === 'TokenExpiredError') {
    return reply.status(401).send({
      error: {
        code: 'UNAUTHORIZED',
        message: 'Token expired',
      },
      requestId,
      timestamp,
    });
  }

  // Default error response
  const statusCode = error.statusCode || 500;
  const message = statusCode === 500 ? 'Internal server error' : error.message;

  return reply.status(statusCode).send({
    error: {
      code: statusCode === 500 ? 'INTERNAL_ERROR' : 'UNKNOWN_ERROR',
      message,
    },
    requestId,
    timestamp,
  });
}
