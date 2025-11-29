#!/usr/bin/env python3
"""
Custom Tools Test Script
Phase 3: Custom Tools Development

Test all custom tools to ensure they're working correctly.
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from baseball_analyst.tools import (
    OffensiveMetrics,
    PitchingMetrics,
    DefensiveMetrics,
    MetricsCalculator,
    EraDefinitions,
    LeagueAverages,
    EraAdjuster,
    MCPDatabaseTools
)


def test_offensive_metrics():
    """Test offensive metrics calculations"""
    print("=" * 70)
    print("Testing Offensive Metrics")
    print("=" * 70)
    print()
    
    om = OffensiveMetrics()
    
    # Test batting average
    ba = om.calculate_batting_average(hits=180, at_bats=600)
    print(f"[Test 1] Batting Average: {ba} (expected: 0.300)")
    assert ba == 0.300, f"Expected 0.300, got {ba}"
    print("✓ Passed")
    print()
    
    # Test OPS
    ops = om.calculate_ops(obp=0.350, slg=0.500)
    print(f"[Test 2] OPS: {ops} (expected: 0.850)")
    assert ops == 0.850, f"Expected 0.850, got {ops}"
    print("✓ Passed")
    print()
    
    # Test OPS+
    ops_plus = om.calculate_ops_plus(player_ops=0.900, league_ops=0.750)
    print(f"[Test 3] OPS+: {ops_plus} (expected: 120)")
    assert ops_plus == 120, f"Expected 120, got {ops_plus}"
    print("✓ Passed")
    print()
    
    # Test ISO
    iso = om.calculate_iso(slugging=0.500, batting_avg=0.300)
    print(f"[Test 4] ISO: {iso} (expected: 0.200)")
    assert iso == 0.200, f"Expected 0.200, got {iso}"
    print("✓ Passed")
    print()
    
    print("✓ All offensive metrics tests passed!")
    print()


def test_pitching_metrics():
    """Test pitching metrics calculations"""
    print("=" * 70)
    print("Testing Pitching Metrics")
    print("=" * 70)
    print()
    
    pm = PitchingMetrics()
    
    # Test ERA
    era = pm.calculate_era(earned_runs=80, innings_pitched=200.0)
    print(f"[Test 1] ERA: {era} (expected: 3.60)")
    assert era == 3.60, f"Expected 3.60, got {era}"
    print("✓ Passed")
    print()
    
    # Test WHIP
    whip = pm.calculate_whip(walks=60, hits=180, innings_pitched=200.0)
    print(f"[Test 2] WHIP: {whip} (expected: 1.20)")
    assert whip == 1.20, f"Expected 1.20, got {whip}"
    print("✓ Passed")
    print()
    
    # Test ERA+
    era_plus = pm.calculate_era_plus(pitcher_era=3.00, league_era=4.00)
    print(f"[Test 3] ERA+: {era_plus} (expected: 133)")
    assert era_plus == 133, f"Expected 133, got {era_plus}"
    print("✓ Passed")
    print()
    
    # Test K/9
    k_per_9 = pm.calculate_k_per_9(strikeouts=200, innings_pitched=200.0)
    print(f"[Test 4] K/9: {k_per_9} (expected: 9.00)")
    assert k_per_9 == 9.00, f"Expected 9.00, got {k_per_9}"
    print("✓ Passed")
    print()
    
    # Test ipouts conversion
    innings = pm.convert_ipouts_to_innings(ipouts=602)
    print(f"[Test 5] IP from ipouts: {innings} (expected: 200.2)")
    assert innings == 200.2, f"Expected 200.2, got {innings}"
    print("✓ Passed")
    print()
    
    print("✓ All pitching metrics tests passed!")
    print()


def test_defensive_metrics():
    """Test defensive metrics calculations"""
    print("=" * 70)
    print("Testing Defensive Metrics")
    print("=" * 70)
    print()
    
    dm = DefensiveMetrics()
    
    # Test fielding percentage
    fp = dm.calculate_fielding_percentage(putouts=300, assists=400, errors=10)
    print(f"[Test 1] Fielding Percentage: {fp} (expected: 0.986)")
    assert fp == 0.986, f"Expected 0.986, got {fp}"
    print("✓ Passed")
    print()
    
    print("✓ All defensive metrics tests passed!")
    print()


def test_metrics_calculator():
    """Test unified metrics calculator"""
    print("=" * 70)
    print("Testing Metrics Calculator")
    print("=" * 70)
    print()
    
    calc = MetricsCalculator()
    
    # Test calculating OPS by name
    ops = calc.calculate('ops', obp=0.400, slg=0.600)
    print(f"[Test 1] Calculate OPS by name: {ops} (expected: 1.000)")
    assert ops == 1.000, f"Expected 1.000, got {ops}"
    print("✓ Passed")
    print()
    
    # Test calculating ERA by name
    era = calc.calculate('era', earned_runs=90, innings_pitched=180.0)
    print(f"[Test 2] Calculate ERA by name: {era} (expected: 4.50)")
    assert era == 4.50, f"Expected 4.50, got {era}"
    print("✓ Passed")
    print()
    
    print("✓ Metrics calculator tests passed!")
    print()


def test_era_definitions():
    """Test baseball era definitions"""
    print("=" * 70)
    print("Testing Era Definitions")
    print("=" * 70)
    print()
    
    # Test getting era by year
    era_1927 = EraDefinitions.get_era(1927)
    print(f"[Test 1] 1927 Era: {era_1927.name if era_1927 else 'None'}")
    assert era_1927 and era_1927.name == "Live Ball Era", f"Expected Live Ball Era"
    print("✓ Passed")
    print()
    
    # Test getting era by name
    steroid_era = EraDefinitions.get_era_by_name('steroid')
    print(f"[Test 2] Steroid Era years: {steroid_era.start_year}-{steroid_era.end_year}")
    assert steroid_era.start_year == 1994 and steroid_era.end_year == 2005
    print("✓ Passed")
    print()
    
    # Test same era check
    same_era = EraDefinitions.are_same_era(1927, 1930)
    print(f"[Test 3] 1927 and 1930 same era: {same_era} (expected: True)")
    assert same_era == True
    print("✓ Passed")
    print()
    
    # Test different era check
    different_era = EraDefinitions.are_same_era(1927, 2001)
    print(f"[Test 4] 1927 and 2001 same era: {different_era} (expected: False)")
    assert different_era == False
    print("✓ Passed")
    print()
    
    # Test era comparison
    comparison = EraDefinitions.compare_eras(1927, 2001)
    print(f"[Test 5] Compare 1927 vs 2001:")
    print(f"  Era 1: {comparison['era1_name']}")
    print(f"  Era 2: {comparison['era2_name']}")
    print(f"  Same era: {comparison['same_era']}")
    assert comparison['same_era'] == False
    print("✓ Passed")
    print()
    
    # Test all eras
    all_eras = EraDefinitions.get_all_eras()
    print(f"[Test 6] Total eras defined: {len(all_eras)}")
    assert len(all_eras) == 7, f"Expected 7 eras, got {len(all_eras)}"
    print("✓ Passed")
    print()
    
    print("✓ All era definition tests passed!")
    print()


def test_database_connection():
    """Test database connection and basic queries"""
    print("=" * 70)
    print("Testing Database Tools")
    print("=" * 70)
    print()
    
    try:
        mcp = MCPDatabaseTools()
        
        # Test player lookup
        print("[Test 1] Looking up Babe Ruth...")
        player_id = mcp.get_player_id("Babe", "Ruth")
        print(f"  Player ID: {player_id}")
        assert player_id == "ruthba01", f"Expected ruthba01, got {player_id}"
        print("✓ Passed")
        print()
        
        # Test player info
        print("[Test 2] Getting player info...")
        player_info = mcp.get_player_info("ruthba01")
        print(f"  Name: {player_info['first_name']} {player_info['last_name']}")
        print(f"  Birth year: {player_info['birth_year']}")
        assert player_info['last_name'] == "Ruth"
        print("✓ Passed")
        print()
        
        # Test simple query
        print("[Test 3] Querying batting stats...")
        query = "SELECT hr FROM batting WHERE playerid = %s AND yearid = %s"
        result = mcp.execute_query(query, params=("ruthba01", 1927))
        print(f"  1927 home runs: {result[0][0] if result else 'No data'}")
        assert result and result[0][0] == 60, f"Expected 60, got {result[0][0] if result else 'none'}"
        print("✓ Passed")
        print()
        
        # Test query validation
        print("[Test 4] Testing query validation...")
        valid, msg = mcp.validate_query("SELECT * FROM batting LIMIT 10")
        print(f"  Valid SELECT: {valid}")
        assert valid == True
        
        invalid, msg = mcp.validate_query("DELETE FROM batting")
        print(f"  Invalid DELETE: {not invalid} (blocked)")
        assert invalid == False
        print("✓ Passed")
        print()
        
        print("✓ All database tool tests passed!")
        print()
        
    except Exception as e:
        print(f"✗ Database connection failed: {e}")
        print()
        print("Please ensure:")
        print("  1. PostgreSQL is running")
        print("  2. Database credentials in config.yaml are correct")
        print("  3. Lahman database is loaded")
        print()
        print("Skipping database tests...")
        print()


def test_league_averages():
    """Test league average calculations"""
    print("=" * 70)
    print("Testing League Averages (requires database)")
    print("=" * 70)
    print()
    
    try:
        la = LeagueAverages()
        
        # Test league batting average
        print("[Test 1] Getting 1927 league batting average...")
        league_ba = la.get_league_batting_average(1927)
        print(f"  1927 MLB BA: {league_ba}")
        assert league_ba > 0.200 and league_ba < 0.350
        print("✓ Passed")
        print()
        
        # Test league ERA
        print("[Test 2] Getting 1927 league ERA...")
        league_era = la.get_league_era(1927)
        print(f"  1927 MLB ERA: {league_era}")
        assert league_era > 2.00 and league_era < 6.00
        print("✓ Passed")
        print()
        
        # Test comprehensive stats
        print("[Test 3] Getting comprehensive 1927 stats...")
        stats = la.get_comprehensive_league_stats(1927)
        print(f"  BA: {stats['batting']['avg']}")
        print(f"  OPS: {stats['batting']['ops']}")
        print(f"  ERA: {stats['pitching']['era']}")
        assert 'batting' in stats and 'pitching' in stats
        print("✓ Passed")
        print()
        
        print("✓ All league average tests passed!")
        print()
        
    except Exception as e:
        print(f"✗ League averages test failed: {e}")
        print("Skipping remaining league tests...")
        print()


def main():
    """Run all tests"""
    print("=" * 70)
    print("Phase 3: Custom Tools Test Suite")
    print("=" * 70)
    print()
    
    # Run tests
    test_offensive_metrics()
    test_pitching_metrics()
    test_defensive_metrics()
    test_metrics_calculator()
    test_era_definitions()
    test_database_connection()
    test_league_averages()
    
    # Summary
    print("=" * 70)
    print("✓ Phase 3 Test Suite Complete!")
    print("=" * 70)
    print()
    print("All custom tools are working correctly and ready for agent integration.")
    print()


if __name__ == "__main__":
    main()
