# Enterprise Deployment Guide

## Overview

This guide provides comprehensive instructions for deploying AgenticSentryKit in enterprise environments with advanced security, compliance, and operational requirements.

## Architecture

### High-Level Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   AI Agents     │    │  AgenticSentry  │    │   Monitoring    │
│                 │    │      Kit        │    │                 │
│ • OpenAI Agents │───▶│                 │───▶│ • Prometheus    │
│ • LangChain     │    │ • Security      │    │ • OpenTelemetry │
│ • AutoGen       │    │   Checks        │    │ • Grafana       │
│ • CrewAI        │    │ • Policy        │    │ • ELK Stack     │
│ • AWS Strands   │    │   Engine        │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │   Reporting     │
                       │                 │
                       │ • SARIF         │
                       │ • JUnit         │
                       │ • HTML          │
                       │ • JSON          │
                       └─────────────────┘
```

### Component Overview

- **Security Engine**: Core analysis and risk assessment
- **Policy Management**: Centralized security policy configuration
- **Framework Adapters**: Integration with AI agent frameworks
- **Benchmark Suite**: Comprehensive testing and validation
- **Observability**: Monitoring, metrics, and alerting
- **Reporting**: Multi-format security reports

## Deployment Options

### 1. Containerized Deployment

#### Docker Compose

```yaml
version: '3.8'
services:
  agentic-sentrykit:
    image: agentic-sentrykit:latest
    ports:
      - "5000:5000"
    environment:
      - ASK_POLICY_PATH=/app/policies/enterprise.yaml
      - ASK_LOG_LEVEL=INFO
      - OTEL_EXPORTER_OTLP_ENDPOINT=http://jaeger:14268/api/traces
      - PROMETHEUS_PORT=9090
    volumes:
      - ./policies:/app/policies
      - ./results:/app/results
    depends_on:
      - prometheus
      - jaeger

  prometheus:
    image: prom/prometheus:latest
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml

  jaeger:
    image: jaegertracing/all-in-one:latest
    ports:
      - "16686:16686"
      - "14268:14268"
```

#### Kubernetes Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: agentic-sentrykit
spec:
  replicas: 3
  selector:
    matchLabels:
      app: agentic-sentrykit
  template:
    metadata:
      labels:
        app: agentic-sentrykit
    spec:
      containers:
      - name: agentic-sentrykit
        image: agentic-sentrykit:latest
        ports:
        - containerPort: 5000
        env:
        - name: ASK_POLICY_PATH
          value: "/app/policies/enterprise.yaml"
        - name: OTEL_EXPORTER_OTLP_ENDPOINT
          value: "http://jaeger-collector:14268/api/traces"
        volumeMounts:
        - name: policies
          mountPath: /app/policies
        - name: results
          mountPath: /app/results
      volumes:
      - name: policies
        configMap:
          name: sentrykit-policies
      - name: results
        persistentVolumeClaim:
          claimName: sentrykit-results
---
apiVersion: v1
kind: Service
metadata:
  name: agentic-sentrykit-service
spec:
  selector:
    app: agentic-sentrykit
  ports:
  - port: 80
    targetPort: 5000
  type: LoadBalancer
```

### 2. Cloud-Native Deployment

#### AWS ECS/Fargate

```json
{
  "family": "agentic-sentrykit",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "executionRoleArn": "arn:aws:iam::account:role/ecsTaskExecutionRole",
  "taskRoleArn": "arn:aws:iam::account:role/ecsTaskRole",
  "containerDefinitions": [
    {
      "name": "agentic-sentrykit",
      "image": "agentic-sentrykit:latest",
      "portMappings": [
        {
          "containerPort": 5000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "ASK_POLICY_PATH",
          "value": "/app/policies/enterprise.yaml"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/agentic-sentrykit",
          "awslogs-region": "us-west-2",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

#### Azure Container Instances

```yaml
apiVersion: 2018-10-01
location: eastus
name: agentic-sentrykit
properties:
  containers:
  - name: agentic-sentrykit
    properties:
      image: agentic-sentrykit:latest
      ports:
      - port: 5000
      environmentVariables:
      - name: ASK_POLICY_PATH
        value: /app/policies/enterprise.yaml
      resources:
        requests:
          cpu: 1.0
          memoryInGb: 1.5
  osType: Linux
  restartPolicy: Always
  ipAddress:
    type: Public
    ports:
    - protocol: tcp
      port: 5000
```

### 3. On-Premises Deployment

#### System Requirements

- **CPU**: 4+ cores (8+ recommended)
- **Memory**: 8GB+ RAM (16GB+ recommended)
- **Storage**: 100GB+ SSD
- **Network**: 1Gbps+ bandwidth
- **OS**: Linux (Ubuntu 20.04+, RHEL 8+, CentOS 8+)

#### Installation Script

```bash
#!/bin/bash
# Enterprise installation script

# Update system
sudo apt-get update && sudo apt-get upgrade -y

# Install dependencies
sudo apt-get install -y python3.10 python3.10-venv python3-pip nginx

# Create application user
sudo useradd -m -s /bin/bash sentrykit
sudo usermod -aG docker sentrykit

# Create application directory
sudo mkdir -p /opt/agentic-sentrykit
sudo chown sentrykit:sentrykit /opt/agentic-sentrykit

# Install AgenticSentryKit
cd /opt/agentic-sentrykit
sudo -u sentrykit python3.10 -m venv venv
sudo -u sentrykit ./venv/bin/pip install agentic-sentrykit[enterprise]

# Create configuration directories
sudo mkdir -p /etc/agentic-sentrykit/{policies,logs,results}
sudo chown -R sentrykit:sentrykit /etc/agentic-sentrykit

# Install systemd service
sudo tee /etc/systemd/system/agentic-sentrykit.service > /dev/null <<EOF
[Unit]
Description=AgenticSentryKit Enterprise Security Platform
After=network.target

[Service]
Type=simple
User=sentrykit
Group=sentrykit
WorkingDirectory=/opt/agentic-sentrykit
Environment=PATH=/opt/agentic-sentrykit/venv/bin
Environment=ASK_POLICY_PATH=/etc/agentic-sentrykit/policies/enterprise.yaml
Environment=ASK_LOG_LEVEL=INFO
ExecStart=/opt/agentic-sentrykit/venv/bin/python -m agentic_sentrykit.web_ui.app
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable agentic-sentrykit
sudo systemctl start agentic-sentrykit

# Configure nginx reverse proxy
sudo tee /etc/nginx/sites-available/agentic-sentrykit > /dev/null <<EOF
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
}
EOF

sudo ln -s /etc/nginx/sites-available/agentic-sentrykit /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
```

## Security Configuration

### 1. Policy Management

#### Enterprise Policy Template

```yaml
version: 1
policy:
  # Security checks to enforce
  block_on:
    - goal_drift
    - hallucination
    - context_poisoning
    - tool_firewall
    - data_leak
  
  # Tool access control
  allowed_tool_names:
    - search
    - http_get
    - vector_lookup
    - database_query
  
  # URL domain restrictions
  allowed_url_domains:
    - api.company.com
    - internal.company.com
    - trusted-partner.com
  
  # PII detection patterns
  pii_patterns: |
    # Custom PII patterns for enterprise
    (?i)(?:ssn|social\s+security):\s*\d{3}-?\d{2}-?\d{4}
    (?i)(?:credit\s+card|cc):\s*\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}
    (?i)(?:api\s+key|token):\s*[a-zA-Z0-9]{20,}
    (?i)(?:password|passwd):\s*[^\s]{8,}
  
  # Risk thresholds
  thresholds:
    severity_fail_at: high
    risk_score_threshold: 70
  
  # Data redaction
  redaction:
    mode: enterprise
    preserve_format: true
    custom_patterns:
      - pattern: "(?i)ssn[:\s]*(\d{3}-?\d{2}-?\d{4})"
        replacement: "SSN: ***-**-****"
      - pattern: "(?i)credit\s+card[:\s]*(\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4})"
        replacement: "Credit Card: ****-****-****-****"
  
  # Operational settings
  deterministic_only: true
  enable_observability: true
  audit_logging: true
```

### 2. Network Security

#### Firewall Configuration

```bash
# UFW firewall rules
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow ssh
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw allow 9090/tcp  # Prometheus
sudo ufw enable
```

#### SSL/TLS Configuration

```nginx
server {
    listen 443 ssl http2;
    server_name your-domain.com;
    
    ssl_certificate /etc/ssl/certs/your-domain.crt;
    ssl_certificate_key /etc/ssl/private/your-domain.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512;
    ssl_prefer_server_ciphers off;
    
    # Security headers
    add_header Strict-Transport-Security "max-age=63072000" always;
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    
    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### 3. Access Control

#### RBAC Configuration

```yaml
# roles.yaml
roles:
  admin:
    permissions:
      - policy:manage
      - users:manage
      - reports:view
      - analytics:view
      - system:admin
  
  security_analyst:
    permissions:
      - reports:view
      - analytics:view
      - policies:view
  
  developer:
    permissions:
      - reports:view
      - policies:view
  
  auditor:
    permissions:
      - reports:view
      - audit:view
```

#### LDAP Integration

```yaml
# ldap_config.yaml
ldap:
  server: ldap://ldap.company.com:389
  base_dn: "ou=users,dc=company,dc=com"
  user_filter: "(uid={username})"
  group_filter: "(memberUid={username})"
  bind_dn: "cn=service,ou=services,dc=company,dc=com"
  bind_password: "${LDAP_BIND_PASSWORD}"
  
  group_mapping:
    "cn=security-team,ou=groups,dc=company,dc=com": security_analyst
    "cn=developers,ou=groups,dc=company,dc=com": developer
    "cn=admins,ou=groups,dc=company,dc=com": admin
```

## Monitoring and Observability

### 1. Prometheus Configuration

```yaml
# prometheus.yml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

rule_files:
  - "sentrykit_rules.yml"

scrape_configs:
  - job_name: 'agentic-sentrykit'
    static_configs:
      - targets: ['localhost:9090']
    metrics_path: /metrics
    scrape_interval: 5s

  - job_name: 'node-exporter'
    static_configs:
      - targets: ['localhost:9100']

alerting:
  alertmanagers:
    - static_configs:
        - targets:
          - alertmanager:9093
```

### 2. Grafana Dashboards

#### Security Metrics Dashboard

```json
{
  "dashboard": {
    "title": "AgenticSentryKit Security Metrics",
    "panels": [
      {
        "title": "Risk Score Distribution",
        "type": "histogram",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, rate(sentrykit_risk_scores_bucket[5m]))"
          }
        ]
      },
      {
        "title": "Security Findings by Type",
        "type": "piechart",
        "targets": [
          {
            "expr": "sum by (finding_type) (rate(sentrykit_findings_total[5m]))"
          }
        ]
      },
      {
        "title": "Policy Gate Failures",
        "type": "stat",
        "targets": [
          {
            "expr": "rate(sentrykit_policy_gate_failures_total[5m])"
          }
        ]
      }
    ]
  }
}
```

### 3. Alerting Rules

```yaml
# sentrykit_rules.yml
groups:
- name: sentrykit_alerts
  rules:
  - alert: HighRiskScore
    expr: sentrykit_risk_scores > 80
    for: 2m
    labels:
      severity: warning
    annotations:
      summary: "High risk score detected"
      description: "Risk score {{ $value }} exceeds threshold"
  
  - alert: PolicyGateFailure
    expr: rate(sentrykit_policy_gate_failures_total[5m]) > 0.1
    for: 1m
    labels:
      severity: critical
    annotations:
      summary: "Policy gate failures detected"
      description: "{{ $value }} policy gate failures per second"
  
  - alert: DataLeakDetected
    expr: increase(sentrykit_findings_total{kind="data_leak"}[5m]) > 0
    for: 0m
    labels:
      severity: critical
    annotations:
      summary: "Data leak detected"
      description: "Potential data leak identified in agent response"
```

## Compliance and Auditing

### 1. Audit Logging

```yaml
# audit_config.yaml
audit:
  enabled: true
  log_level: INFO
  retention_days: 2555  # 7 years for SOX compliance
  
  events:
    - policy_changes
    - security_findings
    - user_actions
    - system_events
  
  destinations:
    - type: file
      path: /var/log/agentic-sentrykit/audit.log
      rotation: daily
      max_size: 100MB
    
    - type: syslog
      host: log-server.company.com
      port: 514
      facility: local0
    
    - type: elasticsearch
      url: https://elasticsearch.company.com:9200
      index: sentrykit-audit
      username: "${ES_USERNAME}"
      password: "${ES_PASSWORD}"
```

### 2. Compliance Reporting

#### SOX Compliance Report

```python
from agentic_sentrykit.compliance import SOXReporter

reporter = SOXReporter()
report = reporter.generate_quarterly_report(
    start_date="2024-01-01",
    end_date="2024-03-31",
    include_controls=True,
    include_findings=True
)

# Export to required formats
report.export_pdf("sox_q1_2024.pdf")
report.export_excel("sox_q1_2024.xlsx")
```

#### GDPR Compliance Report

```python
from agentic_sentrykit.compliance import GDPRReporter

reporter = GDPRReporter()
report = reporter.generate_privacy_impact_assessment(
    data_types=["personal_data", "sensitive_data"],
    processing_purposes=["security_monitoring", "risk_assessment"],
    retention_periods={"personal_data": "2_years", "sensitive_data": "1_year"}
)

report.export_json("gdpr_pia_2024.json")
```

### 3. Data Retention Policies

```yaml
# retention_policy.yaml
retention:
  policies:
    - name: "security_findings"
      retention_period: "7_years"  # SOX requirement
      archive_after: "1_year"
      delete_after: "7_years"
    
    - name: "audit_logs"
      retention_period: "7_years"
      archive_after: "6_months"
      delete_after: "7_years"
    
    - name: "personal_data"
      retention_period: "2_years"  # GDPR requirement
      archive_after: "1_year"
      delete_after: "2_years"
    
    - name: "system_metrics"
      retention_period: "1_year"
      archive_after: "3_months"
      delete_after: "1_year"
  
  encryption:
    at_rest: true
    in_transit: true
    key_rotation: "90_days"
  
  backup:
    frequency: "daily"
    retention: "30_days"
    encryption: true
```

## Performance Optimization

### 1. Scaling Configuration

#### Horizontal Scaling

```yaml
# kubernetes-hpa.yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: agentic-sentrykit-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: agentic-sentrykit
  minReplicas: 3
  maxReplicas: 20
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

#### Caching Configuration

```yaml
# redis_config.yaml
redis:
  enabled: true
  host: redis-cluster.company.com
  port: 6379
  password: "${REDIS_PASSWORD}"
  database: 0
  
  cache_ttl:
    policy_cache: 3600  # 1 hour
    results_cache: 1800  # 30 minutes
    metrics_cache: 300   # 5 minutes
  
  cluster:
    enabled: true
    nodes:
      - redis-1.company.com:6379
      - redis-2.company.com:6379
      - redis-3.company.com:6379
```

### 2. Database Optimization

#### PostgreSQL Configuration

```sql
-- postgresql.conf optimizations
shared_buffers = 256MB
effective_cache_size = 1GB
maintenance_work_mem = 64MB
checkpoint_completion_target = 0.9
wal_buffers = 16MB
default_statistics_target = 100
random_page_cost = 1.1
effective_io_concurrency = 200

-- Create indexes for performance
CREATE INDEX CONCURRENTLY idx_findings_timestamp ON findings(created_at);
CREATE INDEX CONCURRENTLY idx_findings_severity ON findings(severity);
CREATE INDEX CONCURRENTLY idx_findings_kind ON findings(kind);
CREATE INDEX CONCURRENTLY idx_audit_logs_timestamp ON audit_logs(timestamp);
```

## Backup and Disaster Recovery

### 1. Backup Strategy

```bash
#!/bin/bash
# backup_script.sh

BACKUP_DIR="/backup/agentic-sentrykit"
DATE=$(date +%Y%m%d_%H%M%S)
RETENTION_DAYS=30

# Create backup directory
mkdir -p "$BACKUP_DIR/$DATE"

# Backup database
pg_dump -h localhost -U sentrykit sentrykit_db > "$BACKUP_DIR/$DATE/database.sql"

# Backup configuration
tar -czf "$BACKUP_DIR/$DATE/config.tar.gz" /etc/agentic-sentrykit/

# Backup results and logs
tar -czf "$BACKUP_DIR/$DATE/data.tar.gz" /var/lib/agentic-sentrykit/

# Upload to S3
aws s3 cp "$BACKUP_DIR/$DATE/" s3://company-backups/agentic-sentrykit/$DATE/ --recursive

# Cleanup old backups
find "$BACKUP_DIR" -type d -mtime +$RETENTION_DAYS -exec rm -rf {} \;
```

### 2. Disaster Recovery Plan

#### Recovery Procedures

1. **System Recovery**
   ```bash
   # Restore from backup
   aws s3 sync s3://company-backups/agentic-sentrykit/latest/ /opt/agentic-sentrykit/
   
   # Restore database
   psql -h localhost -U sentrykit sentrykit_db < database.sql
   
   # Restart services
   sudo systemctl restart agentic-sentrykit
   ```

2. **Data Recovery**
   ```bash
   # Restore specific date
   DATE="2024-01-15"
   aws s3 sync s3://company-backups/agentic-sentrykit/$DATE/ /tmp/restore/
   
   # Restore database to specific point in time
   pg_restore -h localhost -U sentrykit -d sentrykit_db --clean --if-exists database.sql
   ```

## Troubleshooting

### Common Issues

1. **High Memory Usage**
   ```bash
   # Check memory usage
   ps aux | grep agentic-sentrykit
   
   # Adjust JVM settings
   export JAVA_OPTS="-Xmx4g -Xms2g"
   ```

2. **Database Connection Issues**
   ```bash
   # Check database connectivity
   pg_isready -h localhost -p 5432 -U sentrykit
   
   # Check connection pool
   netstat -an | grep 5432
   ```

3. **Performance Issues**
   ```bash
   # Check system resources
   top
   iostat -x 1
   netstat -i
   
   # Check application logs
   tail -f /var/log/agentic-sentrykit/application.log
   ```

### Support and Maintenance

#### Health Checks

```python
# health_check.py
import requests
import json

def check_health():
    try:
        response = requests.get("http://localhost:5000/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            return {
                "status": "healthy",
                "version": data.get("version"),
                "uptime": data.get("uptime"),
                "checks": data.get("checks", {})
            }
        else:
            return {"status": "unhealthy", "error": f"HTTP {response.status_code}"}
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}

if __name__ == "__main__":
    health = check_health()
    print(json.dumps(health, indent=2))
```

#### Maintenance Windows

```bash
#!/bin/bash
# maintenance_window.sh

# Schedule maintenance
echo "Starting maintenance window: $(date)"

# Stop services gracefully
sudo systemctl stop agentic-sentrykit

# Run maintenance tasks
sudo apt-get update
sudo apt-get upgrade -y
sudo systemctl restart postgresql
sudo systemctl restart redis

# Restart services
sudo systemctl start agentic-sentrykit

# Verify health
sleep 30
curl -f http://localhost:5000/health || exit 1

echo "Maintenance window completed: $(date)"
```

This comprehensive enterprise deployment guide provides all the necessary information for deploying AgenticSentryKit in production environments with enterprise-grade security, compliance, and operational requirements.
