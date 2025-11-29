#!/usr/bin/env python3
"""
Example Usage - ADK Baseball Analyst

Simple examples showing how to use the baseball analyst system.
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from baseball_analyst.context import create_runner, run_query


async def example_1_simple_query():
    """Example 1: Ask a simple baseball question"""
    print("\n" + "="*70)
    print("EXAMPLE 1: Simple Baseball Question")
    print("="*70)

    # Create runner
    runner = create_runner(app_name="BaseballAnalyst", enable_memory=False)

    # Ask question
    query = "What were Babe Ruth's batting statistics in 1927?"
    print(f"\nQuestion: {query}")

    response = await run_query(runner, query, user_id="user1", session_id="example1")
    print(f"\nAnswer:\n{response}")


async def example_2_comparison():
    """Example 2: Compare players across eras"""
    print("\n" + "="*70)
    print("EXAMPLE 2: Cross-Era Player Comparison")
    print("="*70)

    runner = create_runner(app_name="BaseballAnalyst", enable_memory=False)

    query = "Compare Babe Ruth's 1927 season with Barry Bonds' 2001 season"
    print(f"\nQuestion: {query}")

    response = await run_query(runner, query, user_id="user1", session_id="example2")
    print(f"\nAnswer:\n{response}")


async def example_3_team_analysis():
    """Example 3: Comprehensive team analysis"""
    print("\n" + "="*70)
    print("EXAMPLE 3: Team Analysis")
    print("="*70)

    runner = create_runner(app_name="BaseballAnalyst", enable_memory=False)

    query = "Analyze the 1927 New York Yankees. How good were they?"
    print(f"\nQuestion: {query}")

    response = await run_query(runner, query, user_id="user1", session_id="example3")
    print(f"\nAnswer:\n{response}")


async def example_4_conversation():
    """Example 4: Multi-turn conversation"""
    print("\n" + "="*70)
    print("EXAMPLE 4: Multi-Turn Conversation")
    print("="*70)

    runner = create_runner(app_name="BaseballAnalyst", enable_memory=True)

    # Turn 1
    query1 = "What were Babe Ruth's home run totals in 1927?"
    print(f"\n[Turn 1] User: {query1}")
    response1 = await run_query(runner, query1, user_id="user1", session_id="example4")
    print(f"Agent: {response1}")

    # Turn 2 - Reference previous turn
    query2 = "How does that compare to other players that year?"
    print(f"\n[Turn 2] User: {query2}")
    response2 = await run_query(runner, query2, user_id="user1", session_id="example4")
    print(f"Agent: {response2}")

    # Turn 3 - Continue conversation
    query3 = "What era was that?"
    print(f"\n[Turn 3] User: {query3}")
    response3 = await run_query(runner, query3, user_id="user1", session_id="example4")
    print(f"Agent: {response3}")


async def example_5_current_info():
    """Example 5: Get current player information"""
    print("\n" + "="*70)
    print("EXAMPLE 5: Current Player Information")
    print("="*70)

    runner = create_runner(app_name="BaseballAnalyst", enable_memory=False)

    query = "Is Shohei Ohtani still playing? What team is he on?"
    print(f"\nQuestion: {query}")

    response = await run_query(runner, query, user_id="user1", session_id="example5")
    print(f"\nAnswer:\n{response}")


async def run_all_examples():
    """Run all examples"""
    print("\n" + "="*70)
    print("BASEBALL ANALYST ADK - USAGE EXAMPLES")
    print("="*70)
    print("\nThese examples show how to use the Baseball Analyst system.")
    print("Each example demonstrates different capabilities.\n")
    
    examples = [
        ("Simple Query", example_1_simple_query),
        ("Cross-Era Comparison", example_2_comparison),
        ("Team Analysis", example_3_team_analysis),
        ("Multi-Turn Conversation", example_4_conversation),
        ("Current Player Info", example_5_current_info)
    ]
    
    for name, example_func in examples:
        try:
            await example_func()
            print("\n✓ Example complete\n")
        except Exception as e:
            print(f"\n✗ Example failed: {name}")
            print(f"Error: {e}\n")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Baseball Analyst Examples")
    parser.add_argument("--example", type=int, help="Run specific example (1-5)")
    
    args = parser.parse_args()
    
    if args.example:
        example_map = {
            1: example_1_simple_query,
            2: example_2_comparison,
            3: example_3_team_analysis,
            4: example_4_conversation,
            5: example_5_current_info
        }
        if args.example in example_map:
            asyncio.run(example_map[args.example]())
        else:
            print(f"Invalid example number: {args.example}. Choose 1-5.")
    else:
        asyncio.run(run_all_examples())
