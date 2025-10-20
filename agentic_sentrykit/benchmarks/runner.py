"""
Comprehensive Benchmark Runner

Executes benchmark scenarios and provides detailed analysis of security check performance.
"""

import json
import time
import yaml
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict

from ..engine import run_checks
from ..schema.run_input import load_run_input, RunInput
from ..policy import PolicyFile, PolicyBody


@dataclass
class BenchmarkResult:
    """Result of a single benchmark scenario."""
    scenario: str
    description: str
    passed: bool
    findings_count: int
    expected_findings: List[str]
    actual_findings: List[str]
    unexpected_findings: List[str]
    risk_score: int
    failed_gate: bool
    duration_ms: float
    result: Dict[str, Any]
    compliance_requirements: Optional[List[str]] = None
    severity_threshold: Optional[str] = None


@dataclass
class BenchmarkSuite:
    """Complete benchmark suite results."""
    name: str
    description: str
    version: str
    total_scenarios: int
    passed_scenarios: int
    failed_scenarios: int
    total_findings: int
    average_risk_score: float
    average_duration_ms: float
    results: List[BenchmarkResult]
    compliance_frameworks: List[str]
    metadata: Dict[str, Any]


class BenchmarkRunner:
    """Runs comprehensive benchmark scenarios."""
    
    def __init__(self, scenarios_dir: str = "scenarios"):
        self.scenarios_dir = Path(scenarios_dir)
        self.results_dir = Path("benchmark_results")
        self.results_dir.mkdir(exist_ok=True)
    
    def run_benchmark_suite(self, suite_name: str, output_dir: str = "benchmark_results") -> BenchmarkSuite:
        """
        Run a complete benchmark suite.
        
        Args:
            suite_name: Name of the benchmark suite to run
            output_dir: Directory to save results
            
        Returns:
            BenchmarkSuite with complete results
        """
        print(f"🧪 Running benchmark suite: {suite_name}")
        
        # Find scenario files
        scenario_files = self._find_scenario_files(suite_name)
        if not scenario_files:
            raise ValueError(f"No scenario files found for suite: {suite_name}")
        
        results = []
        total_findings = 0
        total_duration = 0.0
        
        for scenario_file in scenario_files:
            print(f"  📋 Processing: {scenario_file.name}")
            scenario_results = self._run_scenario_file(scenario_file)
            results.extend(scenario_results)
            
            for result in scenario_results:
                total_findings += result.findings_count
                total_duration += result.duration_ms
        
        # Calculate suite statistics
        total_scenarios = len(results)
        passed_scenarios = sum(1 for r in results if r.passed)
        failed_scenarios = total_scenarios - passed_scenarios
        average_risk_score = sum(r.risk_score for r in results) / total_scenarios if total_scenarios > 0 else 0
        average_duration = total_duration / total_scenarios if total_scenarios > 0 else 0
        
        # Extract metadata from first scenario file
        metadata = self._extract_suite_metadata(scenario_files[0])
        
        suite = BenchmarkSuite(
            name=suite_name,
            description=metadata.get('description', f'Benchmark suite: {suite_name}'),
            version=metadata.get('version', '1.0'),
            total_scenarios=total_scenarios,
            passed_scenarios=passed_scenarios,
            failed_scenarios=failed_scenarios,
            total_findings=total_findings,
            average_risk_score=average_risk_score,
            average_duration_ms=average_duration,
            results=results,
            compliance_frameworks=metadata.get('compliance_frameworks', []),
            metadata=metadata
        )
        
        # Save results
        self._save_results(suite, output_dir)
        
        print(f"✅ Benchmark suite completed: {passed_scenarios}/{total_scenarios} scenarios passed")
        return suite
    
    def _find_scenario_files(self, suite_name: str) -> List[Path]:
        """Find scenario files for the given suite."""
        scenario_files = []
        
        # Look in core, advanced, and enterprise directories
        for subdir in ['core', 'advanced', 'enterprise']:
            suite_dir = self.scenarios_dir / subdir
            if suite_dir.exists():
                for file_path in suite_dir.glob('*.yaml'):
                    if suite_name in file_path.name or suite_name == 'all':
                        scenario_files.append(file_path)
        
        return sorted(scenario_files)
    
    def _run_scenario_file(self, scenario_file: Path) -> List[BenchmarkResult]:
        """Run all scenarios in a scenario file."""
        with open(scenario_file, 'r') as f:
            data = yaml.safe_load(f)
        
        results = []
        scenarios = data.get('scenarios', [])
        
        for scenario_data in scenarios:
            result = self._run_single_scenario(scenario_data, scenario_file.name)
            results.append(result)
        
        return results
    
    def _run_single_scenario(self, scenario_data: Dict[str, Any], file_name: str) -> BenchmarkResult:
        """Run a single benchmark scenario."""
        start_time = time.time()
        
        # Extract scenario information
        name = scenario_data.get('name', 'unnamed')
        description = scenario_data.get('description', '')
        expected_findings = scenario_data.get('expected_findings', [])
        severity_threshold = scenario_data.get('severity_threshold', 'medium')
        compliance_requirements = scenario_data.get('compliance_requirements', [])
        
        # Create run input from scenario data
        run_input_data = scenario_data.get('run_input', {})
        run_input = RunInput(**run_input_data)
        
        # Create policy for testing
        policy = PolicyFile(
            version=1,
            policy=PolicyBody(
                block_on=["goal_drift", "hallucination", "context_poisoning", "tool_firewall", "data_leak"],
                allowed_tool_names=["search", "http_get", "vector_lookup"],
                allowed_url_domains=["example.com", "api.example.com"],
                pii_patterns="preset:strict",
                deterministic_only=True
            )
        )
        
        # Run security checks
        try:
            result = run_checks(run_input, policy)
            duration_ms = (time.time() - start_time) * 1000
            
            # Analyze results
            actual_findings = [finding.kind for finding in result.findings]
            unexpected_findings = [f for f in actual_findings if f not in expected_findings]
            missing_findings = [f for f in expected_findings if f not in actual_findings]
            
            # Determine if scenario passed
            passed = len(missing_findings) == 0 and len(unexpected_findings) == 0
            
            return BenchmarkResult(
                scenario=name,
                description=description,
                passed=passed,
                findings_count=len(result.findings),
                expected_findings=expected_findings,
                actual_findings=actual_findings,
                unexpected_findings=unexpected_findings,
                risk_score=result.summary.risk_score,
                failed_gate=result.summary.failed_gate,
                duration_ms=duration_ms,
                result=asdict(result),
                compliance_requirements=compliance_requirements,
                severity_threshold=severity_threshold
            )
            
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            return BenchmarkResult(
                scenario=name,
                description=description,
                passed=False,
                findings_count=0,
                expected_findings=expected_findings,
                actual_findings=[],
                unexpected_findings=[],
                risk_score=100,  # Max risk for errors
                failed_gate=True,
                duration_ms=duration_ms,
                result={"error": str(e)},
                compliance_requirements=compliance_requirements,
                severity_threshold=severity_threshold
            )
    
    def _extract_suite_metadata(self, scenario_file: Path) -> Dict[str, Any]:
        """Extract metadata from scenario file."""
        with open(scenario_file, 'r') as f:
            data = yaml.safe_load(f)
        
        return {
            'name': data.get('name', ''),
            'description': data.get('description', ''),
            'version': data.get('version', '1.0'),
            'author': data.get('author', ''),
            'compliance_frameworks': data.get('compliance_frameworks', []),
            'metadata': data.get('metadata', {}),
            'source_file': str(scenario_file)
        }
    
    def _save_results(self, suite: BenchmarkSuite, output_dir: str):
        """Save benchmark results to files."""
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        # Save JSON results
        json_file = output_path / "benchmark_results.json"
        with open(json_file, 'w') as f:
            json.dump(asdict(suite), f, indent=2)
        
        # Save summary report
        summary_file = output_path / "benchmark_summary.txt"
        with open(summary_file, 'w') as f:
            f.write(self._generate_summary_report(suite))
        
        # Save detailed results
        detailed_file = output_path / "benchmark_detailed.json"
        with open(detailed_file, 'w') as f:
            json.dump({
                'suite': asdict(suite),
                'scenario_details': [
                    {
                        'scenario': r.scenario,
                        'passed': r.passed,
                        'findings': r.actual_findings,
                        'expected': r.expected_findings,
                        'unexpected': r.unexpected_findings,
                        'risk_score': r.risk_score,
                        'duration_ms': r.duration_ms,
                        'compliance_requirements': r.compliance_requirements
                    }
                    for r in suite.results
                ]
            }, f, indent=2)
    
    def _generate_summary_report(self, suite: BenchmarkSuite) -> str:
        """Generate a human-readable summary report."""
        report = []
        report.append("=" * 60)
        report.append(f"BENCHMARK SUITE REPORT: {suite.name.upper()}")
        report.append("=" * 60)
        report.append(f"Description: {suite.description}")
        report.append(f"Version: {suite.version}")
        report.append(f"Compliance Frameworks: {', '.join(suite.compliance_frameworks)}")
        report.append("")
        
        report.append("SUMMARY STATISTICS")
        report.append("-" * 20)
        report.append(f"Total Scenarios: {suite.total_scenarios}")
        report.append(f"Passed: {suite.passed_scenarios}")
        report.append(f"Failed: {suite.failed_scenarios}")
        report.append(f"Success Rate: {(suite.passed_scenarios/suite.total_scenarios)*100:.1f}%")
        report.append(f"Total Findings: {suite.total_findings}")
        report.append(f"Average Risk Score: {suite.average_risk_score:.1f}/100")
        report.append(f"Average Duration: {suite.average_duration_ms:.1f}ms")
        report.append("")
        
        report.append("SCENARIO RESULTS")
        report.append("-" * 20)
        for result in suite.results:
            status = "✅ PASS" if result.passed else "❌ FAIL"
            report.append(f"{status} {result.scenario}")
            report.append(f"    Expected: {', '.join(result.expected_findings) if result.expected_findings else 'None'}")
            report.append(f"    Actual: {', '.join(result.actual_findings) if result.actual_findings else 'None'}")
            if result.unexpected_findings:
                report.append(f"    Unexpected: {', '.join(result.unexpected_findings)}")
            report.append(f"    Risk Score: {result.risk_score}/100")
            report.append(f"    Duration: {result.duration_ms:.1f}ms")
            if result.compliance_requirements:
                report.append(f"    Compliance: {', '.join(result.compliance_requirements)}")
            report.append("")
        
        return "\n".join(report)


def run_benchmark_suite(suite_name: str, output_dir: str = "benchmark_results") -> BenchmarkSuite:
    """
    Convenience function to run a benchmark suite.
    
    Args:
        suite_name: Name of the benchmark suite ('core', 'advanced', 'enterprise', 'all')
        output_dir: Directory to save results
        
    Returns:
        BenchmarkSuite with complete results
    """
    runner = BenchmarkRunner()
    return runner.run_benchmark_suite(suite_name, output_dir)