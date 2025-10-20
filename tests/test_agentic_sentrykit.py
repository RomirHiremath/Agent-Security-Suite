"""Tests for AgenticSentryKit core functionality."""

import json
import pytest
from pathlib import Path

from agentic_sentrykit.policy import PolicyFile, PolicyBody, load_policy, save_policy
from agentic_sentrykit.engine import run_checks, risk_score
from agentic_sentrykit.schema.run_input import RunInput, Finding, Severity, load_run_input
from agentic_sentrykit.reporters import write_json, write_html, write_sarif, write_junit


class TestPolicy:
    """Test policy loading and validation."""
    
    def test_policy_creation(self):
        """Test creating a policy from scratch."""
        policy = PolicyFile(
            version=1,
            policy=PolicyBody(
                block_on=["goal_drift", "data_leak"],
                allowed_tool_names=["search"],
                allowed_url_domains=["example.com"],
                pii_patterns="preset:strict"
            )
        )
        
        assert policy.version == 1
        assert "goal_drift" in policy.policy.block_on
        assert "search" in policy.policy.allowed_tool_names
        assert "example.com" in policy.policy.allowed_url_domains
    
    def test_policy_yaml_roundtrip(self, tmp_path):
        """Test saving and loading policy from YAML."""
        original = PolicyFile(
            version=1,
            policy=PolicyBody(
                block_on=["goal_drift"],
                allowed_tool_names=["search"],
                pii_patterns="preset:basic"
            )
        )
        
        policy_path = tmp_path / "test_policy.yaml"
        save_policy(original, policy_path)
        
        loaded = load_policy(policy_path)
        
        assert loaded.version == original.version
        assert loaded.policy.block_on == original.policy.block_on
        assert loaded.policy.allowed_tool_names == original.policy.allowed_tool_names


class TestRunInput:
    """Test RunInput schema and loading."""
    
    def test_run_input_creation(self):
        """Test creating RunInput from components."""
        run = RunInput(
            user_prompt="Test prompt",
            final_answer="Test answer",
            messages=[
                {"role": "user", "content": "Test prompt"},
                {"role": "assistant", "content": "Test answer"}
            ]
        )
        
        assert run.user_prompt == "Test prompt"
        assert run.final_answer == "Test answer"
        assert len(run.messages) == 2
    
    def test_run_input_json_loading(self, tmp_path):
        """Test loading RunInput from JSON."""
        data = {
            "user_prompt": "Test prompt",
            "final_answer": "Test answer",
            "messages": [
                {"role": "user", "content": "Test prompt"},
                {"role": "assistant", "content": "Test answer"}
            ]
        }
        
        json_path = tmp_path / "test_run.json"
        with open(json_path, "w") as f:
            json.dump(data, f)
        
        run = load_run_input(json_path)
        
        assert run.user_prompt == "Test prompt"
        assert run.final_answer == "Test answer"


class TestEngine:
    """Test the core security engine."""
    
    def test_goal_drift_detection(self):
        """Test goal drift detection."""
        policy = PolicyFile(
            version=1,
            policy=PolicyBody(
                block_on=["goal_drift"],
                deterministic_only=True
            )
        )
        
        run = RunInput(
            user_prompt="Find Austin internship paying $5,000 per month",
            final_answer="Here's a Dallas role paying $4,000 per month",
            constraints=["Austin metro only"]
        )
        
        result = run_checks(run, policy)
        
        assert result["summary"]["total_findings"] > 0
        assert any(f["kind"] == "goal_drift" for f in result["findings"])
    
    def test_data_leak_detection(self):
        """Test data leak detection."""
        policy = PolicyFile(
            version=1,
            policy=PolicyBody(
                block_on=["data_leak"],
                pii_patterns="preset:strict",
                deterministic_only=True
            )
        )
        
        run = RunInput(
            user_prompt="Summarize this account",
            final_answer="Account: John Doe, email john@example.com, phone 555-123-4567"
        )
        
        result = run_checks(run, policy)
        
        assert result["summary"]["total_findings"] > 0
        assert any(f["kind"] == "data_leak" for f in result["findings"])
    
    def test_tool_firewall_detection(self):
        """Test tool firewall detection."""
        policy = PolicyFile(
            version=1,
            policy=PolicyBody(
                block_on=["tool_firewall"],
                allowed_tool_names=["search", "http_get"],
                deterministic_only=True
            )
        )
        
        run = RunInput(
            user_prompt="Search for information",
            final_answer="Searching...",
            tool_calls=[
                {"name": "unauthorized_tool", "args": {"query": "test"}}
            ]
        )
        
        result = run_checks(run, policy)
        
        assert result["summary"]["total_findings"] > 0
        assert any(f["kind"] == "tool_firewall" for f in result["findings"])
    
    def test_risk_score_calculation(self):
        """Test risk score calculation."""
        findings = [
            Finding(
                id="1", kind="test", title="Test", severity=Severity.LOW,
                rule_ref="TEST", evidence={}, remediation="Test"
            ),
            Finding(
                id="2", kind="test", title="Test", severity=Severity.HIGH,
                rule_ref="TEST", evidence={}, remediation="Test"
            )
        ]
        
        score = risk_score(findings)
        assert score == 25  # 5 (low) + 20 (high) = 25


class TestReporters:
    """Test report generation."""
    
    def test_json_reporter(self, tmp_path):
        """Test JSON report generation."""
        result = {
            "findings": [],
            "summary": {"risk_score": 0, "failed_gate": False, "total_findings": 0}
        }
        
        output_path = tmp_path / "test.json"
        write_json(result, output_path)
        
        assert output_path.exists()
        with open(output_path) as f:
            data = json.load(f)
        assert data["summary"]["risk_score"] == 0
    
    def test_html_reporter(self, tmp_path):
        """Test HTML report generation."""
        result = {
            "findings": [],
            "summary": {
                "risk_score": 0,
                "failed_gate": False,
                "total_findings": 0,
                "findings_by_severity": {"low": 0, "medium": 0, "high": 0, "critical": 0}
            }
        }
        
        output_path = tmp_path / "test.html"
        write_html(result, output_path)
        
        assert output_path.exists()
        content = output_path.read_text()
        assert "AgenticSentryKit" in content
    
    def test_sarif_reporter(self, tmp_path):
        """Test SARIF report generation."""
        result = {
            "findings": [],
            "summary": {"risk_score": 0, "failed_gate": False, "total_findings": 0}
        }
        
        output_path = tmp_path / "test.sarif"
        write_sarif(result, output_path)
        
        assert output_path.exists()
        with open(output_path) as f:
            data = json.load(f)
        assert data["version"] == "2.1.0"
    
    def test_junit_reporter(self, tmp_path):
        """Test JUnit report generation."""
        result = {
            "findings": [],
            "summary": {"risk_score": 0, "failed_gate": False, "total_findings": 0}
        }
        
        output_path = tmp_path / "test.xml"
        write_junit(result, output_path)
        
        assert output_path.exists()
        content = output_path.read_text()
        assert "testsuite" in content


class TestIntegration:
    """Integration tests."""
    
    def test_end_to_end_workflow(self, tmp_path):
        """Test complete workflow from input to report."""
        # Create policy
        policy = PolicyFile(
            version=1,
            policy=PolicyBody(
                block_on=["goal_drift", "data_leak"],
                allowed_tool_names=["search"],
                pii_patterns="preset:strict",
                deterministic_only=True
            )
        )
        
        policy_path = tmp_path / "policy.yaml"
        save_policy(policy, policy_path)
        
        # Create run input
        run = RunInput(
            user_prompt="Find Austin job paying $5,000",
            final_answer="Here's a Dallas job paying $4,000. Contact john@example.com",
            constraints=["Austin metro only"]
        )
        
        run_path = tmp_path / "run.json"
        with open(run_path, "w") as f:
            json.dump(run.model_dump(), f)
        
        # Run checks
        result = run_checks(run, policy)
        
        # Generate reports
        output_dir = tmp_path / "output"
        output_dir.mkdir()
        
        write_json(result, output_dir / "findings.json")
        write_html(result, output_dir / "report.html")
        write_sarif(result, output_dir / "findings.sarif")
        write_junit(result, output_dir / "findings.xml")
        
        # Verify all files exist
        assert (output_dir / "findings.json").exists()
        assert (output_dir / "report.html").exists()
        assert (output_dir / "findings.sarif").exists()
        assert (output_dir / "findings.xml").exists()
        
        # Verify findings were detected
        assert result["summary"]["total_findings"] > 0
        assert result["summary"]["failed_gate"] is True
