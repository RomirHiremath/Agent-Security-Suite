# Quickstart Guide

Get started with AgenticSentryKit in minutes.

## Installation

```bash
pip install agentic-sentrykit
```

## Basic Usage

1. **Initialize a policy**:
```bash
ask init
```

2. **Run security analysis**:
```bash
ask run -c policy.yaml -i examples/run_sample.json -o out/ --format html
```

3. **View the report**:
Open `out/report.html` in your browser.

## CLI Commands

- `ask init` - Create starter policy file
- `ask run` - Run security checks on agent data
- `ask bench` - Run benchmark scenarios
- `ask report` - Generate reports from existing results

## Policy Configuration

Edit `policy.yaml` to customize security rules:

```yaml
version: 1
policy:
  block_on: [goal_drift, hallucination, context_poisoning, tool_firewall, data_leak]
  allowed_tool_names: [http_get, vector_lookup, search]
  allowed_url_domains: [example.com]
  pii_patterns: preset:strict
  thresholds:
    severity_fail_at: high
```

## Framework Integration

See the [Adapters Guide](adapters.md) for framework-specific integration examples.
