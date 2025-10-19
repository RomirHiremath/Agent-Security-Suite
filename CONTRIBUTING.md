# Contributing to Agent Security Suite

Thank you for your interest in contributing to Agent Security Suite! This document provides guidelines and information for contributors.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Project Structure](#project-structure)
- [Contributing Guidelines](#contributing-guidelines)
- [Pull Request Process](#pull-request-process)
- [Security Considerations](#security-considerations)
- [Testing](#testing)
- [Documentation](#documentation)

## Code of Conduct

This project adheres to a code of conduct. By participating, you are expected to uphold this code. Please report unacceptable behavior to conduct@agentsecuritysuite.com.

## Getting Started

### Prerequisites

- Node.js 20+
- npm 10+
- Docker and Docker Compose
- PostgreSQL 15+
- Redis 7+

### Development Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/agent-security-suite/agent-security-suite.git
   cd agent-security-suite
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Set up environment**
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

4. **Start development services**
   ```bash
   npm run docker:dev
   ```

5. **Run database migrations**
   ```bash
   npm run db:migrate
   ```

6. **Seed the database**
   ```bash
   npm run db:seed
   ```

7. **Start development servers**
   ```bash
   npm run dev
   ```

## Project Structure

```
agent-security-suite/
├── apps/
│   ├── web/                 # Next.js dashboard
│   ├── api/                 # Fastify API server
│   └── worker/              # Background job processor
├── packages/
│   ├── core/                # Core security engine
│   ├── policies/            # Security policies and checkers
│   └── cli/                 # Command-line interface
├── docs/                    # Documentation
├── scripts/                 # Utility scripts
├── prisma/                  # Database schema and migrations
└── .github/                 # GitHub Actions and templates
```

## Contributing Guidelines

### Types of Contributions

We welcome contributions in the following areas:

- **Bug fixes**: Fix issues in existing code
- **Features**: Add new functionality
- **Documentation**: Improve or add documentation
- **Tests**: Add or improve test coverage
- **Performance**: Optimize existing code
- **Security**: Enhance security features

### Development Workflow

1. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes**
   - Follow the coding standards
   - Add tests for new functionality
   - Update documentation as needed

3. **Run tests and linting**
   ```bash
   npm run test
   npm run lint
   npm run typecheck
   ```

4. **Commit your changes**
   ```bash
   git add .
   git commit -m "feat: add new security checker for XSS detection"
   ```

5. **Push and create a pull request**
   ```bash
   git push origin feature/your-feature-name
   ```

### Coding Standards

#### TypeScript/JavaScript

- Use TypeScript for all new code
- Follow the existing code style
- Use meaningful variable and function names
- Add JSDoc comments for public APIs
- Prefer `const` over `let`, avoid `var`

#### Database

- Use Prisma for all database operations
- Add migrations for schema changes
- Include rollback instructions in migration files
- Use descriptive migration names

#### API Design

- Follow RESTful conventions
- Use proper HTTP status codes
- Include request/response validation with Zod
- Add comprehensive error handling
- Document all endpoints with OpenAPI/Swagger

#### Security

- Validate all inputs
- Use parameterized queries
- Implement proper authentication and authorization
- Follow OWASP guidelines
- Add security tests for new features

### Commit Message Format

We use conventional commits:

```
type(scope): description

[optional body]

[optional footer]
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples:**
```
feat(api): add rate limiting middleware
fix(cli): handle missing config file gracefully
docs(readme): update installation instructions
test(policies): add tests for new security checker
```

## Pull Request Process

### Before Submitting

1. **Ensure tests pass**
   ```bash
   npm run test
   npm run lint
   npm run typecheck
   ```

2. **Update documentation**
   - Update README if needed
   - Add/update API documentation
   - Include examples for new features

3. **Check security implications**
   - Review for potential security issues
   - Add security tests if applicable
   - Consider impact on multi-tenancy

### Pull Request Template

When creating a PR, please include:

- **Description**: What changes were made and why
- **Type**: Bug fix, feature, documentation, etc.
- **Testing**: How the changes were tested
- **Breaking Changes**: Any breaking changes and migration steps
- **Security**: Security considerations and testing
- **Screenshots**: For UI changes

### Review Process

1. **Automated checks**: CI/CD pipeline runs tests and linting
2. **Code review**: At least one maintainer reviews the code
3. **Security review**: Security-sensitive changes get additional review
4. **Testing**: Changes are tested in staging environment
5. **Approval**: Maintainer approves and merges the PR

## Security Considerations

### Reporting Security Issues

**DO NOT** report security vulnerabilities through public GitHub issues.

Instead, please:

1. Email security@agentsecuritysuite.com
2. Include detailed information about the vulnerability
3. Allow time for us to respond and fix the issue
4. Follow responsible disclosure practices

### Security Guidelines

- Never commit secrets or API keys
- Use environment variables for sensitive configuration
- Implement proper input validation
- Follow principle of least privilege
- Add security tests for new features
- Consider multi-tenant security implications

## Testing

### Running Tests

```bash
# Run all tests
npm run test

# Run tests for specific package
npm run test --workspace=@agent-security-suite/core

# Run tests with coverage
npm run test:coverage

# Run integration tests
npm run test:integration
```

### Writing Tests

- Write unit tests for all new functions
- Add integration tests for API endpoints
- Include security tests for security features
- Test error conditions and edge cases
- Mock external dependencies

### Test Structure

```typescript
describe('SecurityChecker', () => {
  describe('dataLeakChecker', () => {
    it('should detect API keys in output', () => {
      // Test implementation
    });
    
    it('should not flag false positives', () => {
      // Test implementation
    });
  });
});
```

## Documentation

### Documentation Standards

- Use clear, concise language
- Include code examples
- Keep documentation up to date
- Use proper markdown formatting
- Include diagrams for complex concepts

### Types of Documentation

- **API Documentation**: OpenAPI/Swagger specs
- **CLI Documentation**: Help text and examples
- **Architecture Documentation**: System design and data flow
- **User Guides**: How to use the platform
- **Developer Guides**: How to contribute and extend

### Updating Documentation

- Update docs with every code change
- Include migration guides for breaking changes
- Add troubleshooting sections for common issues
- Keep examples current and working

## Getting Help

### Resources

- **Documentation**: https://docs.agentsecuritysuite.com
- **GitHub Issues**: For bug reports and feature requests
- **Discord**: For community discussions
- **Email**: For security issues and private matters

### Community Guidelines

- Be respectful and inclusive
- Help others learn and grow
- Share knowledge and best practices
- Follow the code of conduct

## Recognition

Contributors will be recognized in:

- **CONTRIBUTORS.md**: List of all contributors
- **Release Notes**: Credit for significant contributions
- **Documentation**: Attribution for documentation contributions
- **Community**: Recognition in community channels

Thank you for contributing to Agent Security Suite! 🚀
