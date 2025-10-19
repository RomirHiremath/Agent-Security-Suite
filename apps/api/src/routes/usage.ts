import { FastifyInstance } from 'fastify';

export default async function usageRoutes(fastify: FastifyInstance) {
  // Placeholder for usage routes
  fastify.get('/', async (request, reply) => {
    return { message: 'Usage routes coming soon' };
  });
}
