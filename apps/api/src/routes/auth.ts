import { FastifyInstance } from 'fastify';

export default async function authRoutes(fastify: FastifyInstance) {
  // Placeholder for auth routes
  fastify.get('/me', async (request, reply) => {
    return { message: 'Auth routes coming soon' };
  });
}
