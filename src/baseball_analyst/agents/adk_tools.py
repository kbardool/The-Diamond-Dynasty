"""
ADK Custom Tools
Wraps Phase 3 baseball calculation tools as ADK FunctionTools

These tools are used by specialist agents (Scout, Ace, Historian) to:
- Query database schema (Schema RAG)
- Execute SQL queries
- Calculate baseball metrics
"""

import sys
from pathlib import Path
from typing import Dict, List, Any

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from google.adk.tools import FunctionTool

from baseball_analyst.schema_rag.schema_vectorstore import SchemaQueryInterface
from baseball_analyst.tools.mcp_tools import MCPDatabaseTools
from baseball_analyst.tools.custom_metrics import OffensiveMetrics, PitchingMetrics, DefensiveMetrics
from baseball_analyst.tools.era_definitions import EraDefinitions
from baseball_analyst.tools.league_comparisons import LeagueAverages, EraAdjuster


# ============================================================================
# SCHEMA RAG TOOL
# ============================================================================

def schema_lookup(query: str) -> dict:
    """Look up database schema information using semantic search.
    
    Returns relevant tables, columns, similar queries, and SQL tips
    to help construct accurate database queries.
    
    Args:
        query: Natural language query about baseball statistics
        
    Returns:
        Dictionary with:
        - tables: Relevant table information (top 3)
        - similar_queries: Example queries (top 2)
        - tips: SQL tips (top 3)
    """
    print(f"\n schema_lookup - query: {query} \n")
    try:
        schema_rag = SchemaQueryInterface() 
        
        # Get table info
        tables = schema_rag.get_table_info(query, top_k=3)
        print(f"\n get_table_info() - query: {query}")
        print(f"get_table_info() - found {len(tables)} relevant tables")
        for table in tables:
            print(f" - {table}")
            
        # Get similar queries
        similar = schema_rag.find_similar_queries(query, top_k=2)
        print(f"\n find_similar_queries() - found {len(similar)} similar queries")
        for sq in similar:
            print(f" - {sq}")   
            
        # Get SQL tips
        tips = schema_rag.get_tips()
        print(f"\n get_tips() - found {len(tips)} SQL tips")
        for tip in tips:
            print(f" - {tip}")
        return {
            "status": "success",
            "tables": tables,
            "similar_queries": similar,
            "tips": tips
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }


schema_lookup_tool = FunctionTool(func=schema_lookup)


# ============================================================================
# DATABASE QUERY TOOL
# ============================================================================

def execute_baseball_query(sql: str, agent_name: str = "unknown") -> dict:
    """Execute SQL query against baseball database.
    
    Validates table access and executes SELECT queries safely.
    Returns limited results for token efficiency.
    
    Args:
        sql: SELECT query to execute
        agent_name: Name of calling agent (for logging/access control)
        
    Returns:
        Dictionary with:
        - status: "success" or "error"
        - rows: Query results (max 100 rows) as list of tuples
        - count: Total number of rows returned
        - columns: Column names
        - error: Error message (if status is "error")
    """
    try:
        # Define table access by agent
        agent_tables = {
            "Scout": ["people", "batting", "battingpost", "fielding", 
                     "salaries", "awardsplayers", "allstarfull"],
            "Ace": ["people", "pitching", "pitchingpost", "salaries", "awardsplayers"],
            "Historian": ["people", "teams", "batting", "pitching", "seriespost",
                         "battingpost", "pitchingpost", "awardsplayers", "allstarfull"]
        }
        
        allowed_tables = agent_tables.get(agent_name, [])
        
        # Validate SQL contains only allowed tables
        sql_lower = sql.lower()
        for table in ["people", "batting", "pitching", "fielding", "teams", 
                      "battingpost", "pitchingpost", "seriespost", "salaries",
                      "awardsplayers", "allstarfull"]:
            if table in sql_lower and table not in allowed_tables:
                return {
                    "status": "error",
                    "error": f"Agent {agent_name} cannot access table '{table}'",
                    "rows": [],
                    "count": 0,
                    "columns": []
                }
        
        # Execute query
        db = MCPDatabaseTools()
        
        # Use execute_query_with_metadata for better error handling
        result = db.execute_query_with_metadata(sql)
        
        if result.get('success'):
            # Limit to 100 rows for token efficiency
            rows = result['data'][:100]
            
            return {
                "status": "success",
                "rows": rows,
                "count": result['row_count'],
                "columns": result['columns']
            }
        else:
            return {
                "status": "error",
                "error": result.get('message', 'Query execution failed'),
                "rows": [],
                "count": 0,
                "columns": []
            }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "rows": [],
            "count": 0,
            "columns": []
        }


database_query_tool = FunctionTool(func=execute_baseball_query)


# ============================================================================
# BATTING METRICS TOOLS
# ============================================================================

def calculate_batting_average(hits: int, at_bats: int) -> float:
    """Calculate batting average (H / AB).
    
    Args:
        hits: Number of hits
        at_bats: Number of at-bats
        
    Returns:
        Batting average as decimal (e.g., 0.300)
    """
    metrics = OffensiveMetrics()
    return metrics.calculate_batting_average(hits, at_bats)


def calculate_ops(
    singles: int,
    doubles: int,
    triples: int,
    home_runs: int,
    at_bats: int,
    hits: int, 
    walks: int, 
    hit_by_pitch: int,
    sac_flies: int = 0) -> float:
    """
    Calculate OPS (On-base Plus Slugging).
    
    OPS combines on-base percentage and slugging percentage.
    Higher is better (elite: >0.900, good: >0.800).
    
    Args:
        singles: Single hits
        doubles: Double hits (2B)
        triples: Triple hits (3B)
        home_runs: Home runs (HR)
        at_bats: Total at bats
        hits: Total hits
        walks: Base on balls
        hit_by_pitch: Times hit by pitch (HBP)
        sac_flies: Sacrifice flies (optional)
        
    Returns:
        OPS value (e.g., 0.850)
    """
    metrics = OffensiveMetrics()
    return metrics.calculate_ops_from_components(singles, 
                                 doubles, 
                                 triples, 
                                 home_runs, 
                                 at_bats, 
                                 hits,
                                 walks, 
                                 hit_by_pitch,
                                 sac_flies)


batting_avg_tool = FunctionTool(func=calculate_batting_average)
ops_tool = FunctionTool(func=calculate_ops)


# ============================================================================
# PITCHING METRICS TOOLS
# ============================================================================

def calculate_era(earned_runs: int, innings_pitched: float) -> float:
    """Calculate ERA (Earned Run Average).
    
    ERA = (Earned Runs × 9) / Innings Pitched
    Lower is better (elite: <3.00, good: <4.00).
    
    Args:
        earned_runs: Number of earned runs allowed
        innings_pitched: Innings pitched (can be fractional)
        
    Returns:
        ERA value (e.g., 2.50)
    """
    metrics = PitchingMetrics()
    return metrics.calculate_era(earned_runs, innings_pitched)


def calculate_whip(walks: int, hits: int, innings_pitched: float) -> float:
    """Calculate WHIP (Walks plus Hits per Inning Pitched).
    
    WHIP = (Walks + Hits) / Innings Pitched
    Lower is better (elite: <1.00, good: <1.20).
    
    Args:
        walks: Base on balls
        hits: Hits allowed
        innings_pitched: Innings pitched
        
    Returns:
        WHIP value (e.g., 1.15)
    """
    metrics = PitchingMetrics()
    return metrics.calculate_whip(walks, hits, innings_pitched)


def calculate_fip(home_runs: int, walks: int, hit_batters: int,
                 strikeouts: int, innings_pitched: float) -> float:
    """Calculate FIP (Fielding Independent Pitching).
    
    FIP measures pitching performance independent of fielding.
    Lower is better (elite: <3.20, good: <3.90).
    
    Args:
        home_runs: Home runs allowed
        walks: Base on balls
        hit_batters: Hit by pitch
        strikeouts: Strikeouts
        innings_pitched: Innings pitched
        
    Returns:
        FIP value (e.g., 3.45)
    """
    metrics = PitchingMetrics()
    return metrics.calculate_fip(home_runs, walks, hit_batters,
                                 strikeouts, innings_pitched)


era_tool = FunctionTool(func=calculate_era)
whip_tool = FunctionTool(func=calculate_whip)
fip_tool = FunctionTool(func=calculate_fip)


# ============================================================================
# DEFENSIVE METRICS TOOLS
# ============================================================================

def calculate_fielding_percentage(putouts: int, assists: int, errors: int) -> float:
    """Calculate fielding percentage.
    
    Fielding % = (Putouts + Assists) / (Putouts + Assists + Errors)
    Higher is better (elite: >0.990, good: >0.975).
    
    Args:
        putouts: Putouts recorded
        assists: Assists recorded
        errors: Errors committed
        
    Returns:
        Fielding percentage (e.g., 0.985)
    """
    metrics = DefensiveMetrics()
    return metrics.calculate_fielding_percentage(putouts, assists, errors)


fielding_pct_tool = FunctionTool(func=calculate_fielding_percentage)


# ============================================================================
# ERA CONTEXT TOOLS (FOR HISTORIAN)
# ============================================================================

def get_era_definition(year: int) -> dict:
    """Get baseball era definition for a specific year.
    
    Returns the era name, date range, and key characteristics.
    
    Args:
        year: Year to look up (e.g., 1927)
        
    Returns:
        Dictionary with era_name, start_year, end_year, description, 
        characteristics, notable_events, typical_stats
    """
    era_defs = EraDefinitions()
    era = era_defs.get_era(year)
    
    if era is None:
        return {
            "status": "error",
            "error": f"No era definition found for year {year}"
        }
    
    # Convert BaseballEra object to dict
    return {
        "status": "success",
        "era_name": era.name,
        "start_year": era.start_year,
        "end_year": era.end_year,
        "description": era.description,
        "characteristics": era.characteristics,
        "notable_events": era.notable_events,
        "typical_stats": era.typical_stats
    }


def calculate_ops_plus(player_ops: float, year: int, league: str = None, park_factor: float = 1.0) -> int:
    """Calculate OPS+ (era-adjusted OPS).
    
    OPS+ normalizes OPS across different eras.
    100 is league average, >100 is above average.
    
    Args:
        player_ops: Player's OPS
        year: Season year for league average lookup
        league: Player's league ("AL", "NL", or None for both)
        park_factor: Ballpark adjustment (1.0 = neutral)
        
    Returns:
        OPS+ value (e.g., 150 means 50% better than league average)
    """
    adjuster = EraAdjuster()
    return adjuster.calculate_ops_plus(player_ops, year, league, park_factor)


def calculate_era_plus(pitcher_era: float, year: int, league: str = None, park_factor: float = 1.0) -> int:
    """Calculate ERA+ (era-adjusted ERA).
    
    ERA+ normalizes ERA across different eras.
    100 is league average, >100 is better than average.
    
    Args:
        pitcher_era: Pitcher's ERA
        year: Season year for league average lookup
        league: Pitcher's league ("AL", "NL", or None for both)
        park_factor: Ballpark adjustment (1.0 = neutral)
        
    Returns:
        ERA+ value (e.g., 150 means 50% better than league average)
    """
    adjuster = EraAdjuster()
    return adjuster.calculate_era_plus(pitcher_era, year, league, park_factor)


def get_league_averages(year: int, league: str = "AL") -> dict:
    """Get league-wide batting and pitching averages for a year.
    
    Args:
        year: Year to look up (e.g., 1927)
        league: "AL" or "NL" or None for both
        
    Returns:
        Dictionary with batting_avg, obp, slg, ops, era, whip, hr_per_game
    """
    lg_avg = LeagueAverages()
    return lg_avg.get_comprehensive_league_stats(year, league if league != "AL" else None)


era_definition_tool = FunctionTool(func=get_era_definition)
ops_plus_tool = FunctionTool(func=calculate_ops_plus)
era_plus_tool = FunctionTool(func=calculate_era_plus)
league_averages_tool = FunctionTool(func=get_league_averages)


# ============================================================================
# TOOL COLLECTIONS BY AGENT
# ============================================================================

# Scout Agent Tools (Batting & Fielding)
SCOUT_TOOLS = [
    schema_lookup_tool,
    database_query_tool,
    batting_avg_tool,
    ops_tool,
    fielding_pct_tool
]

# Ace Agent Tools (Pitching)
ACE_TOOLS = [
    schema_lookup_tool,
    database_query_tool,
    era_tool,
    whip_tool,
    fip_tool
]

# Historian Agent Tools (All metrics + era context)
HISTORIAN_TOOLS = [
    schema_lookup_tool,
    database_query_tool,
    batting_avg_tool,
    ops_tool,
    fielding_pct_tool,
    era_tool,
    whip_tool,
    fip_tool,
    era_definition_tool,
    ops_plus_tool,
    era_plus_tool,
    league_averages_tool
]
