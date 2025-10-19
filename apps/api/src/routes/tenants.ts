import { FastifyInstance } from 'fastify';

export default async function tenantRoutes(fastify: FastifyInstance) {
  // Placeholder for tenant routes
  fastify.get('/', async (request, reply) => {
    return { message: 'Tenant routes coming soon' };
  });
}
