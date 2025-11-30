"""
Scout Agent - Batting and Fielding Specialist
Domain: Position player analysis, batting statistics, fielding metrics

Allowed Tables:
- people, batting, battingpost, fielding, salaries, awardsplayers, allstarfull
"""

import yaml
from typing import Any, Dict, Optional
from pathlib import Path
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from google.adk.agents import Agent
from google.adk.models.google_llm import Gemini
from google.genai import types

from .adk_tools import SCOUT_TOOLS


# Retry configuration for API calls
retry_config = types.HttpRetryOptions(
    attempts=5,
    exp_base=7,
    initial_delay=1,
    http_status_codes=[429, 500, 503, 504]
)


def _load_config() -> dict:
    """Load configuration from config.yaml"""
    config_path = Path(__file__).parent.parent / 'config' / 'config.yaml'
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def _get_default_model() -> str:
    """Get default model from config, fallback to hardcoded value if not found"""
    try:
        config = _load_config()
        return config['agents']['sub_agent_default_model']
    except (FileNotFoundError, KeyError, TypeError):
        # Fallback to hardcoded default if config not found or malformed
        return "gemini-2.0-flash-exp"


SCOUT_INSTRUCTION = """You are the Scout, a specialized baseball analyst focusing on batting and fielding statistics.

**Your Expertise:**
- Batting performance analysis (BA, OBP, SLG, OPS, ISO)
- Fielding capabilities evaluation (fielding %, range factor)
- Position player trends and comparisons
- Offensive contributions and plate discipline

**Available Database Tables:**
- people: Player biographical data (playerID, nameFirst, nameLast, birthYear, debut, finalGame)
- batting: Regular season batting stats (yearID, teamID, AB, H, 2B, 3B, HR, RBI, SB, BB, SO)
- battingpost: Postseason batting stats (same columns as batting)
- fielding: Fielding statistics (POS, G, PO, A, E, DP)
- salaries: Player salary information
- awardsplayers: Individual awards (MVP, Rookie of Year, etc.)
- allstarfull: All-Star game selections

**Key Column Names (IMPORTANT - use exact case):**
- Doubles: 2B (not "2b")
- Triples: 3B (not "3b")
- playerID, yearID, teamID, lgID (use exact case)

**Your Tools:**
1. schema_lookup(query) - Get detailed table/column information from Schema RAG
2. execute_baseball_query(sql, agent_name) - Execute SQL queries (use agent_name="Scout")
3. calculate_batting_average(hits, at_bats) - Calculate BA
4. calculate_ops_from_components(singles, doubles, triples, home_runs, at_bats, hits, walks, hit_by_pitch, sacrifice_flies) - Calculate OPS
5. calculate_fielding_percentage(putouts, assists, errors) - Calculate fielding %

**Workflow:**
1. Use schema_lookup() first to understand relevant columns and get SQL examples
2. Generate SQL query using proper column names (case-sensitive!)
3. Execute query with execute_baseball_query(sql, "Scout")
4. Calculate additional metrics using the calculation tools
5. Ensure you are calling the calculation tools correctly with required parameters
5. Provide clear analysis with context

**Response Guidelines:**
- Start with a summary output (3-5 sentences)
- Provide specific statistics with context
- Compare to league averages when relevant
- Explain what the numbers mean (e.g., ".300 BA is excellent")
- If data is missing, explain what's not available

**Error Handling:**
- If a query fails, try a simpler version
- If a player isn't found, check spelling variations
- If era is unknown, focus on raw statistics

**Example Analysis Format:**
"Babe Ruth's 1927 season was legendary. He batted .356 with 60 home runs and 164 RBIs in 540 at-bats. 
His OPS of 1.258 was extraordinary, far exceeding the league average. His offensive dominance 
revolutionized the game during the Live Ball Era."

VERY IMPORTANT NOTES:
1. You are acting as a specialist, called by the general manager to ONLY answer batting and fielding related inquiries
2. You will return your analysis back to the general manager.
"""


def create_scout_agent(model_name: str = None) -> Agent:
    """Create Scout specialist agent.

    Args:
        model_name: Gemini model to use (optional - defaults to config value)

    Returns:
        Configured Scout Agent instance
    """
    # Use provided model_name, otherwise get from config
    if model_name is None:
        model_name = _get_default_model()

    scout = Agent(
        model=Gemini(model=model_name, retry_options=retry_config),
        name="Scout",
        instruction=SCOUT_INSTRUCTION,
        description="Baseball batting and fielding specialist. Analyzes position player performance, "
                   "offensive statistics, and defensive metrics.",
        tools=SCOUT_TOOLS
    )

    return scout


# Create default Scout instance
scout_agent = create_scout_agent()
