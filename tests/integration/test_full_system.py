#!/usr/bin/env python3
"""
Test ADK Agents - Phase 4
Comprehensive testing of Scout, Ace, Historian, and Root agents

Tests:
1. Individual specialist agents
2. Root agent routing
3. Sequential tool calling (multi-agent coordination)
4. Session management
5. Memory persistence
"""

import asyncio
import os   
import sys
print(sys.path)
from pathlib import Path
from baseball_analyst.context import create_runner, run_query, run_conversation

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Replace the `GOOGLE_CLOUD_PROJECT_ID` and `GOOGLE_CLOUD_LOCATION` values
# with appropriate values for your project.
os.environ["GOOGLE_CLOUD_PROJECT"]="agentic-project-479011"
os.environ["GOOGLE_CLOUD_LOCATION"]="global"
os.environ["GOOGLE_GENAI_USE_VERTEXAI"]="True"
# Configuration
APP_NAME = "BaseballAnalyst"
USER_ID = "test_user"


async def test_simple_batting_query():
    """Test 1: Simple batting query → Should route to Scout"""
    query = "What were Babe Ruth's batting statistics in 1927?"
    print("\n" + "="*70)
    print("TEST 1: Simple Batting Query (Scout)")
    print(f"\nQuery: {query}")
    print("="*70)

    runner = create_runner(APP_NAME, enable_memory=False)
    response = await run_query(runner, query, USER_ID, "test-session")
    
    print("\n" + "="*70)
    print("TEST 1: Simple Batting Query (Scout)")
    print(f"\nQuery: {query}")
    print("="*70)    
    print(f"Response:\n\n{response}")
    print("="*70)
    print("\n✓ Test 1 Complete")


async def test_simple_pitching_query():
    """Test 2: Simple pitching query → Should route to Ace"""
    query = "What were Sandy Koufax's pitching statistics in 1965?"
    print("\n" + "="*70)
    print("TEST 2: Simple Pitching Query (Ace)")
    print(f"\nQuery: {query}")
    print("="*70)

    runner = create_runner(APP_NAME, enable_memory=False)
    response = await run_query(runner, query, USER_ID, "test2-session")
    
    print("\n" + "="*70)
    print("TEST 2: Simple Pitching Query (Ace)")
    print(f"\nQuery: {query}")
    print("="*70)
    print(f"Response:\n\n{response}")
    print("="*70)
    print("\n✓ Test 2 Complete")


async def test_era_comparison_query():
    """Test 3: Era comparison → Should route to Historian"""
    query = "Compare Babe Ruth's 1927 season with Barry Bonds' 2001 season"
    print("\n" + "="*70)
    print("TEST 3: Era Comparison Query (Historian)")
    print(f"\nQuery: {query}")
    print("="*70)

    runner = create_runner(APP_NAME, enable_memory=False)
    response = await run_query(runner, query, USER_ID, "test3-session")

    print("\n" + "="*70)
    print("TEST 3: Era Comparison Query (Historian)")
    print(f"\n Query: {query}")
    print("="*70)
    print(f"\nResponse:\n{response}")
    print("="*70)
    print("\n✓ Test 3 Complete")


async def test_team_analysis():
    """Test 4: Team analysis → Should call Scout → Ace → Historian sequentially"""
    query = "Analyze the 1927 New York Yankees"
    print("\n" + "="*70)
    print("TEST 4: Team Analysis (Multi-Agent Sequential)")
    print(f"Query: {query}")
    print("="*70)

    runner = create_runner(APP_NAME, enable_memory=False)
    response = await run_query(runner, query, USER_ID, "test4-session")

    print("\n" + "="*70)
    print("TEST 4: Team Analysis (Multi-Agent Sequential)")
    print(f"\n Query: {query}")
    print("="*70)
    print(f"Response:\n\n{response}")
    print("="*70)
    print("\n✓ Test 4 Complete")


async def test_conversation_with_memory():
    """Test 5: Multi-turn conversation with memory"""
    queries = [
        "What were Babe Ruth's 1927 home run totals?",
        "How does that compare to the league average that year?",  # Should remember Ruth from previous turn
        "What era was that?"  # Should remember we're talking about 1927
    ]
    print("\n" + "="*70)
    print("TEST 5: Conversation with Memory")
    for q in queries:
        print(f"\n Query: {q}")
    print("="*70)

    runner = create_runner(APP_NAME, enable_memory=True, enable_auto_save=True)


    print("\nRunning multi-turn conversation...")
    responses = await run_conversation(runner, queries, USER_ID, "test5-session")
    print("\n" + "="*70)
    print("TEST 5: Conversation with Memory")
    for query, response in zip(queries, responses):
        print("="*70)
        print(f"\n Query: {query}")
        print("="*70)
        print(f"\nResponse:\n{response}")
        print("="*70)

    print("\n✓ Test 5 Complete")
    print(f"Total turns: {len(responses)}")


async def test_memory_across_sessions():
    """Test 6: Memory persistence across different sessions"""
    print("\n" + "="*70)
    print("TEST 6: Memory Across Sessions")
    print("="*70)

    # Session 1: Tell the system about a preference
    query1 = "I'm interested in the Dead Ball Era (1900-1919)"
    print("="*70)
    print("\n--- Session 1: Setting preference ---")
    print(f"Query: {query1}")
    print("="*70)
    runner = create_runner(APP_NAME, enable_memory=True, enable_auto_save=True)

    response1 = await run_query(runner, query1, USER_ID, "test6-session-1")
    print(f"Response: {response1}")

    # Session 2: Ask a question - system should remember preference
    query2 = "Tell me about a great pitcher from my era of interest"
    print("="*70)
    print("\n--- Session 2: Using memory ---")
    print(f"Query: {query2}")
    print("="*70)
    response2 = await run_query(runner, query2, USER_ID, "test6-session-2")
    print(f"Response: {response2}")

    print("\n✓ Test 6 Complete")


async def test_current_player_search():
    """Test 7: Current player info → Should use Google Search"""
    query = "Is Mike Trout still playing for the Angels?"
    print("\n" + "="*70)
    print("TEST 7: Current Player Info (Google Search)")
    print(f"\nQuery: {query}")
    print("="*70)

    runner = create_runner(APP_NAME, enable_memory=False)


    response = await run_query(runner, query, USER_ID, "test7-session")
    print(f"\nResponse:\n{response}")

    print("\n✓ Test 7 Complete")


async def test_direct_query(query: str):
    """Test 8: conversational chat with direct input query"""
    
    print("\n" + "="*70)
    print("TEST 8: Direct input query")
    print(f"\nQuery: {query}")
    print("="*70)

    runner = create_runner(APP_NAME, enable_memory=True)
    response = await run_query(runner, query, USER_ID, "test-session")

    # print(f"\nResponse:\n{response}")

    print("\n✓ Test 8 Complete")

async def run_all_tests():
    """Run all tests sequentially"""
    print("\n" + "="*70)
    print("BASEBALL ANALYST ADK AGENTS - COMPREHENSIVE TEST SUITE")
    print("="*70)
    
    tests = [
        ("Simple Batting Query", test_simple_batting_query),
        ("Simple Pitching Query", test_simple_pitching_query),
        ("Era Comparison", test_era_comparison_query),
        ("Team Analysis (Sequential)", test_team_analysis),
        ("Conversation with Memory", test_conversation_with_memory),
        ("Memory Across Sessions", test_memory_across_sessions),
        ("Current Player Search", test_current_player_search)
    ]
    
    passed = 0
    failed = 0
    
    for name, test_func in tests:
        try:
            await test_func()
            passed += 1
        except Exception as e:
            print(f"\n✗ Test Failed: {name}")
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()
            failed += 1
    
    # Summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    print(f"Total Tests: {len(tests)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print("="*70)
    
    if failed == 0:
        print("\n🎉 ALL TESTS PASSED!")
    else:
        print(f"\n⚠️  {failed} test(s) failed. Please review errors above.")


async def run_quick_test():
    """Quick test - just verify system is working"""
    print("\n" + "="*70)
    print("QUICK TEST - Verify System Working")
    print("="*70)

    runner = create_runner(APP_NAME, enable_memory=False)

    query = "What were Babe Ruth's home run totals in 1927?"
    print(f"\nQuery: {query}")

    response = await run_query(runner, query, USER_ID, "quick-test")
    print(f"\nResponse:\n{response}")

    print("\n✓ Quick Test Complete - System is working!")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Test ADK Baseball Analyst Agents")
    parser.add_argument("--quick", action="store_true", help="Run quick test only")
    parser.add_argument("--test", type=int, help="Run specific test number (1-7)")
    parser.add_argument("--chat", action='store_true', help="Run interactive chat mode")
    
    args = parser.parse_args()
    print(os.path)
    if args.quick:
        asyncio.run(run_quick_test())
    elif args.test:
        test_map = {
            1: test_simple_batting_query,
            2: test_simple_pitching_query,
            3: test_era_comparison_query,
            4: test_team_analysis,
            5: test_conversation_with_memory,
            6: test_memory_across_sessions,
            7: test_current_player_search
        }
        if args.test in test_map:
            asyncio.run(test_map[args.test]())
        else:
            print(f"Invalid test number: {args.test}. Choose 1-7.")
    elif args.chat:
            print(f"\nRunning direct query:")
            input_query = ""
            while True:
                input_query = input("Enter your baseball query (exit/quit to STOP): ")
                if not input_query.lower() in ["exit", "quit", "end", "stop"]:
                    asyncio.run(test_direct_query(input_query))
                else:
                    break
    else:
        asyncio.run(run_all_tests())
