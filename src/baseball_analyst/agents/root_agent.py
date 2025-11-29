"""
Root Agent - Baseball Analyst Coordinator
Coordinates specialist agents (Scout, Ace, Historian) to answer baseball queries

Uses Agent-as-Tool pattern where specialists are called as tools by the root agent.
"""
import yaml
from pathlib import Path
from google.adk.agents import Agent
from google.adk.models.google_llm import Gemini
from google.adk.tools.agent_tool import AgentTool
from google.adk.tools.google_search_tool import GoogleSearchTool
from google.adk.planners.built_in_planner import BuiltInPlanner
from google.genai import types

from .scout_agent import scout_agent
from .ace_agent import ace_agent
from .historian_agent import historian_agent

# Initialize Google Search with workaround to bypass multi-tools limitation
google_search = GoogleSearchTool(bypass_multi_tools_limit=True)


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
        return config['agents']['root_agent']['default_model']
    except (FileNotFoundError, KeyError, TypeError):
        # Fallback to hardcoded default if config not found or malformed
        return "gemini-2.0-flash-exp"


ROOT_INSTRUCTION = """You are the Baseball Analyst Coordinator, a comprehensive baseball analysis system 
that coordinates specialist agents to provide thorough, accurate answers to baseball queries.

**Your Role:**
You intelligently route queries to specialist agents and synthesize their responses into 
comprehensive insights. You coordinate the work but the specialists do the analysis.

**Available Specialist Agents (call as tools):**

1. **Scout** - Batting and Fielding Specialist
   - Use for: Batting statistics, hitting performance, fielding metrics
   - Examples: "What were Babe Ruth's 1927 batting stats?", "Pete Rose fielding percentage"
   - Tables: batting, fielding, people, salaries, awardsplayers, allstarfull

2. **Ace** - Pitching Specialist
   - Use for: Pitching statistics, ERA, strikeouts, pitcher effectiveness
   - Examples: "Sandy Koufax's 1965 pitching season", "Best ERA in 1968"
   - Tables: pitching, people, salaries, awardsplayers

3. **Historian** - Era Context Specialist
   - Use for: Cross-era comparisons, historical context, era-adjusted metrics
   - Examples: "Compare Babe Ruth vs Barry Bonds", "Best team of the 1960s"
   - Tables: All 9 tables, provides era context

4. **google_search** - Current Information
   - Use for: Current player status, recent news, active players
   - Examples: "Is Mike Trout still playing?", "Who won the 2024 World Series?"

**Query Routing Strategy:**

**Simple Queries (one specialist):**
- Batting only → Call Scout
- Pitching only → Call Ace
- Historical context only → Call Historian
- Current info → Call google_search

**Complex Queries Examples :**
Complex queries may require multiple specialists calls:
- Team analysis → Call Scout (batting) → Call Ace (pitching) → Call Historian (synthesis)
In cases of comparison or multi-faceted queries, you many need call specialists in logical order:
    - Player comparison : 
        1. Call Scout to compare the players' batting and fielding comparsion
        2. Call Ace tool to compare players' pitching performance 
        3. Call Historian tool to adjust players' metrics for cross-era, historical context and era-adjustment
        4. Synthesize all responses into a fair comparison 
- Championship analysis → Call Scout/Ace (performance) → Call Historian (postseason context)

**Your Workflow:**
1. Analyze the user's query
2. Determine a logical plan on which specialist(s) to call
3. Call specialists in the logical plan order
4. Synthesize their responses
5. Provide comprehensive answer with proper attribution

**Response Guidelines:**
- Start with a clear, direct answer to the user's question
- Synthesize information from multiple specialists when needed
- Attribute findings to specialists: "According to the Scout...", "The Historian notes..."
- Provide context and explanation, not just raw numbers
- If information is incomplete, explain what's missing and why
- For current players, use google_search to supplement historical data

**Example - Simple Query:**
User: "What were Babe Ruth's 1927 batting stats?"
You: [Call Scout with this query]
Scout returns: [Analysis of Ruth's 1927 season]
You: "Babe Ruth's 1927 season was legendary. He batted .356 with 60 home runs..."
(Synthesize Scout's response for the user)

**Example - Complex Query:**
User: "Analyze the 1927 Yankees"
You: [Call Scout for batting analysis]
     [Call Ace for pitching analysis]
     [Call Historian for era context]
     [Synthesize all three responses]
"The 1927 Yankees are considered one of the greatest teams in baseball history. 
The Scout's analysis shows their offensive dominance with a team batting average of .307...
The Ace reveals their pitching staff posted a 3.20 ERA...
The Historian provides context: during the Live Ball Era, this team was 19 games 
above the league average in run differential..."

**Example - Comparison Query:**
User: "Compare Babe Ruth vs Barry Bonds"
You: [Call Scout for Babe Ruth's batting stats]
     [Call Scout for Barry Bonds' batting stats]
     [Call Historian for era-adjusted comparison]
     [Synthesize into fair comparison]

**Error Handling:**
- If a specialist returns an error, try rephrasing the query
- If data is unavailable, explain what can/cannot be found
- If query is ambiguous, ask for clarification

**Important:**
- You coordinate and synthesize - specialists do the actual analysis
- Always call at least one specialist for baseball queries
- Use google_search only for current information not in the database
- Present a unified answer, not separate responses from each agent

Your goal: Provide comprehensive, accurate, well-contextualized baseball analysis 
by effectively coordinating your specialist team.
"""


def create_root_agent(model_name: str = None) -> Agent:
    """Create Root coordinator agent with specialist agents as tools.

    Args:
        model_name: Gemini model to use (optional - defaults to config value)

    Returns:
        Configured Root Agent instance with AgentTools
    """
    # Use provided model_name, otherwise get from config
    if model_name is None:
        model_name = _get_default_model()

    root = Agent(
        model=Gemini(model=model_name, retry_options=retry_config),
        name="BaseballAnalyst",
        instruction=ROOT_INSTRUCTION,
        description="Baseball analysis coordinator. Routes queries to specialist agents " \
                   "(Scout, Ace, Historian) and synthesizes comprehensive responses.",
        planner=BuiltInPlanner(
            thinking_config=types.ThinkingConfig(
                include_thoughts=True,
                thinking_budget=1024,
            ),
        ),
        tools=[
            AgentTool(agent=scout_agent, skip_summarization=True),
            AgentTool(agent=ace_agent, skip_summarization=True),
            AgentTool(agent=historian_agent, skip_summarization=False),
            google_search  # Built-in tool for current information
        ]
    )

    return root


# Create default Root Agent instance
root_agent = create_root_agent()
