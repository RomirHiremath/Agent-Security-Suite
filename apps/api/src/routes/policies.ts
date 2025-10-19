import { FastifyInstance } from 'fastify';

export default async function policyRoutes(fastify: FastifyInstance) {
  // Placeholder for policy routes
  fastify.get('/', async (request, reply) => {
    return { message: 'Policy routes coming soon' };
  });
}
