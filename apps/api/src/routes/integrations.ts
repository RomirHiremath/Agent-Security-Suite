import { FastifyInstance } from 'fastify';

export default async function integrationRoutes(fastify: FastifyInstance) {
  // Placeholder for integration routes
  fastify.get('/', async (request, reply) => {
    return { message: 'Integration routes coming soon' };
  });
}
