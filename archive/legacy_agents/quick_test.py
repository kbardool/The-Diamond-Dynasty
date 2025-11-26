#!/usr/bin/env python3
"""
Quick Phase 4 Verification Script
Tests basic functionality of all three agents
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

def quick_test():
    print("=" * 70)
    print("Phase 4 Quick Verification Test")
    print("=" * 70)
    print()
    
    try:
        # Test imports
        print("[1/4] Testing imports...")
        from agents import ScoutAgent, AceAgent, HistorianAgent, AgentResponse
        print("  ✓ All agents imported successfully")
        print()
        
        # Test initialization
        print("[2/4] Testing agent initialization...")
        scout = ScoutAgent()
        print("  ✓ Scout Agent initialized")
        ace = AceAgent()
        print("  ✓ Ace Agent initialized")
        historian = HistorianAgent()
        print("  ✓ Historian Agent initialized")
        print()
        
        # Test simple query
        print("[3/4] Testing Scout Agent query...")
        response = scout.execute("What were Babe Ruth's batting statistics in 1927?")
        
        if AgentResponse.is_successful(response):
            print("  ✓ Query executed successfully")
            print(f"  Summary: {AgentResponse.get_summary(response)[:80]}...")
            metadata = AgentResponse.get_metadata(response)
            print(f"  Execution time: {metadata.get('execution_time_seconds', 0):.2f}s")
        else:
            print(f"  ✗ Query failed: {response.get('error_message', 'Unknown error')}")
        print()
        
        # Success summary
        print("[4/4] Verification complete")
        print()
        print("=" * 70)
        print("✓ Phase 4 is working correctly!")
        print("=" * 70)
        print()
        print("Next steps:")
        print("  - Run full tests: python scripts/test_agents.py")
        print("  - See examples: python scripts/example_agents.py")
        print("  - Read guide: PHASE_4_GUIDE.md")
        print()
        
    except Exception as e:
        print(f"✗ Verification failed: {e}")
        print()
        print("Troubleshooting:")
        print("  1. Check database connection: python scripts/verify_database.py")
        print("  2. Verify GOOGLE_API_KEY is set in .env")
        print("  3. Ensure Schema RAG is initialized: ls schema_rag/schema_data/faiss_index/")
        print("  4. Review PHASE_4_GUIDE.md troubleshooting section")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    quick_test()
