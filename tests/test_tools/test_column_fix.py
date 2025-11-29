#!/usr/bin/env python3
"""
Column Name Fix Verification Script
Tests that the 2B/3B column name fix works correctly
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from baseball_analyst.tools import LeagueAverages

def test_league_slg_fix():
    """Test that league SLG calculation works with corrected column names"""
    print("=" * 70)
    print("Testing Column Name Fix")
    print("=" * 70)
    print()
    
    try:
        la = LeagueAverages()
        
        print("[Test 1] Getting 1927 league slugging percentage...")
        print("  This query uses the corrected '2B' and '3B' column names")
        print()
        
        slg = la.get_league_slg(1927)
        
        print(f"✓ SUCCESS: 1927 League SLG = {slg}")
        print()
        
        # Verify it's a reasonable value
        if 0.300 < slg < 0.500:
            print("✓ Value is within expected range (0.300-0.500)")
        else:
            print(f"⚠ Warning: SLG {slg} seems outside typical range")
        
        print()
        print("[Test 2] Testing with AL filter...")
        slg_al = la.get_league_slg(1927, 'AL')
        print(f"✓ SUCCESS: 1927 AL SLG = {slg_al}")
        print()
        
        print("[Test 3] Testing OPS calculation (uses SLG)...")
        ops = la.get_league_ops(1927)
        print(f"✓ SUCCESS: 1927 League OPS = {ops}")
        print()
        
        print("=" * 70)
        print("✓ All Column Name Tests Passed!")
        print("=" * 70)
        print()
        print("The '2B' and '3B' column name fix is working correctly.")
        print()
        
    except Exception as e:
        print(f"✗ ERROR: {e}")
        print()
        print("If you see a column name error, the issue may not be fully resolved.")
        print("Please check:")
        print("  1. PostgreSQL column names: SELECT * FROM batting LIMIT 1;")
        print("  2. Case sensitivity of column names in your database")
        print()
        sys.exit(1)

if __name__ == "__main__":
    test_league_slg_fix()
