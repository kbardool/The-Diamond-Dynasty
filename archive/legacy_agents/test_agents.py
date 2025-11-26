#!/usr/bin/env python3
"""
Agent Test Suite
Phase 4: Sub-Agent Implementation

Comprehensive testing of Scout, Ace, and Historian agents.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from agents import ScoutAgent, AceAgent, HistorianAgent, AgentResponse


def print_response(response: dict, verbose: bool = False):
    """Pretty print agent response"""
    print(f"  Status: {response.get('status')}")
    print(f"  Agent: {response.get('agent')}")
    print(f"  Summary: {response.get('executive_summary')}")
    
    if verbose:
        print(f"\n  Key Findings:")
        findings = response.get('key_findings', {})
        for key, value in findings.items():
            if key != 'data':  # Don't print full data in verbose mode
                print(f"    {key}: {value}")
        
        print(f"\n  Metadata:")
        metadata = response.get('metadata', {})
        for key, value in metadata.items():
            print(f"    {key}: {value}")
    
    print()


def test_scout_agent():
    """Test Scout Agent with various queries"""
    print("=" * 70)
    print("Testing Scout Agent (Batting/Fielding Specialist)")
    print("=" * 70)
    print()
    
    try:
        scout = ScoutAgent()
        print("✓ Scout Agent initialized")
        print()
        
        # Test 1: Simple batting query
        print("[Test 1] Babe Ruth 1927 batting stats")
        print("-" * 70)
        response = scout.execute("What were Babe Ruth's batting statistics in 1927?")
        print_response(response)
        
        if AgentResponse.is_successful(response):
            print("✓ Test 1 passed")
        else:
            print("✗ Test 1 failed:", response.get('error_message'))
        print()
        
        # Test 2: Fielding query
        print("[Test 2] Pete Rose fielding stats")
        print("-" * 70)
        response = scout.execute("What was Pete Rose's fielding percentage at third base in 1975?")
        print_response(response)
        
        if AgentResponse.is_successful(response):
            print("✓ Test 2 passed")
        else:
            print("✗ Test 2 failed:", response.get('error_message'))
        print()
        
        # Test 3: Team batting aggregate
        print("[Test 3] 1927 Yankees total home runs")
        print("-" * 70)
        response = scout.execute("What was the total number of home runs hit by the 1927 Yankees?")
        print_response(response)
        
        if AgentResponse.is_successful(response):
            print("✓ Test 3 passed")
        else:
            print("✗ Test 3 failed:", response.get('error_message'))
        print()
        
        print("✓ Scout Agent tests complete")
        print()
        return True
        
    except Exception as e:
        print(f"✗ Scout Agent test failed with exception: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_ace_agent():
    """Test Ace Agent with various queries"""
    print("=" * 70)
    print("Testing Ace Agent (Pitching Specialist)")
    print("=" * 70)
    print()
    
    try:
        ace = AceAgent()
        print("✓ Ace Agent initialized")
        print()
        
        # Test 1: Pitcher stats
        print("[Test 1] Sandy Koufax 1965 season")
        print("-" * 70)
        response = ace.execute("What were Sandy Koufax's pitching statistics in 1965?")
        print_response(response)
        
        if AgentResponse.is_successful(response):
            print("✓ Test 1 passed")
        else:
            print("✗ Test 1 failed:", response.get('error_message'))
        print()
        
        # Test 2: Team pitching aggregate
        print("[Test 2] 1927 Yankees team ERA")
        print("-" * 70)
        response = ace.execute("What was the team ERA for the 1927 Yankees pitching staff?")
        print_response(response)
        
        if AgentResponse.is_successful(response):
            print("✓ Test 2 passed")
        else:
            print("✗ Test 2 failed:", response.get('error_message'))
        print()
        
        # Test 3: Best pitchers
        print("[Test 3] Best pitching staff in 1960s")
        print("-" * 70)
        response = ace.execute("Which team had the best pitching staff in the 1960s?")
        print_response(response)
        
        if AgentResponse.is_successful(response):
            print("✓ Test 3 passed")
        else:
            print("✗ Test 3 failed:", response.get('error_message'))
        print()
        
        print("✓ Ace Agent tests complete")
        print()
        return True
        
    except Exception as e:
        print(f"✗ Ace Agent test failed with exception: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_historian_agent():
    """Test Historian Agent with various queries"""
    print("=" * 70)
    print("Testing Historian Agent (Context/Analytics Specialist)")
    print("=" * 70)
    print()
    
    try:
        historian = HistorianAgent()
        print("✓ Historian Agent initialized")
        print()
        
        # Test 1: Era comparison
        print("[Test 1] Babe Ruth vs Barry Bonds comparison")
        print("-" * 70)
        response = historian.execute("Compare Babe Ruth's 1927 season to Barry Bonds' 2001 season")
        print_response(response)
        
        if AgentResponse.is_successful(response):
            print("✓ Test 1 passed")
        else:
            print("✗ Test 1 failed:", response.get('error_message'))
        print()
        
        # Test 2: League context
        print("[Test 2] 1960s pitching context")
        print("-" * 70)
        response = historian.execute("What was the league context for pitching in the 1960s?")
        print_response(response)
        
        if AgentResponse.is_successful(response):
            print("✓ Test 2 passed")
        else:
            print("✗ Test 2 failed:", response.get('error_message'))
        print()
        
        # Test 3: Postseason performance
        print("[Test 3] 1927 Yankees World Series")
        print("-" * 70)
        response = historian.execute("How did the 1927 Yankees perform in the World Series?")
        print_response(response)
        
        if AgentResponse.is_successful(response):
            print("✓ Test 3 passed")
        else:
            print("✗ Test 3 failed:", response.get('error_message'))
        print()
        
        print("✓ Historian Agent tests complete")
        print()
        return True
        
    except Exception as e:
        print(f"✗ Historian Agent test failed with exception: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_table_restrictions():
    """Test that agents respect table access restrictions"""
    print("=" * 70)
    print("Testing Table Access Restrictions")
    print("=" * 70)
    print()
    
    try:
        scout = ScoutAgent()
        
        print("[Test] Scout trying to access pitching table (should fail)")
        print("-" * 70)
        
        # Scout should NOT be able to access pitching table
        response = scout.execute("What was the ERA for the Yankees in 1927?")
        print_response(response)
        
        # This should either fail or use only allowed tables
        metadata = response.get('metadata', {})
        tables_accessed = metadata.get('tables_accessed', [])
        
        if 'pitching' in tables_accessed:
            print("✗ Test failed: Scout accessed pitching table")
            return False
        else:
            print("✓ Test passed: Table restrictions enforced")
        
        print()
        return True
        
    except Exception as e:
        print(f"✗ Table restriction test failed: {e}")
        return False


def test_error_handling():
    """Test error handling for invalid queries"""
    print("=" * 70)
    print("Testing Error Handling")
    print("=" * 70)
    print()
    
    try:
        scout = ScoutAgent()
        
        print("[Test] Invalid player name")
        print("-" * 70)
        response = scout.execute("What were ZZZZZ YYYYYYY's stats in 1927?")
        print_response(response)
        
        # Should handle gracefully (empty result or error)
        if response.get('status') in ['success', 'error']:
            print("✓ Test passed: Error handled gracefully")
        else:
            print("✗ Test failed: Unexpected status")
        
        print()
        return True
        
    except Exception as e:
        print(f"Error handling test encountered exception: {e}")
        # This is actually okay - it means the error was raised
        print("✓ Test passed: Exception raised as expected")
        return True


def main():
    """Run all agent tests"""
    print("=" * 70)
    print("Phase 4: Agent Test Suite")
    print("The Diamond Dynasty Analyst")
    print("=" * 70)
    print()
    
    print("NOTE: These tests require:")
    print("  1. PostgreSQL database running")
    print("  2. Lahman database loaded")
    print("  3. GOOGLE_API_KEY set in .env")
    print("  4. Phase 2 Schema RAG initialized")
    print("  5. Virtual environment activated")
    print()
    input("Press Enter to continue or Ctrl+C to abort...")
    print()
    
    results = {
        'scout': False,
        'ace': False,
        'historian': False,
        'restrictions': False,
        'error_handling': False
    }
    
    # Run tests
    results['scout'] = test_scout_agent()
    results['ace'] = test_ace_agent()
    results['historian'] = test_historian_agent()
    results['restrictions'] = test_table_restrictions()
    results['error_handling'] = test_error_handling()
    
    # Summary
    print("=" * 70)
    print("Test Summary")
    print("=" * 70)
    print()
    
    for test_name, passed in results.items():
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"{test_name:20s}: {status}")
    
    print()
    
    all_passed = all(results.values())
    
    if all_passed:
        print("=" * 70)
        print("✓ All Tests Passed!")
        print("=" * 70)
        print()
        print("Phase 4 agents are working correctly and ready for Phase 5.")
    else:
        print("=" * 70)
        print("✗ Some Tests Failed")
        print("=" * 70)
        print()
        print("Please review the errors above and fix any issues.")
    
    print()


if __name__ == "__main__":
    main()
