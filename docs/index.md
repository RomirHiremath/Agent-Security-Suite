# AgenticSentryKit

Enterprise-friendly agent testing toolkit with deterministic security checks.

## Quick Start

```bash
pip install agentic-sentrykit
ask init
ask run -c policy.yaml -i examples/run_sample.json -o out/ --format html
```

## Features

- **Deterministic Checks**: Goal drift, hallucination, context poisoning, tool firewall, data leak
- **Framework Adapters**: OpenAI Agents, LangChain, AutoGen, CrewAI, AWS Strands
- **Enterprise Reports**: HTML, JSON, SARIF, JUnit with risk scoring
- **Benchmark Harness**: Scenario-based testing with golden verdicts
- **Observability**: OpenTelemetry spans, Prometheus metrics
- **CI/CD Ready**: GitHub Actions, PyPI packaging, SBOM generation

## Try in 60 Seconds

1. **Install**: `pip install agentic-sentrykit`
2. **Initialize**: `ask init` 
3. **Run Demo**: `ask run -c policy.yaml -i examples/run_sample.json -o out/ --format html`
4. **View Report**: Open `out/report.html`

## Framework Integration

```python
# OpenAI Agents
@sentrykit_guardrail(policy_path="policy.yaml")
def my_handler(prompt): ...

# LangChain  
config = {"callbacks": [SentryKitCallback(policy_path="policy.yaml")]}

# AutoGen
register_autogen_guard(policy_path="policy.yaml")

# CrewAI
result = run_with_guard(my_crew_task, policy_path="policy.yaml")

# AWS Strands
hook = StrandsGuardHook(policy_path="policy.yaml")
```