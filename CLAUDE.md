# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**The Diamond Dynasty Analyst** is a multi-agent AI system for analyzing baseball history using the Lahman Database (1871-2024). It uses a Hub-and-Spoke architecture with a Root Agent coordinating three specialized agents.

- **Tech Stack**: Python 3.12+, Google Agent Development Kit (ADK), Gemini 2.0 Flash, PostgreSQL 18, FAISS
- **Database**: Lahman Baseball Database with 11 tables (people, batting, pitching, fielding, teams, salaries, awardsplayers, allstarfull, seriespost, battingpost, pitchingpost)
- **Architecture**: Multi-agent system with Root Agent orchestrating Scout, Ace, and Historian specialist agents

## Common Development Commands

### Environment Setup
```bash
# Initial setup
./scripts/setup_phase1.sh

# Activate virtual environment
source venv/bin/activate

# Install in editable mode (modern approach)
pip install -e .

# Install with dev dependencies
pip install -e ".[dev]"

# Traditional install
pip install -r requirements.txt
```

### Configuration
```bash
# Copy and configure environment
cp .env.example .env
# Edit .env to add GOOGLE_API_KEY, DB_USER, DB_PASSWORD

# Main config file
nano config/config.yaml
```

### Testing and Verification
```bash
# Verify database connection and tables
python scripts/verify_database.py

# Test Schema RAG system
python scripts/test_schema_rag.py

# Test custom metrics tools
python scripts/test_custom_tools.py

# Test individual agents
python scripts/test_agents.py

# Test ADK-based agents (full system)
python scripts/test_adk_agents.py

# Quick connectivity test
python scripts/connectivity_test.py
```

### Running the System
```bash
# Example usage with ADK agents
python scripts/example_adk_usage.py

# Example with custom agents
python scripts/example_agents.py
```

### Code Quality
```bash
# Format code (Black)
black --line-length 100 .

# Type checking (mypy)
mypy .

# Run tests (pytest)
pytest

# Run tests with coverage
pytest --cov=. --cov-report=html --cov-report=term
```

## Architecture

### Hub-and-Spoke Multi-Agent System

The system uses **Agent-as-Tool** pattern where specialist agents are called as tools by the Root Agent:

```
Root Agent ("BaseballAnalyst")
    ├── Scout Agent (batting/fielding specialist)
    ├── Ace Agent (pitching specialist)
    ├── Historian Agent (era context specialist)
    └── Google Search (current information)
```

### Agent Implementation

The project uses **Google Agent Development Kit (ADK)** for all agent implementations:

- **`agents_adk/`** - Google Agent Development Kit implementation (ACTIVE)
  - Uses Google ADK's `Agent` class and `AgentTool` pattern
  - Cleaner integration with Gemini models
  - Located in [agents_adk/](agents_adk/)
  - **Main entry point**: [agents_adk/root_agent.py](agents_adk/root_agent.py)

**Note**: The legacy custom agent implementation has been archived to [archive/legacy_agents/](archive/legacy_agents/) for reference. Use only the ADK implementation for all new development.

### Agent Responsibilities

**Root Agent** ([agents_adk/root_agent.py](agents_adk/root_agent.py))
- Orchestrates queries across specialist agents
- Routes questions to appropriate specialists
- Synthesizes responses from multiple agents
- No direct database access - delegates to specialists

**Scout Agent** ([agents_adk/scout_agent.py](agents_adk/scout_agent.py))
- Batting and fielding statistics
- Allowed tables: `people`, `batting`, `battingpost`, `fielding`, `salaries`, `awardsplayers`, `allstarfull`
- Uses offensive and defensive metrics tools

**Ace Agent** ([agents_adk/ace_agent.py](agents_adk/ace_agent.py))
- Pitching statistics
- Allowed tables: `people`, `pitching`, `pitchingpost`, `salaries`, `awardsplayers`
- Uses pitching metrics tools

**Historian Agent** ([agents_adk/historian_agent.py](agents_adk/historian_agent.py))
- Era context and cross-era comparisons
- Access to all 9 core tables plus postseason tables
- Provides era-adjusted metrics (OPS+, ERA+)
- Defines baseball eras: Deadball (1900-1919), Live Ball (1920-1945), Integration (1947-1960), Expansion (1961-1976), Free Agency (1977-1993), Steroid (1994-2005), Modern (2006-2024)

### Key Components

**Schema RAG** ([schema_rag/schema_vectorstore.py](schema_rag/schema_vectorstore.py))
- FAISS-based vector store for semantic schema search
- Enables natural language queries about database structure
- Uses `sentence-transformers/all-MiniLM-L6-v2` for embeddings
- Stores schema documentation in [schema_rag/schema_data/](schema_rag/schema_data/)

**Custom Tools** ([tools/](tools/))
- [custom_metrics.py](tools/custom_metrics.py) - Baseball metrics calculators (OPS, ERA, WHIP, FIP, etc.)
- [era_definitions.py](tools/era_definitions.py) - Baseball era definitions and classifications
- [league_comparisons.py](tools/league_comparisons.py) - League comparison utilities
- [mcp_tools.py](tools/mcp_tools.py) - Database access via Model Context Protocol

**Context Management** ([context_management/](context_management/))
- Manages conversation history (3 turns by default)
- Handles context compaction when thresholds exceeded
- Configurable via `config/config.yaml`

## Configuration

All configuration is centralized in [config/config.yaml](config/config.yaml):

### Important Settings

- **LLM Model**: `gemini-2.0-flash-exp` (configurable)
- **Temperature**: 0.1 (low for consistent answers)
- **Max Tokens**: 8192
- **Sub-Agent Timeout**: 30 seconds
- **Context Compaction**: Triggered at 10,000 tokens or 200 rows
- **Conversation Memory**: 3 turns
- **Schema RAG Top-K**: 3 results

### Table Access Restrictions

Agents have restricted table access defined in [config/config.yaml](config/config.yaml):
- Scout: 7 tables (batting/fielding focus)
- Ace: 5 tables (pitching focus)
- Historian: 11 tables (full database access)

This ensures agents stay within their domain expertise.

## Database Integration

### Lahman Database Schema

The system uses 11 core tables:
- **Player data**: `people`
- **Performance**: `batting`, `pitching`, `fielding`
- **Postseason**: `battingpost`, `pitchingpost`, `seriespost`
- **Context**: `teams`, `salaries`, `awardsplayers`, `allstarfull`

### Important Database Notes

**IPOuts Convention**: The Lahman database stores innings pitched as "outs recorded" (IPOuts):
- 3 outs = 1 inning
- Convert using `PitchingMetrics.convert_ipouts_to_innings()` in [tools/custom_metrics.py](tools/custom_metrics.py)
- Example: 600 IPOuts = 200.0 innings

**Column Name Case**: All Lahman column names use lowercase in PostgreSQL (e.g., `playerid`, `yearid`, not `playerId`, `yearID`)

**Player IDs**: Use `playerid` (e.g., "ruthba01") to join across tables

## Development Patterns

### Agent Response Structure

All agents return structured responses:
```python
{
    "status": "success" | "error" | "partial",
    "agent": "Scout" | "Ace" | "Historian",
    "executive_summary": "2-3 sentence summary",
    "key_findings": {},  # Structured data
    "supporting_evidence": {},  # SQL queries, raw data
    "metadata": {}  # Execution time, tokens, etc.
}
```

See [BaseAgent](agents/base_agent.py) for the response helper methods.

### Using Custom Metrics

Import and use the metrics calculator:
```python
from tools.custom_metrics import MetricsCalculator, PitchingMetrics

calc = MetricsCalculator()
ops = calc.calculate('ops', obp=0.350, slg=0.500)

# Convert IPOuts to innings
innings = PitchingMetrics.convert_ipouts_to_innings(ipouts=600)  # Returns 200.0
```

### Schema RAG Queries

Schema RAG helps agents understand table structure:
```python
from schema_rag import SchemaQueryInterface

schema = SchemaQueryInterface()
results = schema.query("How do I find a player's batting average?")
```

### ADK Agent Tools Pattern

When creating ADK agents, use `AgentTool` to wrap sub-agents:
```python
from google.adk.agents import Agent
from google.adk.tools.agent_tool import AgentTool

root = Agent(
    model=Gemini(model="gemini-2.0-flash-exp"),
    tools=[
        AgentTool(agent=scout_agent, skip_summarization=True),
        AgentTool(agent=ace_agent),
    ]
)
```

The `skip_summarization` parameter controls whether the Root Agent receives raw or summarized responses from specialists.

## Error Handling

### Common Issues

1. **IPOuts Confusion**: Always convert IPOuts to innings using `convert_ipouts_to_innings()`
2. **Column Case**: Use lowercase column names (`playerid`, not `playerId`)
3. **Empty Results**: Agents should return `_create_empty_result_response()` rather than error
4. **Table Access**: Validate table access using `_validate_table_access()` in BaseAgent

### Logging

Logs are written to [logs/baseball_poc.log](logs/baseball_poc.log)
- Set level in [config/config.yaml](config/config.yaml) (`DEBUG`, `INFO`, `ERROR`)
- Logs include: agent decisions, SQL queries, token usage, errors, execution time

## Testing Strategy

### Unit Tests
Test individual metrics and tools using [scripts/test_custom_tools.py](scripts/test_custom_tools.py)

### Integration Tests
- Schema RAG: [scripts/test_schema_rag.py](scripts/test_schema_rag.py)
- Agents: [scripts/test_agents.py](scripts/test_agents.py)
- Full ADK system: [scripts/test_adk_agents.py](scripts/test_adk_agents.py)

### Database Verification
Always run [scripts/verify_database.py](scripts/verify_database.py) before testing to ensure all 11 tables are accessible.

## Project Phases

This is a phased implementation project:
- ✅ Phase 1: Foundation Setup (environment, config, database)
- ✅ Phase 2: Schema RAG Implementation (FAISS vector store)
- ✅ Phase 3: Custom Tools Development (metrics calculators)
- ✅ Phase 4: Sub-Agent Implementation (Scout, Ace, Historian)
- ⏭️ Phase 5: Root Agent and Orchestration (in progress)
- ⏭️ Phase 6: Context Management and Memory

See phase guides: [PHASE_2_GUIDE.md](PHASE_2_GUIDE.md), [PHASE_3_GUIDE.md](PHASE_3_GUIDE.md), [PHASE_4_GUIDE.md](PHASE_4_GUIDE.md), [PHASE_4_GUIDE_ADK.md](PHASE_4_GUIDE_ADK.md)

## Important Files

- [config/config.yaml](config/config.yaml) - Central configuration
- [.env](.env) - Environment variables (API keys, credentials)
- [requirements.txt](requirements.txt) - Python dependencies
- [pyproject.toml](pyproject.toml) - Modern Python project config
- [README.md](README.md) - Full project documentation
- [QUICKSTART.md](QUICKSTART.md) - 5-minute setup guide
