import { FastifyInstance } from 'fastify';

export default async function projectRoutes(fastify: FastifyInstance) {
  // Placeholder for project routes
  fastify.get('/', async (request, reply) => {
    return { message: 'Project routes coming soon' };
  });
}
