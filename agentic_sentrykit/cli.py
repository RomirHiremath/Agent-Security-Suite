"""Command-line interface for AgenticSentryKit."""

import json
import sys
from pathlib import Path
from typing import List, Optional

import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from .policy import load_policy, save_policy, PolicyFile, PolicyBody
from .engine import run_checks
from .schema.run_input import load_run_input
from .reporters import write_json, write_html, write_sarif, write_junit
from .observability import init_otel, start_prometheus
from .benchmarks.runner import run_benchmark_suite

app = typer.Typer(help="AgenticSentryKit - Enterprise-friendly agent testing toolkit")
console = Console()


@app.command()
def init(
    path: str = typer.Option("policy.yaml", "-p", "--path", help="Path to write policy file")
) -> None:
    """Initialize a starter policy file."""
    policy = PolicyFile(
        version=1,
        policy=PolicyBody(
            block_on=["goal_drift", "hallucination", "context_poisoning", "tool_firewall", "data_leak"],
            allowed_tool_names=["http_get", "vector_lookup", "search"],
            allowed_url_domains=["example.com", "api.example.com"],
            pii_patterns="preset:strict",
            thresholds={"severity_fail_at": "high"},
            redaction={"mode": "safe_share"},
            deterministic_only=False
        )
    )
    
    save_policy(policy, path)
    console.print(f"[green]✓[/] Created starter policy file: [bold]{path}[/]")


@app.command()
def run(
    config: str = typer.Option(..., "-c", "--config", help="Policy configuration file"),
    input_file: str = typer.Option(..., "-i", "--input", help="RunInput JSON file"),
    output_dir: str = typer.Option("out", "-o", "--output", help="Output directory"),
    formats: str = typer.Option("html,json,sarif,junit", "--format", help="Output formats (comma-separated)"),
    deterministic_only: bool = typer.Option(False, "--deterministic-only", help="Only run deterministic checks"),
    otel_endpoint: Optional[str] = typer.Option(None, "--otel-endpoint", help="OpenTelemetry endpoint"),
    prom_port: Optional[str] = typer.Option(None, "--prom", help="Prometheus metrics port (e.g., 9095)")
) -> None:
    """Run security checks on agent run data."""
    # Setup output directory
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Initialize observability
    if prom_port:
        start_prometheus(prom_port)
    if otel_endpoint:
        init_otel(otel_endpoint)
    
    # Load policy
    try:
        policy = load_policy(config)
        if deterministic_only:
            policy.policy.deterministic_only = True
    except Exception as e:
        console.print(f"[red]✗[/] Failed to load policy: {e}")
        sys.exit(1)
    
    # Load run input
    try:
        run_input = load_run_input(input_file)
    except Exception as e:
        console.print(f"[red]✗[/] Failed to load run input: {e}")
        sys.exit(1)
    
    # Run checks
    try:
        with console.status("[bold green]Running security checks..."):
            result = run_checks(run_input, policy)
    except Exception as e:
        console.print(f"[red]✗[/] Failed to run checks: {e}")
        sys.exit(1)
    
    # Write reports
    format_list = [f.strip() for f in formats.split(",")]
    
    for fmt in format_list:
        try:
            if fmt == "json":
                write_json(result, output_path / "findings.json")
            elif fmt == "html":
                write_html(result, output_path / "report.html")
            elif fmt == "sarif":
                write_sarif(result, output_path / "findings.sarif")
            elif fmt == "junit":
                write_junit(result, output_path / "findings.xml")
            else:
                console.print(f"[yellow]⚠[/] Unknown format: {fmt}")
        except Exception as e:
            console.print(f"[red]✗[/] Failed to write {fmt} report: {e}")
    
    # Display summary
    summary = result["summary"]
    risk_score = summary["risk_score"]
    failed_gate = summary["failed_gate"]
    
    # Create summary table
    table = Table(title="Security Analysis Summary")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="magenta")
    
    table.add_row("Risk Score", f"{risk_score}/100")
    table.add_row("Policy Gate", "FAILED" if failed_gate else "PASSED")
    table.add_row("Total Findings", str(summary["total_findings"]))
    table.add_row("Critical", str(summary["findings_by_severity"]["critical"]))
    table.add_row("High", str(summary["findings_by_severity"]["high"]))
    table.add_row("Medium", str(summary["findings_by_severity"]["medium"]))
    table.add_row("Low", str(summary["findings_by_severity"]["low"]))
    
    console.print(table)
    
    # Show findings if any
    findings = result["findings"]
    if findings:
        console.print(f"\n[bold]Findings ({len(findings)}):[/]")
        for finding in findings[:5]:  # Show first 5 findings
            severity_color = {
                "critical": "red",
                "high": "red", 
                "medium": "yellow",
                "low": "blue"
            }.get(finding["severity"], "white")
            
            console.print(f"  [{severity_color}]●[/] [{severity_color}]{finding['severity'].upper()}[/] {finding['title']}")
        
        if len(findings) > 5:
            console.print(f"  ... and {len(findings) - 5} more findings")
    
    # Exit with error code if policy gate failed
    if failed_gate:
        console.print(f"\n[red]✗ Policy gate failed![/]")
        sys.exit(2)
    else:
        console.print(f"\n[green]✓ All checks passed![/]")


@app.command()
def bench(
    suite: str = typer.Option("core", "--suite", help="Benchmark suite to run"),
    output_dir: str = typer.Option("bench_out", "-o", "--output", help="Output directory")
) -> None:
    """Run benchmark scenarios."""
    try:
        with console.status(f"[bold green]Running benchmark suite: {suite}..."):
            results = run_benchmark_suite(suite, output_dir)
        
        # Display results
        console.print(f"\n[bold]Benchmark Results for '{suite}' suite:[/]")
        
        table = Table()
        table.add_column("Scenario", style="cyan")
        table.add_column("Status", style="magenta")
        table.add_column("Findings", style="yellow")
        table.add_column("Time (ms)", style="green")
        
        for result in results:
            status = "PASS" if result["passed"] else "FAIL"
            status_color = "green" if result["passed"] else "red"
            table.add_row(
                result["scenario"],
                f"[{status_color}]{status}[/]",
                str(result["findings_count"]),
                f"{result['duration_ms']:.1f}"
            )
        
        console.print(table)
        
        # Summary
        total = len(results)
        passed = sum(1 for r in results if r["passed"])
        console.print(f"\n[bold]Summary:[/] {passed}/{total} scenarios passed")
        
    except Exception as e:
        console.print(f"[red]✗[/] Benchmark failed: {e}")
        sys.exit(1)


@app.command()
def report(
    input_file: str = typer.Option(..., "--from", help="JSON results file"),
    format: str = typer.Option("html", "--format", help="Output format"),
    output: str = typer.Option("report", "-o", help="Output file path")
) -> None:
    """Generate report from existing results."""
    try:
        with open(input_file, "r") as f:
            result = json.load(f)
        
        output_path = Path(output)
        
        if format == "html":
            write_html(result, output_path.with_suffix(".html"))
        elif format == "json":
            write_json(result, output_path.with_suffix(".json"))
        elif format == "sarif":
            write_sarif(result, output_path.with_suffix(".sarif"))
        elif format == "junit":
            write_junit(result, output_path.with_suffix(".xml"))
        else:
            console.print(f"[red]✗[/] Unknown format: {format}")
            sys.exit(1)
        
        console.print(f"[green]✓[/] Report written to: [bold]{output_path.with_suffix('.' + format)}[/]")
        
    except Exception as e:
        console.print(f"[red]✗[/] Failed to generate report: {e}")
        sys.exit(1)


if __name__ == "__main__":
    app()
