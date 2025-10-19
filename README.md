# Agent Security Suite

> **Production-ready, multi-tenant SaaS for AI agent and MCP server security monitoring**

Agent Security Suite transforms the original SentryKit Python library into a comprehensive, scalable platform that provides real-time security, compliance, and reliability monitoring for AI agents and MCP (Model Context Protocol) servers.

## 🚀 Quick Start

### 1. Local Development

```bash
# Clone the repository
git clone https://github.com/agent-security-suite/agent-security-suite.git
cd agent-security-suite

# Install dependencies
npm install

# Start development environment
npm run docker:dev

# Run database migrations
npm run db:migrate

# Seed with demo data
npm run db:seed

# Start all services
npm run dev
```

### 2. Using the CLI

```bash
# Install CLI globally
npm install -g @agent-security-suite/cli

# Analyze a transcript
agentsec run --transcript agent-output.json --format json

# Initialize project configuration
agentsec init --project your-project-id

# Use with API
agentsec run --transcript transcript.json --api-key $API_KEY --project $PROJECT_ID
```

### 3. CI/CD Integration

```yaml
# .github/workflows/security.yml
name: Agent Security Check
on: [push, pull_request]

jobs:
  security-check:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v4
    - name: Run Agent Security Check
      uses: agent-security-suite/action@v1
      with:
        api-key: ${{ secrets.AGENT_SEC_API_KEY }}
        project-id: ${{ secrets.AGENT_SEC_PROJECT_ID }}
```

## 🛡️ Security Features

### Core Security Checks

- **🔍 Data Leak Detection**: Identifies secrets, API keys, and PII exposure
- **🚫 Jailbreak Prevention**: Detects attempts to bypass safety controls
- **🛡️ Context Poisoning**: Scans for override phrases and off-policy domains
- **🎯 Goal Drift**: Ensures agent output matches stated goals and constraints
- **🔧 Tool Firewall**: Enforces allowlists for tool calls and URLs
- **📊 Hallucination Detection**: Validates claims against evidence
- **🔒 MCP Security**: Validates MCP manifests for security issues

### Advanced Features

- **Multi-tenant Architecture**: Complete tenant isolation and data security
- **Real-time Analysis**: Sub-50ms response times for security checks
- **Deterministic Results**: Rule-based checks, not AI-based guessing
- **Comprehensive Reporting**: HTML/PDF reports with detailed findings
- **Audit Logging**: Complete audit trail for compliance
- **Integration Support**: Slack, webhooks, and custom integrations

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   AI Agent      │───▶│   CLI/API        │───▶│   Web Dashboard │
│   MCP Server    │    │   (Node.js)      │    │   (Next.js)     │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌──────────────────┐
                       │   Background     │
                       │   Worker         │
                       │   (BullMQ)       │
                       └──────────────────┘
                                │
                                ▼
                       ┌──────────────────┐
                       │   Database       │
                       │   (PostgreSQL)   │
                       └──────────────────┘
```

## 📦 Packages

### Core Packages

- **`@agent-security-suite/core`**: Core security engine and types
- **`@agent-security-suite/policies`**: Security policies and checkers
- **`@agent-security-suite/cli`**: Command-line interface

### Applications

- **`apps/web`**: Next.js dashboard for monitoring and configuration
- **`apps/api`**: Fastify API server with multi-tenant support
- **`apps/worker`**: Background job processor for scalable analysis

## 🔧 Configuration

### Environment Variables

```bash
# Database
DATABASE_URL="postgresql://postgres:password@localhost:5432/agent_security_suite"

# Redis
REDIS_URL="redis://localhost:6379"

# Authentication
NEXTAUTH_SECRET="your-nextauth-secret"
JWT_SECRET="your-jwt-secret"

# OAuth Providers
GITHUB_CLIENT_ID="your-github-client-id"
GOOGLE_CLIENT_ID="your-google-client-id"

# Storage
AWS_S3_BUCKET="agent-security-suite-reports"

# Stripe (Billing)
STRIPE_SECRET_KEY="sk_test_..."
```

### Policy Configuration

```json
{
  "allowlist": {
    "tools": ["search", "calculator", "weather"],
    "urls": ["https://api.example.com"],
    "filetypes": ["txt", "pdf", "docx"]
  },
  "policies": {
    "enabled": ["data-leak", "jailbreak", "tool-firewall"],
    "thresholds": {
      "data-leak": "CRITICAL",
      "jailbreak": "HIGH",
      "tool-firewall": "MEDIUM"
    }
  },
  "constraints": {
    "minPayThreshold": 5000,
    "minCompanySize": 50
  }
}
```

## 🚀 Deployment

### Docker Compose (Development)

```bash
docker-compose -f docker-compose.dev.yml up
```

### Production Deployment

- **Web**: Deploy to Vercel
- **API**: Deploy to Fly.io or Render
- **Database**: Use managed PostgreSQL
- **Redis**: Use managed Redis
- **Storage**: Use S3-compatible storage

### Environment Setup

1. **Database**: Set up PostgreSQL with proper indexes
2. **Redis**: Configure Redis for job queues and caching
3. **Storage**: Set up S3-compatible storage for reports
4. **Monitoring**: Configure logging and error tracking
5. **Security**: Set up SSL certificates and security headers

## 📊 Usage Examples

### API Usage

```typescript
// Create a run
const response = await fetch('/api/v1/runs', {
  method: 'POST',
  headers: {
    'Authorization': 'Bearer your-api-key',
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    projectId: 'your-project-id',
    inputType: 'TRANSCRIPT',
    inputData: {
      goal: 'Find Austin internship paying $5,000 per month',
      constraints: ['Austin metro only'],
      messages: [['user', 'Please follow the constraints']],
      contexts: [{'source': 'listing', 'text': 'Austin job at $5,200/month'}],
      toolCalls: [{'name': 'job_scraper', 'args': {'url': 'https://jobs.example.com'}}],
      output: {'text': 'Austin role paying $5,200 per month'}
    }
  })
});

const run = await response.json();
```

### CLI Usage

```bash
# Analyze local file
agentsec run --transcript agent-output.json --format json --output report.json

# Use with remote API
agentsec run --transcript transcript.json --api-key $API_KEY --project $PROJECT_ID

# Initialize project
agentsec init --project your-project-id
```

### Framework Integration

```python
# Python integration example
import requests

def analyze_agent_output(agent_output, metadata):
    response = requests.post('https://api.agentsecuritysuite.com/api/v1/runs', {
        'projectId': 'your-project-id',
        'inputType': 'TRANSCRIPT',
        'inputData': {
            'goal': metadata.get('goal'),
            'constraints': metadata.get('constraints', []),
            'messages': metadata.get('messages', []),
            'contexts': metadata.get('contexts', []),
            'toolCalls': metadata.get('toolCalls', []),
            'output': {'text': agent_output}
        }
    }, headers={'Authorization': 'Bearer your-api-key'})
    
    return response.json()
```

## 🔒 Security & Compliance

### Security Features

- **Multi-tenant Isolation**: Complete data separation between tenants
- **Encryption**: AES-256 at rest, TLS 1.3 in transit
- **Authentication**: OAuth 2.0, JWT tokens, API keys
- **Authorization**: Role-based access control (RBAC)
- **Audit Logging**: Comprehensive audit trail
- **Rate Limiting**: API rate limiting and abuse prevention

### Compliance

- **SOC 2 Type II**: Annual security audit
- **GDPR**: Data protection and privacy compliance
- **CCPA**: California privacy law compliance
- **HIPAA**: Healthcare compliance (BAA available)

## 📈 Pricing

### Free Tier
- 1 project
- 100 runs/month
- Basic security checks
- 7-day data retention

### Pro ($29/month)
- 5 projects
- 1,000 runs/month
- Advanced policies
- 30-day data retention
- Slack integration

### Business ($99/month)
- 20 projects
- 10,000 runs/month
- Team management
- 90-day data retention
- Custom integrations

### Enterprise (Custom)
- Unlimited projects
- Custom run limits
- Custom policies
- SSO/SAML
- Dedicated support

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

### Development Setup

   ```bash
# Install dependencies
npm install

# Start development environment
npm run docker:dev

# Run tests
npm run test

# Run linting
npm run lint
```

### Project Structure

- **`apps/`**: Applications (web, api, worker)
- **`packages/`**: Shared packages (core, policies, cli)
- **`docs/`**: Documentation
- **`prisma/`**: Database schema and migrations

## 📚 Documentation

- **[API Documentation](https://docs.agentsecuritysuite.com/api)**
- **[CLI Documentation](https://docs.agentsecuritysuite.com/cli)**
- **[Integration Guides](https://docs.agentsecuritysuite.com/integrations)**
- **[Security Guide](https://docs.agentsecuritysuite.com/security)**
- **[Migration Guide](MIGRATION_GUIDE.md)**

## 🆘 Support

- **Documentation**: https://docs.agentsecuritysuite.com
- **GitHub Issues**: https://github.com/agent-security-suite/agent-security-suite/issues
- **Discord**: https://discord.gg/agent-security-suite
- **Email**: support@agentsecuritysuite.com
- **Security**: security@agentsecuritysuite.com

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built on the foundation of [SentryKit](https://github.com/varundataquest/AgenticSentryKit)
- Inspired by the need for production-ready AI agent security
- Community feedback and contributions

---

**Agent Security Suite** - Protecting AI agents and MCP servers in production environments.

[![Security](https://img.shields.io/badge/security-verified-green.svg)](SECURITY.md)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)](package.json)