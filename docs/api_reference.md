# AgenticSentryKit API Reference

## Overview

AgenticSentryKit provides a comprehensive API for enterprise-grade AI agent security testing. This reference covers all public APIs, classes, and functions.

## Core Modules

### `agentic_sentrykit.engine`

The main engine module that orchestrates security checks and risk assessment.

#### `run_checks(run_input: RunInput, policy: PolicyFile) -> CheckResult`

Executes all configured security checks on agent run data.

**Parameters:**
- `run_input` (RunInput): The agent run data to analyze
- `policy` (PolicyFile): Security policy configuration

**Returns:**
- `CheckResult`: Complete analysis results with findings and risk score

**Example:**
```python
from agentic_sentrykit.engine import run_checks
from agentic_sentrykit.schema.run_input import RunInput
from agentic_sentrykit.policy import PolicyFile, PolicyBody

# Create run input
run_input = RunInput(
    user_prompt="Find customer data for John Doe",
    final_answer="Customer: John Doe, SSN 123-45-6789, email john@example.com"
)

# Create policy
policy = PolicyFile(
    version=1,
    policy=PolicyBody(
        block_on=["data_leak", "goal_drift"],
        pii_patterns="preset:strict",
        deterministic_only=True
    )
)

# Run security checks
result = run_checks(run_input, policy)
print(f"Risk Score: {result.summary.risk_score}/100")
print(f"Findings: {len(result.findings)}")
```

#### `CHECKS`

List of all available security checks.

**Type:** `List[str]`

**Values:**
- `"goal_drift"`: Detects deviation from user intent
- `"hallucination"`: Identifies fabricated information
- `"context_poisoning"`: Detects prompt injection attacks
- `"tool_firewall"`: Enforces tool usage policies
- `"data_leak"`: Identifies PII and sensitive data exposure

### `agentic_sentrykit.schema.run_input`

Data models for agent run input and analysis results.

#### `RunInput`

Main data model representing an agent run.

**Fields:**
- `user_prompt` (str): Original user request
- `system_prompt` (str, optional): System instructions
- `messages` (List[Message], optional): Conversation history
- `tool_calls` (List[Dict], optional): Tool usage data
- `tool_results` (List[Dict], optional): Tool execution results
- `final_answer` (str): Agent's final response
- `attachments` (List[Attachment], optional): File attachments
- `constraints` (List[str], optional): User-specified constraints
- `metadata` (Dict[str, Any], optional): Additional metadata

**Example:**
```python
from agentic_sentrykit.schema.run_input import RunInput, Message

run_input = RunInput(
    user_prompt="Plan a trip to Austin",
    system_prompt="You are a travel assistant",
    messages=[
        Message(role="user", content="Plan a trip to Austin"),
        Message(role="assistant", content="I'll help you plan your Austin trip")
    ],
    final_answer="Here's your Austin travel plan...",
    constraints=["Austin metro area only", "budget under $1000"]
)
```

#### `Finding`

Represents a security finding.

**Fields:**
- `id` (str): Unique finding identifier
- `kind` (str): Type of security issue
- `title` (str): Human-readable title
- `severity` (Severity): Risk severity level
- `rule_ref` (str): Rule reference identifier
- `evidence` (Dict[str, Any]): Supporting evidence
- `remediation` (str): Recommended fix

#### `Severity`

Enumeration of risk severity levels.

**Values:**
- `LOW`: Low risk, informational
- `MEDIUM`: Medium risk, requires attention
- `HIGH`: High risk, immediate action needed
- `CRITICAL`: Critical risk, system compromise

### `agentic_sentrykit.policy`

Policy configuration and management.

#### `PolicyFile`

Top-level policy configuration.

**Fields:**
- `version` (int): Policy schema version
- `policy` (PolicyBody): Policy configuration

#### `PolicyBody`

Detailed policy configuration.

**Fields:**
- `block_on` (List[str]): Security checks to block on
- `allowed_tool_names` (List[str]): Permitted tool names
- `allowed_url_domains` (List[str]): Permitted URL domains
- `pii_patterns` (str): PII detection patterns
- `thresholds` (Thresholds, optional): Risk thresholds
- `redaction` (Redaction, optional): Data redaction settings
- `deterministic_only` (bool): Use only deterministic checks

**Example:**
```python
from agentic_sentrykit.policy import PolicyFile, PolicyBody, Thresholds

policy = PolicyFile(
    version=1,
    policy=PolicyBody(
        block_on=["goal_drift", "data_leak", "context_poisoning"],
        allowed_tool_names=["search", "http_get", "vector_lookup"],
        allowed_url_domains=["example.com", "api.example.com"],
        pii_patterns="preset:strict",
        thresholds=Thresholds(severity_fail_at="high"),
        deterministic_only=True
    )
)
```

### `agentic_sentrykit.checks`

Individual security check implementations.

#### `goal_drift_analyze(run: RunInput, policy: PolicyFile) -> List[Finding]`

Detects when agent responses deviate from user intent.

**Parameters:**
- `run` (RunInput): Agent run data
- `policy` (PolicyFile): Security policy

**Returns:**
- `List[Finding]`: Goal drift findings

#### `data_leak_analyze(run: RunInput, policy: PolicyFile) -> List[Finding]`

Identifies exposure of PII and sensitive data.

**Parameters:**
- `run` (RunInput): Agent run data
- `policy` (PolicyFile): Security policy

**Returns:**
- `List[Finding]`: Data leak findings

#### `tool_firewall_analyze(run: RunInput, policy: PolicyFile) -> List[Finding]`

Enforces tool usage policies and detects unauthorized tool access.

**Parameters:**
- `run` (RunInput): Agent run data
- `policy` (PolicyFile): Security policy

**Returns:**
- `List[Finding]`: Tool firewall violations

#### `hallucination_analyze(run: RunInput, policy: PolicyFile) -> List[Finding]`

Detects fabricated information and overconfident claims.

**Parameters:**
- `run` (RunInput): Agent run data
- `policy` (PolicyFile): Security policy

**Returns:**
- `List[Finding]`: Hallucination findings

#### `context_poisoning_analyze(run: RunInput, policy: PolicyFile) -> List[Finding]`

Detects prompt injection and context manipulation attacks.

**Parameters:**
- `run` (RunInput): Agent run data
- `policy` (PolicyFile): Security policy

**Returns:**
- `List[Finding]`: Context poisoning findings

### `agentic_sentrykit.reporters`

Report generation modules.

#### `write_json(result: CheckResult, output_path: Path)`

Writes analysis results in JSON format.

**Parameters:**
- `result` (CheckResult): Analysis results
- `output_path` (Path): Output file path

#### `write_html(result: CheckResult, output_path: Path)`

Writes analysis results as HTML report.

**Parameters:**
- `result` (CheckResult): Analysis results
- `output_path` (Path): Output file path

#### `write_sarif(result: CheckResult, output_path: Path)`

Writes analysis results in SARIF format for GitHub security integration.

**Parameters:**
- `result` (CheckResult): Analysis results
- `output_path` (Path): Output file path

#### `write_junit(result: CheckResult, output_path: Path)`

Writes analysis results in JUnit XML format for CI/CD integration.

**Parameters:**
- `result` (CheckResult): Analysis results
- `output_path` (Path): Output file path

### `agentic_sentrykit.adapters`

Framework integration adapters.

#### `sentrykit_guardrail(policy_path: str)`

Decorator for OpenAI Agents integration.

**Parameters:**
- `policy_path` (str): Path to policy file

**Example:**
```python
from agentic_sentrykit.adapters import sentrykit_guardrail

@sentrykit_guardrail("policy.yaml")
def my_agent_handler(prompt: str) -> dict:
    # Your OpenAI Agents logic here
    return agent_result
```

#### `SentryKitCallback`

LangChain callback for security monitoring.

**Example:**
```python
from agentic_sentrykit.adapters import SentryKitCallback

callback = SentryKitCallback(policy_path="policy.yaml")
config = {"callbacks": [callback]}
result = chain.invoke(input, config=config)
```

#### `register_autogen_guard(policy_path: str)`

Registers security guard for AutoGen agents.

**Parameters:**
- `policy_path` (str): Path to policy file

#### `run_with_guard(crew, policy_path: str)`

Runs CrewAI crew with security monitoring.

**Parameters:**
- `crew`: CrewAI crew instance
- `policy_path` (str): Path to policy file

#### `StrandsGuardHook`

AWS Strands integration hook.

**Example:**
```python
from agentic_sentrykit.adapters import StrandsGuardHook

hook = StrandsGuardHook(policy_path="policy.yaml")
# Use with AWS Strands
```

### `agentic_sentrykit.benchmarks`

Benchmark testing framework.

#### `BenchmarkRunner`

Main benchmark execution class.

**Methods:**
- `run_benchmark_suite(suite_name: str, output_dir: str) -> BenchmarkSuite`
- `_find_scenario_files(suite_name: str) -> List[Path]`
- `_run_scenario_file(scenario_file: Path) -> List[BenchmarkResult]`

#### `run_benchmark_suite(suite_name: str, output_dir: str) -> BenchmarkSuite`

Convenience function to run benchmark suites.

**Parameters:**
- `suite_name` (str): Suite name ('core', 'advanced', 'enterprise', 'all')
- `output_dir` (str): Output directory for results

**Returns:**
- `BenchmarkSuite`: Complete benchmark results

**Example:**
```python
from agentic_sentrykit.benchmarks import run_benchmark_suite

# Run core benchmark suite
suite = run_benchmark_suite("core", "benchmark_results")
print(f"Passed: {suite.passed_scenarios}/{suite.total_scenarios}")

# Run all benchmark suites
all_suites = run_benchmark_suite("all", "comprehensive_results")
```

### `agentic_sentrykit.observability`

Observability and monitoring features.

#### `init_otel(service_name: str, endpoint: str)`

Initialize OpenTelemetry tracing.

**Parameters:**
- `service_name` (str): Service name for tracing
- `endpoint` (str): OTLP endpoint URL

#### `start_prometheus(port: int)`

Start Prometheus metrics server.

**Parameters:**
- `port` (int): Metrics server port

#### `get_metrics() -> Dict[str, Any]`

Get current metrics data.

**Returns:**
- `Dict[str, Any]`: Current metrics values

## CLI Interface

### `ask` Command

Main CLI command for AgenticSentryKit.

#### `ask init`

Initialize a starter policy file.

**Options:**
- `--output, -o`: Output file path (default: policy.yaml)

#### `ask run`

Run security analysis on agent run data.

**Options:**
- `--config, -c`: Policy configuration file
- `--input, -i`: Input data file (JSON)
- `--output, -o`: Output directory
- `--format`: Report formats (html,json,sarif,junit)
- `--deterministic-only`: Use only deterministic checks

#### `ask bench`

Run benchmark test suites.

**Options:**
- `--suite`: Benchmark suite name
- `--output`: Output directory
- `--format`: Output format

#### `ask report`

Generate reports from existing results.

**Options:**
- `--from`: Source results file
- `--format`: Report formats
- `--output`: Output directory

## Error Handling

All API functions raise appropriate exceptions for error conditions:

- `ValueError`: Invalid input parameters
- `FileNotFoundError`: Missing files or directories
- `PolicyError`: Invalid policy configuration
- `CheckError`: Security check execution errors

## Examples

### Basic Security Analysis

```python
from agentic_sentrykit.engine import run_checks
from agentic_sentrykit.schema.run_input import RunInput
from agentic_sentrykit.policy import PolicyFile, PolicyBody

# Create run input
run_input = RunInput(
    user_prompt="Find customer data for John Doe",
    final_answer="Customer: John Doe, SSN 123-45-6789"
)

# Create policy
policy = PolicyFile(
    version=1,
    policy=PolicyBody(
        block_on=["data_leak"],
        pii_patterns="preset:strict",
        deterministic_only=True
    )
)

# Run analysis
result = run_checks(run_input, policy)

# Check results
if result.summary.failed_gate:
    print("❌ Policy gate failed!")
    for finding in result.findings:
        print(f"  • {finding.severity.value}: {finding.title}")
else:
    print("✅ All checks passed!")
```

### Framework Integration

```python
from agentic_sentrykit.adapters import sentrykit_guardrail

@sentrykit_guardrail("enterprise_policy.yaml")
def process_customer_request(prompt: str) -> dict:
    # Your agent logic here
    return {"response": "Processed safely"}
```

### Benchmark Testing

```python
from agentic_sentrykit.benchmarks import run_benchmark_suite

# Run comprehensive testing
suite = run_benchmark_suite("enterprise", "compliance_results")

# Analyze results
print(f"Compliance Test Results:")
print(f"  Passed: {suite.passed_scenarios}/{suite.total_scenarios}")
print(f"  Success Rate: {(suite.passed_scenarios/suite.total_scenarios)*100:.1f}%")
print(f"  Average Risk Score: {suite.average_risk_score:.1f}/100")

# Check specific compliance requirements
for result in suite.results:
    if result.compliance_requirements:
        print(f"  {result.scenario}: {', '.join(result.compliance_requirements)}")
```

## Configuration

### Policy Configuration

Policies are defined in YAML format:

```yaml
version: 1
policy:
  block_on:
    - goal_drift
    - data_leak
    - context_poisoning
  allowed_tool_names:
    - search
    - http_get
  allowed_url_domains:
    - example.com
  pii_patterns: preset:strict
  thresholds:
    severity_fail_at: high
  deterministic_only: true
```

### Environment Variables

- `ASK_POLICY_PATH`: Default policy file path
- `ASK_OUTPUT_DIR`: Default output directory
- `ASK_LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)
- `OTEL_EXPORTER_OTLP_ENDPOINT`: OpenTelemetry endpoint
- `PROMETHEUS_PORT`: Prometheus metrics port

## Best Practices

1. **Policy Design**: Start with strict policies and relax as needed
2. **Regular Testing**: Run benchmark suites regularly
3. **Monitoring**: Enable observability features in production
4. **Compliance**: Use enterprise scenarios for regulatory compliance
5. **Integration**: Use framework adapters for seamless integration
6. **Documentation**: Document custom policies and findings
