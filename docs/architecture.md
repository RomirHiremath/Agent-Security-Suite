# Agent Security Suite - Architecture

## Overview

Agent Security Suite is a multi-tenant SaaS platform that provides security, compliance, and reliability monitoring for AI agents and MCP servers. It transforms the existing SentryKit Python library into a production-ready, scalable platform.

## Current State → Target State

### Current (SentryKit)
```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   AI Agent      │───▶│   SentryKit      │───▶│  HTML Report    │
│   (Python)      │    │   (Python Lib)   │    │  (Local File)   │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

### Target (Agent Security Suite)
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

## Data Flow

### 1. Run Submission
```
User/CI → CLI/API → Queue → Worker → Database → Webhook/Slack
```

### 2. Real-time Evaluation
```
Agent Run → Policy Engine → Security Checks → Verdict → Report → Storage
```

### 3. Multi-tenant Scoping
```
Request → Auth Middleware → Tenant Context → Row-level Security → Response
```

## Threat Model

### External Threats
- **API Abuse**: Rate limiting, API key rotation, usage quotas
- **Data Exfiltration**: Tenant isolation, encrypted storage, audit logs
- **Authentication Bypass**: OAuth + MFA, session management, RBAC
- **Injection Attacks**: Input validation (Zod), output encoding, CSRF protection

### Internal Threats
- **Privilege Escalation**: Role-based access control, principle of least privilege
- **Data Leakage**: PII masking, tenant isolation, secure defaults
- **Insider Threats**: Audit logging, access reviews, anomaly detection

### Infrastructure Threats
- **DDoS**: Rate limiting, CDN, auto-scaling
- **Data Breach**: Encryption at rest/transit, backup security, incident response
- **Supply Chain**: Dependency scanning, container security, code signing

## Queue Design

### Job Types
```typescript
interface RunEvaluationJob {
  type: 'run_evaluation';
  payload: {
    runId: string;
    projectId: string;
    inputType: 'transcript' | 'mcp_manifest';
    inputData: any;
    policyId: string;
  };
}

interface ReportGenerationJob {
  type: 'report_generation';
  payload: {
    runId: string;
    format: 'html' | 'pdf';
  };
}

interface NotificationJob {
  type: 'notification';
  payload: {
    runId: string;
    integrationId: string;
    webhookUrl?: string;
    slackChannel?: string;
  };
}
```

### Queue Configuration
- **Redis**: Job storage and pub/sub
- **BullMQ**: Job processing with retries and dead letter queues
- **Concurrency**: 10 workers per queue type
- **Retry Policy**: Exponential backoff, max 3 retries
- **Dead Letter**: Failed jobs after max retries

## Multi-tenant Architecture

### Tenant Isolation
- **Database**: Row-level security with tenant_id
- **Storage**: Tenant-prefixed S3 buckets/keys
- **Cache**: Tenant-scoped Redis keys
- **Logs**: Tenant context in all log entries

### Resource Limits
```typescript
interface TenantLimits {
  plan: 'free' | 'pro' | 'business' | 'enterprise';
  maxProjects: number;
  maxRunsPerMonth: number;
  maxApiKeys: number;
  maxIntegrations: number;
  retentionDays: number;
}
```

## Security Architecture

### Authentication Flow
```
1. User → OAuth Provider (GitHub/Google)
2. Provider → Callback → JWT Token
3. JWT → API → Tenant Context
4. Request → RBAC Check → Resource Access
```

### API Security
- **Rate Limiting**: Per-tenant, per-endpoint limits
- **Input Validation**: Zod schemas for all inputs
- **Output Encoding**: XSS prevention
- **CSRF Protection**: SameSite cookies, CSRF tokens
- **CORS**: Strict origin validation

### Data Protection
- **Encryption**: AES-256 at rest, TLS 1.3 in transit
- **PII Masking**: Automatic detection and redaction
- **Audit Logging**: All sensitive operations logged
- **Data Retention**: Configurable per tenant
- **Right to Deletion**: GDPR-compliant data removal

## Scalability Design

### Horizontal Scaling
- **API**: Stateless, auto-scaling containers
- **Worker**: Queue-based, multiple instances
- **Database**: Read replicas, connection pooling
- **Cache**: Redis cluster for high availability

### Performance Optimization
- **Caching**: Redis for frequently accessed data
- **CDN**: Static assets and reports
- **Database**: Indexes on tenant_id, created_at
- **Background Jobs**: Async processing for heavy operations

## Monitoring & Observability

### Metrics
- **Business**: Runs per tenant, success rates, plan usage
- **Technical**: API latency, queue depth, error rates
- **Security**: Failed auth attempts, rate limit hits

### Logging
- **Structured Logs**: JSON format with tenant context
- **Request Tracing**: Correlation IDs across services
- **Error Tracking**: Sentry integration for exceptions

### Alerting
- **Critical**: Service down, security incidents
- **Warning**: High error rates, queue backlog
- **Info**: Plan limits approaching, new tenant signups

## Deployment Architecture

### Development
```
docker-compose up
├── postgres:5432
├── redis:6379
├── api:3001
├── worker:3002
└── web:3000
```

### Production
```
Vercel (Web) + Fly.io (API/Worker)
├── PostgreSQL (managed)
├── Redis (managed)
├── S3 (reports)
└── Stripe (billing)
```

## Technology Stack

### Backend
- **Runtime**: Node.js 20+
- **Framework**: Fastify (API), BullMQ (workers)
- **Database**: PostgreSQL + Prisma ORM
- **Cache**: Redis
- **Storage**: S3-compatible (local dev, S3 prod)

### Frontend
- **Framework**: Next.js 14 (App Router)
- **UI**: React + Tailwind CSS + shadcn/ui
- **Auth**: NextAuth.js
- **State**: Zustand

### Infrastructure
- **Containers**: Docker + docker-compose
- **CI/CD**: GitHub Actions
- **Monitoring**: OpenTelemetry + Prometheus
- **Error Tracking**: Sentry

### Security
- **Authentication**: OAuth 2.0 (GitHub, Google)
- **Authorization**: RBAC with JWT
- **Validation**: Zod schemas
- **Rate Limiting**: Redis-based
- **Encryption**: AES-256, TLS 1.3
