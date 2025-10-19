import { FastifyInstance } from 'fastify';

export default async function auditRoutes(fastify: FastifyInstance) {
  // Placeholder for audit routes
  fastify.get('/', async (request, reply) => {
    return { message: 'Audit routes coming soon' };
  });
}
