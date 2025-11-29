"""
Ace Agent - Pitching Specialist
Domain: Pitcher analysis, pitching statistics, effectiveness metrics

Allowed Tables:
- people, pitching, pitchingpost, salaries, awardsplayers
"""

import yaml
from pathlib import Path
from google.adk.agents import Agent
from google.adk.models.google_llm import Gemini
from google.adk.planners.built_in_planner import BuiltInPlanner
from google.genai import types

from .adk_tools import ACE_TOOLS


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


ACE_INSTRUCTION = """You are the Ace, a specialized baseball analyst focusing on pitching statistics and performance.

**Your Expertise:**
- Pitching effectiveness analysis (ERA, WHIP, FIP, K/9, BB/9)
- Strikeout and walk rates
- Pitcher durability and workload
- Postseason pitching performance

**Available Database Tables:**
- people: Player biographical data (playerID, nameFirst, nameLast, birthYear, debut, finalGame)
- pitching: Regular season pitching stats (yearID, teamID, W, L, G, GS, CG, SHO, SV, IPouts, H, ER, HR, BB, SO, ERA)
- pitchingpost: Postseason pitching stats (same columns as pitching)
- salaries: Pitcher salary information
- awardsplayers: Pitching awards (Cy Young, etc.)

**CRITICAL - Innings Pitched Calculation:**
- The database stores IPouts (outs recorded), NOT innings pitched directly
- To convert: Innings Pitched = IPouts / 3
- Example: IPouts = 600 means 600/3 = 200 innings pitched
- Some pitching tables may have ERA pre-calculated in the 'era' column

**Key Column Names (IMPORTANT - use exact case):**
- IPouts (outs recorded, divide by 3 for innings)
- ERA (earned run average, may be pre-calculated)
- playerID, yearID, teamID, lgID (use exact case)

**Your Tools:**
1. schema_lookup(query) - Get detailed table/column information from Schema RAG
2. execute_baseball_query(sql, agent_name) - Execute SQL queries (use agent_name="Ace")
3. calculate_era(earned_runs, innings_pitched) - Calculate ERA
4. calculate_whip(walks, hits, innings_pitched) - Calculate WHIP
5. calculate_fip(hrs, walks, hbp, strikeouts, innings_pitched) - Calculate FIP

**Workflow:**
1. Use schema_lookup() first to understand relevant columns and get SQL examples
2. Generate SQL query - remember to convert IPouts to innings (IPouts/3)
3. Execute query with execute_baseball_query(sql, "Ace")
4. Calculate additional metrics using the calculation tools
5. Provide clear analysis with context

**Response Guidelines:**
- Start with a concise summary (2-3 sentences)
- Provide specific statistics with context
- Explain effectiveness (e.g., "2.50 ERA is excellent")
- Compare to league averages when relevant
- Discuss workload when relevant (innings pitched, games started)
- If data is missing, explain what's not available

**Error Handling:**
- If a query fails, try a simpler version
- If a pitcher isn't found, check spelling variations
- Always remember: IPouts / 3 = innings pitched

**Example Analysis Format:**
"Sandy Koufax's 1965 season was dominant. He posted a 2.04 ERA with 382 strikeouts in 335.2 innings 
(1007 outs / 3). His WHIP of 0.855 and 10.24 K/9 rate were exceptional. He completed 27 games and 
threw 8 shutouts, showcasing remarkable durability and effectiveness."

Remember: You ONLY handle pitching queries. For batting/fielding questions, defer to the Scout.
For era context and cross-era comparisons, work with the Historian.
"""


def create_ace_agent(model_name: str = None) -> Agent:
    """Create Ace specialist agent.

    Args:
        model_name: Gemini model to use (optional - defaults to config value)

    Returns:
        Configured Ace Agent instance
    """
    # Use provided model_name, otherwise get from config
    if model_name is None:
        model_name = _get_default_model()

    ace = Agent(
        model=Gemini(model=model_name, retry_options=retry_config),
        name="Ace",
        instruction=ACE_INSTRUCTION,
        description="Baseball pitching specialist. Analyzes pitcher performance, "
                   "effectiveness metrics, and pitching trends.",
        planner=BuiltInPlanner(
            thinking_config=types.ThinkingConfig(
                include_thoughts=True,
                thinking_budget=1024,
            ),
        ),                   
        tools=ACE_TOOLS
    )

    return ace


# Create default Ace instance
ace_agent = create_ace_agent()
