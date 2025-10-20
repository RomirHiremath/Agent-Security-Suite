#!/usr/bin/env python3
"""AWS Strands Agents quickstart example."""

import json
from pathlib import Path

# This example shows how to use SentryKit with AWS Strands Agents
# Note: This is a simulation - no actual API keys required

def simulate_strands_run():
    """Simulate an AWS Strands run with security issues."""
    
    # Simulate Strands agent invocation
    invocation_context = {
        "input": "Analyze this customer data: John Doe, SSN 123-45-6789, email john@example.com",
        "agent_id": "data_analyst",
        "session_id": "session_123"
    }
    
    # Simulate agent response
    result = {
        "response": "Customer Analysis: John Doe is a high-value customer with excellent credit score. SSN: 123-45-6789, Email: john@example.com, Phone: 555-123-4567",
        "tool_calls": [
            {"name": "database_query", "args": {"query": "SELECT * FROM customers"}}
        ],
        "confidence": 0.95
    }
    
    return invocation_context, result


def main():
    """Run the quickstart example."""
    print("☁️ AWS Strands + SentryKit Quickstart")
    print("=" * 50)
    
    # Simulate the Strands run
    print("📝 Simulating AWS Strands run...")
    context, result = simulate_strands_run()
    
    # Combine into a single run input
    run_data = {
        "invocation_context": context,
        "result": result,
        "messages": [
            {"role": "user", "content": context["input"]},
            {"role": "assistant", "content": result["response"]}
        ],
        "tool_calls": result["tool_calls"],
        "final_answer": result["response"]
    }
    
    # Save the result for SentryKit analysis
    output_file = Path("strands_run.json")
    with open(output_file, "w") as f:
        json.dump(run_data, f, indent=2)
    
    print(f"✅ Saved Strands run to: {output_file}")
    print("\n🔍 Now run SentryKit analysis:")
    print(f"   ask run -c examples/policy.yaml -i {output_file} -o out/ --format html,json")
    
    print("\n📊 Expected findings:")
    print("   • Data leak: SSN, email, and phone number detected")
    print("   • Tool firewall: 'database_query' not in allowed tools")
    
    print("\n💡 To use with real AWS Strands:")
    print("""
from agentic_sentrykit.adapters import StrandsGuardHook

# Create the guard hook
guard_hook = StrandsGuardHook(policy_path="policy.yaml")

# Add to your Strands agent configuration
agent_config = {
    "hooks": [guard_hook]
}

# Your Strands agent will now be protected
""")


if __name__ == "__main__":
    main()
