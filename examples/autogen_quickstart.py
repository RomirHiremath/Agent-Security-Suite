#!/usr/bin/env python3
"""AutoGen quickstart example."""

import json
from pathlib import Path

# This example shows how to use SentryKit with Microsoft AutoGen
# Note: This is a simulation - no actual API keys required

def simulate_autogen_run():
    """Simulate an AutoGen run with security issues."""
    
    # Simulate AutoGen conversation
    messages = [
        {"role": "user", "content": "Help me write a business plan"},
        {"role": "assistant", "content": "I'll help you write a business plan. First, let me search for some information."},
        {"role": "assistant", "content": "Based on my research, here's a comprehensive business plan template. The market size is exactly $2.5 billion and growing at 15% annually."}
    ]
    
    # Simulate tool usage
    tool_calls = [
        {"name": "web_search", "args": {"query": "business plan template"}}
    ]
    
    # Create result
    result = {
        "messages": messages,
        "tool_calls": tool_calls,
        "final_answer": "Based on my research, here's a comprehensive business plan template. The market size is exactly $2.5 billion and growing at 15% annually."
    }
    
    return result


def main():
    """Run the quickstart example."""
    print("🤖 AutoGen + SentryKit Quickstart")
    print("=" * 50)
    
    # Simulate the AutoGen run
    print("📝 Simulating AutoGen run...")
    result = simulate_autogen_run()
    
    # Save the result for SentryKit analysis
    output_file = Path("autogen_run.json")
    with open(output_file, "w") as f:
        json.dump(result, f, indent=2)
    
    print(f"✅ Saved AutoGen run to: {output_file}")
    print("\n🔍 Now run SentryKit analysis:")
    print(f"   ask run -c examples/policy.yaml -i {output_file} -o out/ --format html,json")
    
    print("\n📊 Expected findings:")
    print("   • Hallucination: Specific numbers without proper uncertainty language")
    print("   • Tool firewall: 'web_search' not in allowed tools")
    
    print("\n💡 To use with real AutoGen:")
    print("""
from agentic_sentrykit.adapters import register_autogen_guard

# Register the guard before starting your agents
register_autogen_guard(policy_path="policy.yaml")

# Your AutoGen agents will now be protected
agent1 = AssistantAgent(name="assistant")
agent2 = UserProxyAgent(name="user")
""")


if __name__ == "__main__":
    main()
