import { FastifyInstance } from 'fastify';

export default async function apiKeyRoutes(fastify: FastifyInstance) {
  // Placeholder for API key routes
  fastify.get('/', async (request, reply) => {
    return { message: 'API key routes coming soon' };
  });
}
