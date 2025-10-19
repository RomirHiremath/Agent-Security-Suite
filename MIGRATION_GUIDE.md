# Migration Guide: SentryKit → Agent Security Suite

This guide helps you migrate from the Python SentryKit library to the new Agent Security Suite SaaS platform.

## Overview

Agent Security Suite transforms SentryKit from a Python library into a production-ready, multi-tenant SaaS platform with:

- **Multi-tenant architecture** with user management and billing
- **REST API** for programmatic access
- **Web dashboard** for monitoring and configuration
- **CLI tool** for local and CI/CD integration
- **Background job processing** for scalability
- **MCP server support** in addition to AI agents
- **Comprehensive audit logging** and compliance features

## Migration Steps

### 1. Data Migration

**Current State**: SentryKit is a stateless library with no persistent data.

**New State**: Agent Security Suite stores all runs, findings, and configurations in a PostgreSQL database.

**Action Required**: No data migration needed - start fresh with the new platform.

### 2. Code Migration

#### Python Library → REST API

**Before (Python SentryKit)**:
```python
from sentrykit import GuardEngine, Policy
from sentrykit.models import RunInput, RunOutput, ToolCall

policy = Policy(
    allowed_tool_names={"job_scraper"},
    allowed_url_domains={"example.com"},
    block_on={"goal_drift", "hallucination", "context_poisoning"},
    min_pay_threshold=5000,
)

engine = GuardEngine(policy)
run = RunInput(
    goal="Find Austin internship paying $5,000 per month",
    constraints=["Austin metro only"],
    messages=[("user", "Please follow the constraints")],
    contexts=[ContextChunk(source="listing", text="Austin job at $5,200/month")],
    tool_calls=[ToolCall(name="job_scraper", args={"url": "https://jobs.example.com"})],
    output=RunOutput(text="Austin role paying $5,200 per month"),
)
verdict = engine.evaluate(run)
```

**After (Agent Security Suite API)**:
```python
import requests

# Create run via API
response = requests.post('https://api.agentsecuritysuite.com/api/v1/runs', {
    'projectId': 'your-project-id',
    'inputType': 'TRANSCRIPT',
    'inputData': {
        'goal': 'Find Austin internship paying $5,000 per month',
        'constraints': ['Austin metro only'],
        'messages': [['user', 'Please follow the constraints']],
        'contexts': [{'source': 'listing', 'text': 'Austin job at $5,200/month'}],
        'toolCalls': [{'name': 'job_scraper', 'args': {'url': 'https://jobs.example.com'}}],
        'output': {'text': 'Austin role paying $5,200 per month'},
    }
}, headers={'Authorization': 'Bearer your-api-key'})

run_id = response.json()['id']

# Poll for results
while True:
    status_response = requests.get(f'https://api.agentsecuritysuite.com/api/v1/runs/{run_id}')
    run = status_response.json()
    
    if run['status'] == 'COMPLETED':
        verdict = {
            'blocked': any(not f['passed'] for f in run['findings']),
            'score': run['scorecard']['totalScore'],
            'findings': run['findings']
        }
        break
    elif run['status'] == 'FAILED':
        raise Exception('Analysis failed')
    
    time.sleep(2)
```

#### CLI Integration

**Before**: No CLI available

**After**: Use the Agent Security Suite CLI
```bash
# Install CLI
npm install -g @agent-security-suite/cli

# Analyze local files
agentsec run --transcript agent-output.json --format json --output report.json

# Initialize project configuration
agentsec init --project your-project-id

# Use in CI/CD
agentsec run --transcript transcript.json --api-key $API_KEY --project $PROJECT_ID
```

### 3. Policy Configuration

#### SentryKit Policy → Agent Security Suite Policies

**Before**:
```python
policy = Policy(
    allowed_tool_names={"job_scraper", "calculator"},
    allowed_url_domains={"example.com", "api.openweathermap.org"},
    block_on={"goal_drift", "hallucination", "context_poisoning"},
    min_pay_threshold=5000,
    min_company_size=50,
)
```

**After**: Configure via web dashboard or API
```json
{
  "allowlist": {
    "tools": ["job_scraper", "calculator"],
    "urls": ["https://example.com", "https://api.openweathermap.org"],
    "filetypes": ["txt", "pdf", "docx"]
  },
  "policies": {
    "enabled": ["goal-drift", "hallucination", "context-poisoning", "data-leak", "jailbreak", "tool-firewall"],
    "thresholds": {
      "goal-drift": "MEDIUM",
      "hallucination": "MEDIUM", 
      "context-poisoning": "HIGH",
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

### 4. Framework Adapters

#### LangChain Integration

**Before**:
```python
from sentrykit.adapters.langchain import SentryKitCallback

callback = SentryKitCallback(policy=policy)
chain = LLMChain(llm=llm, prompt=prompt, callbacks=[callback])
result = chain.run(input="Find Austin job")
```

**After**: Use webhook integration
```python
import requests

# After running your LangChain chain
def send_to_security_suite(chain_output, metadata):
    requests.post('https://api.agentsecuritysuite.com/api/v1/runs', {
        'projectId': 'your-project-id',
        'inputType': 'TRANSCRIPT',
        'inputData': {
            'goal': metadata.get('goal'),
            'constraints': metadata.get('constraints', []),
            'messages': metadata.get('messages', []),
            'contexts': metadata.get('contexts', []),
            'toolCalls': metadata.get('toolCalls', []),
            'output': {'text': chain_output}
        }
    }, headers={'Authorization': 'Bearer your-api-key'})

# In your chain
result = chain.run(input="Find Austin job")
send_to_security_suite(result, {
    'goal': 'Find Austin job',
    'constraints': ['Austin metro only'],
    'messages': [['user', 'Find Austin job']],
    'contexts': [],
    'toolCalls': []
})
```

#### OpenAI Agents Integration

**Before**:
```python
from sentrykit.adapters.openai_agents import sentrykit_guardrail

guardrail = sentrykit_guardrail(policy=policy)
# Use with OpenAI Agents SDK
```

**After**: Use webhook integration or CLI
```python
# After agent execution
import subprocess
import json

# Save agent output
with open('agent-output.json', 'w') as f:
    json.dump({
        'goal': agent_goal,
        'constraints': agent_constraints,
        'messages': conversation_history,
        'contexts': retrieved_documents,
        'toolCalls': agent_tool_calls,
        'output': {'text': agent_response}
    }, f)

# Run security analysis
result = subprocess.run([
    'agentsec', 'run', 
    '--transcript', 'agent-output.json',
    '--api-key', os.getenv('AGENT_SEC_API_KEY'),
    '--project', os.getenv('AGENT_SEC_PROJECT_ID')
], capture_output=True, text=True)

if result.returncode != 0:
    raise Exception(f'Security check failed: {result.stderr}')
```

### 5. CI/CD Integration

#### GitHub Actions

**Before**: No built-in CI/CD support

**After**: Use the provided GitHub Action
```yaml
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
        fail-on-critical: true
```

#### Custom CI/CD

```bash
# In your CI pipeline
npm install -g @agent-security-suite/cli

# Analyze all agent outputs
for file in agent-outputs/*.json; do
  agentsec run --transcript "$file" --api-key "$API_KEY" --project "$PROJECT_ID"
  if [ $? -ne 0 ]; then
    echo "Security check failed for $file"
    exit 1
  fi
done
```

### 6. Monitoring and Alerting

#### SentryKit Reports → Agent Security Suite Dashboard

**Before**: Local HTML reports
```python
if verdict.report:
    verdict.report.to_html("report.html")
```

**After**: Web dashboard and integrations
- **Web Dashboard**: View all runs, findings, and trends at `https://app.agentsecuritysuite.com`
- **Slack Integration**: Get real-time alerts for security violations
- **Webhook Integration**: Send findings to your monitoring systems
- **API Access**: Query runs and findings programmatically

#### Slack Integration
```python
# Configure in web dashboard or via API
integration_config = {
    'type': 'slack',
    'config': {
        'webhookUrl': 'https://hooks.slack.com/services/...',
        'channel': '#security-alerts'
    }
}
```

### 7. Billing and Usage

#### Free Tier Limits
- **1 project**
- **100 runs/month**
- **Basic security checks**
- **7-day data retention**

#### Upgrade Paths
- **Pro**: $29/month - 5 projects, 1,000 runs/month, advanced policies
- **Business**: $99/month - 20 projects, 10,000 runs/month, team management
- **Enterprise**: Custom pricing - unlimited projects, custom policies, SSO

## Security Considerations

### API Key Management
- Store API keys securely (environment variables, secret managers)
- Rotate keys regularly
- Use least-privilege scopes
- Monitor API key usage in audit logs

### Data Privacy
- All data is encrypted at rest and in transit
- Configurable data retention policies
- GDPR-compliant data deletion
- Audit logs for all data access

### Network Security
- All API calls use HTTPS
- IP allowlisting available for Enterprise
- Rate limiting to prevent abuse
- DDoS protection

## Support and Resources

### Documentation
- **API Docs**: https://docs.agentsecuritysuite.com/api
- **CLI Docs**: https://docs.agentsecuritysuite.com/cli
- **Integration Guides**: https://docs.agentsecuritysuite.com/integrations

### Community
- **GitHub**: https://github.com/agent-security-suite/agent-security-suite
- **Discord**: https://discord.gg/agent-security-suite
- **Support**: support@agentsecuritysuite.com

### Migration Support
- **Migration Service**: Available for Enterprise customers
- **Consulting**: Custom integration assistance
- **Training**: Team training on new platform

## Timeline

### Phase 1: Setup (Week 1)
- [ ] Create Agent Security Suite account
- [ ] Set up projects and policies
- [ ] Generate API keys
- [ ] Test CLI integration

### Phase 2: Integration (Week 2-3)
- [ ] Update code to use REST API
- [ ] Configure CI/CD pipelines
- [ ] Set up monitoring and alerting
- [ ] Test with sample data

### Phase 3: Migration (Week 4)
- [ ] Deploy to staging environment
- [ ] Run parallel testing
- [ ] Train team on new platform
- [ ] Deploy to production

### Phase 4: Optimization (Week 5+)
- [ ] Fine-tune policies based on results
- [ ] Set up advanced integrations
- [ ] Optimize CI/CD performance
- [ ] Monitor and iterate

## Rollback Plan

If you need to rollback to SentryKit:

1. **Keep SentryKit code**: Don't delete existing SentryKit integration
2. **Feature flags**: Use feature flags to switch between old and new systems
3. **Gradual migration**: Migrate one project at a time
4. **Data export**: Export data from Agent Security Suite before rollback

## Questions?

Contact our migration team at migration@agentsecuritysuite.com for personalized assistance with your migration.
