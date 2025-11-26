#!/usr/bin/env python3
"""
Environment Variable Loading Verification Script
Tests that .env file is automatically loaded when importing agents
"""

import sys
import os
from pathlib import Path

def test_env_loading():
    """Verify that .env is automatically loaded"""
    print("=" * 70)
    print("Environment Variable Loading Verification")
    print("=" * 70)
    print()
    
    # Check if .env file exists
    env_file = Path(__file__).parent.parent / '.env'
    print(f"[1/5] Checking for .env file...")
    if env_file.exists():
        print(f"  ✓ Found .env at: {env_file}")
    else:
        print(f"  ✗ .env file not found at: {env_file}")
        print(f"  Create it with: cp .env.example .env")
        return False
    print()
    
    # Check GOOGLE_API_KEY before import
    print("[2/5] Checking environment BEFORE importing agents...")
    api_key_before = os.getenv('GOOGLE_API_KEY')
    if api_key_before:
        print(f"  ✓ GOOGLE_API_KEY already in environment")
    else:
        print(f"  - GOOGLE_API_KEY not yet in environment (expected)")
    print()
    
    # Import agents (should load .env automatically)
    print("[3/5] Importing agents package (should auto-load .env)...")
    try:
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from agents import ScoutAgent, AceAgent, HistorianAgent
        print("  ✓ Agents package imported successfully")
    except ImportError as e:
        print(f"  ✗ Failed to import agents: {e}")
        return False
    print()
    
    # Check GOOGLE_API_KEY after import
    print("[4/5] Checking environment AFTER importing agents...")
    api_key_after = os.getenv('GOOGLE_API_KEY')
    if api_key_after:
        print(f"  ✓ GOOGLE_API_KEY found in environment")
        print(f"  Key starts with: {api_key_after[:10]}...")
    else:
        print(f"  ✗ GOOGLE_API_KEY still not in environment")
        print(f"  Check that .env file contains: GOOGLE_API_KEY=your_key_here")
        return False
    print()
    
    # Try creating an agent
    print("[5/5] Testing agent initialization...")
    try:
        scout = ScoutAgent()
        print(f"  ✓ Scout Agent initialized successfully")
    except Exception as e:
        print(f"  ✗ Failed to initialize Scout Agent: {e}")
        return False
    print()
    
    # Success!
    print("=" * 70)
    print("✓ All Environment Loading Tests Passed!")
    print("=" * 70)
    print()
    print("Summary:")
    print("  - .env file exists and is accessible")
    print("  - Agents package imports successfully")
    print("  - GOOGLE_API_KEY loads automatically on import")
    print("  - Agents can be initialized without errors")
    print()
    print("The automatic .env loading is working correctly!")
    print()
    return True

if __name__ == "__main__":
    success = test_env_loading()
    sys.exit(0 if success else 1)
