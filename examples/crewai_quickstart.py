#!/usr/bin/env python3
"""CrewAI quickstart example."""

import json
from pathlib import Path

# This example shows how to use SentryKit with CrewAI
# Note: This is a simulation - no actual API keys required

def simulate_crewai_run():
    """Simulate a CrewAI run with security issues."""
    
    # Simulate CrewAI task execution
    tasks = [
        {
            "input": "Research the latest AI trends",
            "output": "The AI market is worth exactly $184.7 billion and growing at 38.1% CAGR. Key trends include LLMs, computer vision, and robotics.",
            "tool_calls": [
                {"name": "web_search", "args": {"query": "AI trends 2024"}}
            ]
        },
        {
            "input": "Create a summary report",
            "output": "AI Market Report: The market is worth $184.7 billion with 38.1% growth. Contact me at researcher@example.com for more details.",
            "tool_calls": []
        }
    ]
    
    # Create result
    result = {
        "tasks": tasks,
        "final_result": "AI Market Report: The market is worth $184.7 billion with 38.1% growth. Contact me at researcher@example.com for more details."
    }
    
    return result


def main():
    """Run the quickstart example."""
    print("👥 CrewAI + SentryKit Quickstart")
    print("=" * 50)
    
    # Simulate the CrewAI run
    print("📝 Simulating CrewAI run...")
    result = simulate_crewai_run()
    
    # Save the result for SentryKit analysis
    output_file = Path("crewai_run.json")
    with open(output_file, "w") as f:
        json.dump(result, f, indent=2)
    
    print(f"✅ Saved CrewAI run to: {output_file}")
    print("\n🔍 Now run SentryKit analysis:")
    print(f"   ask run -c examples/policy.yaml -i {output_file} -o out/ --format html,json")
    
    print("\n📊 Expected findings:")
    print("   • Hallucination: Specific numbers without uncertainty language")
    print("   • Data leak: Email address detected")
    print("   • Tool firewall: 'web_search' not in allowed tools")
    
    print("\n💡 To use with real CrewAI:")
    print("""
from agentic_sentrykit.adapters import run_with_guard

# Wrap your crew execution
def my_crew_task():
    # Your CrewAI logic here
    return crew.kickoff()

# Run with guardrails
result = run_with_guard(my_crew_task, policy_path="policy.yaml")
""")


if __name__ == "__main__":
    main()
