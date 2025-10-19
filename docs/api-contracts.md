# API Contracts & JSON Shapes

## Base URL
- Development: `http://localhost:3001/api/v1`
- Production: `https://api.agentsecuritysuite.com/api/v1`

## Authentication
All endpoints require authentication via:
- **Bearer Token**: `Authorization: Bearer <jwt_token>`
- **API Key**: `Authorization: Bearer <api_key>`

## Pagination
Default pagination parameters:
```typescript
interface PaginationParams {
  page?: number;      // default: 1
  limit?: number;     // default: 20, max: 100
  sort?: string;      // default: "createdAt"
  order?: "asc" | "desc"; // default: "desc"
}
```

## Multi-tenant Scoping
All endpoints automatically scope to the authenticated user's tenant context.

## API Endpoints

### Authentication

#### POST /auth/login
```typescript
interface LoginRequest {
  email: string;
  password: string;
}

interface LoginResponse {
  user: User;
  token: string;
  tenant: Tenant;
}
```

#### POST /auth/oauth/{provider}
```typescript
interface OAuthRequest {
  code: string;
  state?: string;
}

interface OAuthResponse {
  user: User;
  token: string;
  tenant: Tenant;
  isNewUser: boolean;
}
```

### Tenants

#### GET /tenants
```typescript
interface TenantResponse {
  id: string;
  name: string;
  slug: string;
  plan: Plan;
  baaFlag: boolean;
  createdAt: string;
  updatedAt: string;
}
```

#### PUT /tenants
```typescript
interface UpdateTenantRequest {
  name?: string;
  baaFlag?: boolean;
}
```

### Projects

#### GET /projects
```typescript
interface ProjectsResponse {
  data: Project[];
  pagination: PaginationMeta;
}

interface Project {
  id: string;
  name: string;
  type: ProjectType;
  repoUrl?: string;
  description?: string;
  createdAt: string;
  updatedAt: string;
  allowlist?: Allowlist;
  integrations: Integration[];
}
```

#### POST /projects
```typescript
interface CreateProjectRequest {
  name: string;
  type: ProjectType;
  repoUrl?: string;
  description?: string;
}
```

#### GET /projects/{id}
```typescript
interface ProjectDetailResponse extends Project {
  runs: Run[];
  scorecards: Scorecard[];
  recentRuns: Run[];
}
```

#### PUT /projects/{id}
```typescript
interface UpdateProjectRequest {
  name?: string;
  repoUrl?: string;
  description?: string;
}
```

#### DELETE /projects/{id}
```typescript
// 204 No Content
```

### Policy Packs

#### GET /policy-packs
```typescript
interface PolicyPacksResponse {
  data: PolicyPack[];
}

interface PolicyPack {
  id: string;
  key: string;
  title: string;
  description: string;
  version: string;
  enabledByDefault: boolean;
  policies: Policy[];
  createdAt: string;
  updatedAt: string;
}
```

#### POST /policy-packs/{id}/enable
```typescript
interface EnablePolicyPackRequest {
  projectId: string;
}
```

#### POST /policy-packs/{id}/disable
```typescript
interface DisablePolicyPackRequest {
  projectId: string;
}
```

### Allowlists

#### GET /projects/{projectId}/allowlist
```typescript
interface AllowlistResponse {
  id: string;
  projectId: string;
  tools: string[];
  urls: string[];
  filetypes: string[];
  createdAt: string;
  updatedAt: string;
}
```

#### PUT /projects/{projectId}/allowlist
```typescript
interface UpdateAllowlistRequest {
  tools?: string[];
  urls?: string[];
  filetypes?: string[];
}
```

### Runs

#### POST /runs
```typescript
interface CreateRunRequest {
  projectId: string;
  inputType: InputType;
  inputData: any; // transcript or MCP manifest
}

interface CreateRunResponse {
  id: string;
  status: RunStatus;
  startedAt: string;
}
```

#### GET /runs
```typescript
interface RunsResponse {
  data: Run[];
  pagination: PaginationMeta;
}

interface Run {
  id: string;
  projectId: string;
  inputType: InputType;
  status: RunStatus;
  startedAt: string;
  completedAt?: string;
  createdAt: string;
  findings?: RunFinding[];
  scorecard?: Scorecard;
}
```

#### GET /runs/{id}
```typescript
interface RunDetailResponse extends Run {
  project: Project;
  findings: RunFinding[];
  scorecard: Scorecard;
  reportUrl?: string;
}
```

#### GET /runs/{id}/report
```typescript
// Returns HTML report
// Content-Type: text/html
```

#### GET /runs/{id}/report.pdf
```typescript
// Returns PDF report
// Content-Type: application/pdf
```

### Scorecards & Analytics

#### GET /projects/{projectId}/scorecards
```typescript
interface ScorecardsResponse {
  data: Scorecard[];
  pagination: PaginationMeta;
}

interface Scorecard {
  id: string;
  projectId: string;
  runId: string;
  totalScore: number;
  breakdown: ScoreBreakdown;
  createdAt: string;
}
```

#### GET /projects/{projectId}/analytics
```typescript
interface AnalyticsResponse {
  period: {
    start: string;
    end: string;
  };
  summary: {
    totalRuns: number;
    averageScore: number;
    passRate: number;
    topViolations: ViolationSummary[];
  };
  trends: {
    daily: DailyTrend[];
    weekly: WeeklyTrend[];
  };
}

interface ViolationSummary {
  policyKey: string;
  policyTitle: string;
  count: number;
  severity: Severity;
}

interface DailyTrend {
  date: string;
  runs: number;
  averageScore: number;
  violations: number;
}
```

### Integrations

#### GET /projects/{projectId}/integrations
```typescript
interface IntegrationsResponse {
  data: Integration[];
}

interface Integration {
  id: string;
  projectId: string;
  type: IntegrationType;
  config: IntegrationConfig;
  enabled: boolean;
  createdAt: string;
  updatedAt: string;
}
```

#### POST /projects/{projectId}/integrations
```typescript
interface CreateIntegrationRequest {
  type: IntegrationType;
  config: IntegrationConfig;
}

interface IntegrationConfig {
  // Slack
  slack?: {
    webhookUrl: string;
    channel?: string;
  };
  
  // Webhook
  webhook?: {
    url: string;
    secret?: string;
    headers?: Record<string, string>;
  };
  
  // GitHub Action
  github?: {
    repository: string;
    workflowFile?: string;
  };
}
```

#### PUT /integrations/{id}
```typescript
interface UpdateIntegrationRequest {
  config?: IntegrationConfig;
  enabled?: boolean;
}
```

#### DELETE /integrations/{id}
```typescript
// 204 No Content
```

### API Keys

#### GET /api-keys
```typescript
interface ApiKeysResponse {
  data: ApiKey[];
}

interface ApiKey {
  id: string;
  name: string;
  scopes: string[];
  lastUsedAt?: string;
  createdAt: string;
  expiresAt?: string;
}
```

#### POST /api-keys
```typescript
interface CreateApiKeyRequest {
  name: string;
  scopes: string[];
  expiresAt?: string;
}

interface CreateApiKeyResponse {
  id: string;
  name: string;
  key: string; // Only returned once
  scopes: string[];
  expiresAt?: string;
  createdAt: string;
}
```

#### DELETE /api-keys/{id}
```typescript
// 204 No Content
```

### Usage & Billing

#### GET /usage
```typescript
interface UsageResponse {
  currentPeriod: {
    start: string;
    end: string;
  };
  plan: {
    name: Plan;
    limits: PlanLimits;
  };
  usage: {
    runs: number;
    apiCalls: number;
    storageGb: number;
  };
  billing: {
    status: "active" | "past_due" | "canceled";
    nextBillingDate?: string;
    amount?: number;
  };
}

interface PlanLimits {
  maxRuns: number;
  maxApiCalls: number;
  maxStorageGb: number;
  maxProjects: number;
  maxApiKeys: number;
  retentionDays: number;
}
```

### Audit Logs

#### GET /audit-logs
```typescript
interface AuditLogsResponse {
  data: AuditLog[];
  pagination: PaginationMeta;
}

interface AuditLog {
  id: string;
  action: string;
  targetType?: string;
  targetId?: string;
  actor: {
    type: "user" | "api_key";
    id: string;
    name?: string;
  };
  meta?: Record<string, any>;
  occurredAt: string;
}
```

## Error Responses

### Standard Error Format
```typescript
interface ErrorResponse {
  error: {
    code: string;
    message: string;
    details?: Record<string, any>;
  };
  requestId: string;
  timestamp: string;
}
```

### Common Error Codes
- `UNAUTHORIZED`: Invalid or missing authentication
- `FORBIDDEN`: Insufficient permissions
- `NOT_FOUND`: Resource not found
- `VALIDATION_ERROR`: Invalid request data
- `RATE_LIMITED`: Too many requests
- `QUOTA_EXCEEDED`: Plan limits exceeded
- `INTERNAL_ERROR`: Server error

### HTTP Status Codes
- `200`: Success
- `201`: Created
- `204`: No Content
- `400`: Bad Request
- `401`: Unauthorized
- `403`: Forbidden
- `404`: Not Found
- `409`: Conflict
- `422`: Validation Error
- `429`: Too Many Requests
- `500`: Internal Server Error

## Rate Limiting

### Limits by Plan
- **Free**: 100 requests/hour
- **Pro**: 1,000 requests/hour
- **Business**: 10,000 requests/hour
- **Enterprise**: 100,000 requests/hour

### Headers
```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 999
X-RateLimit-Reset: 1640995200
```

## Webhooks

### Run Completed Webhook
```typescript
interface RunCompletedWebhook {
  event: "run.completed";
  data: {
    runId: string;
    projectId: string;
    status: RunStatus;
    score: number;
    findings: RunFinding[];
    reportUrl: string;
  };
  timestamp: string;
  signature: string; // HMAC-SHA256
}
```

### Security Alert Webhook
```typescript
interface SecurityAlertWebhook {
  event: "security.alert";
  data: {
    runId: string;
    projectId: string;
    severity: Severity;
    policyKey: string;
    policyTitle: string;
    evidence: Record<string, any>;
  };
  timestamp: string;
  signature: string;
}
```
