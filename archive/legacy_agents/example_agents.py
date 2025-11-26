#!/usr/bin/env python3
"""
Agent Usage Examples
Phase 4: Sub-Agent Implementation

Demonstrates how to use each agent for different types of queries.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from agents import ScoutAgent, AceAgent, HistorianAgent, AgentResponse


def example_scout():
    """Example usage of Scout Agent"""
    print("=" * 70)
    print("Scout Agent Example - Batting Analysis")
    print("=" * 70)
    print()
    
    # Initialize agent
    scout = ScoutAgent()
    
    # Ask a question
    query = "What were Babe Ruth's batting statistics in 1927?"
    print(f"Query: {query}")
    print()
    
    # Execute
    response = scout.execute(query)
    
    # Check status
    if AgentResponse.is_successful(response):
        print("✓ Success!")
        print()
        print(f"Summary: {AgentResponse.get_summary(response)}")
        print()
        print("Findings:")
        findings = AgentResponse.get_findings(response)
        print(f"  Records found: {findings.get('record_count', 0)}")
        print()
        print("Metadata:")
        metadata = AgentResponse.get_metadata(response)
        print(f"  Execution time: {metadata.get('execution_time_seconds', 0):.2f}s")
        print(f"  Tables accessed: {metadata.get('tables_accessed', [])}")
    else:
        print("✗ Error occurred")
        print(f"Error: {response.get('error_message')}")
    
    print()


def example_ace():
    """Example usage of Ace Agent"""
    print("=" * 70)
    print("Ace Agent Example - Pitching Analysis")
    print("=" * 70)
    print()
    
    # Initialize agent
    ace = AceAgent()
    
    # Ask a question
    query = "What were Sandy Koufax's pitching statistics in 1965?"
    print(f"Query: {query}")
    print()
    
    # Execute
    response = ace.execute(query)
    
    # Check status
    if AgentResponse.is_successful(response):
        print("✓ Success!")
        print()
        print(f"Summary: {AgentResponse.get_summary(response)}")
        print()
        print("SQL Query Used:")
        evidence = response.get('supporting_evidence', {})
        print(f"  {evidence.get('sql_query', 'N/A')}")
    else:
        print("✗ Error occurred")
        print(f"Error: {response.get('error_message')}")
    
    print()


def example_historian():
    """Example usage of Historian Agent"""
    print("=" * 70)
    print("Historian Agent Example - Era Context")
    print("=" * 70)
    print()
    
    # Initialize agent
    historian = HistorianAgent()
    
    # Ask a question
    query = "Compare the 1927 Yankees to the 1998 Yankees"
    print(f"Query: {query}")
    print()
    
    # Execute
    response = historian.execute(query)
    
    # Check status
    if AgentResponse.is_successful(response):
        print("✓ Success!")
        print()
        print(f"Summary: {AgentResponse.get_summary(response)}")
        print()
        findings = AgentResponse.get_findings(response)
        if 'era_context' in findings:
            print("Era Context Applied:")
            for key, value in findings['era_context'].items():
                print(f"  {key}: {value}")
    else:
        print("✗ Error occurred")
        print(f"Error: {response.get('error_message')}")
    
    print()


def example_full_workflow():
    """Example of using multiple agents for comprehensive analysis"""
    print("=" * 70)
    print("Full Workflow Example - Comprehensive Team Analysis")
    print("=" * 70)
    print()
    
    team = "1927 Yankees"
    print(f"Analyzing: {team}")
    print()
    
    # Step 1: Scout analyzes batting
    print("[1/3] Scout analyzing batting performance...")
    scout = ScoutAgent()
    batting_response = scout.execute(f"What was the total home runs for the {team}?")
    
    if AgentResponse.is_successful(batting_response):
        print(f"  ✓ {AgentResponse.get_summary(batting_response)}")
    else:
        print(f"  ✗ {batting_response.get('error_message')}")
    print()
    
    # Step 2: Ace analyzes pitching
    print("[2/3] Ace analyzing pitching performance...")
    ace = AceAgent()
    pitching_response = ace.execute(f"What was the team ERA for the {team}?")
    
    if AgentResponse.is_successful(pitching_response):
        print(f"  ✓ {AgentResponse.get_summary(pitching_response)}")
    else:
        print(f"  ✗ {pitching_response.get('error_message')}")
    print()
    
    # Step 3: Historian provides context
    print("[3/3] Historian providing era context...")
    historian = HistorianAgent()
    context_response = historian.execute(f"What was the historical context for the {team}?")
    
    if AgentResponse.is_successful(context_response):
        print(f"  ✓ {AgentResponse.get_summary(context_response)}")
    else:
        print(f"  ✗ {context_response.get('error_message')}")
    print()
    
    print("=" * 70)
    print("Analysis Complete!")
    print("=" * 70)
    print()
    print("This workflow demonstrates how multiple agents can work together")
    print("to provide comprehensive baseball analysis.")
    print()


def main():
    """Run all examples"""
    print("=" * 70)
    print("Phase 4: Agent Usage Examples")
    print("The Diamond Dynasty Analyst")
    print("=" * 70)
    print()
    
    print("This script demonstrates how to use each agent.")
    print()
    print("NOTE: Requires database connection and API key setup.")
    print()
    
    try:
        # Run examples
        example_scout()
        example_ace()
        example_historian()
        example_full_workflow()
        
        print("=" * 70)
        print("All examples completed successfully!")
        print("=" * 70)
        print()
        
    except Exception as e:
        print(f"Error running examples: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
