# Phase 4: ADK Multi-Agent Implementation Guide
## The Diamond Dynasty Analyst - Google ADK Version

**Version:** 2.0 (ADK Implementation)  
**Date:** November 25, 2025  
**Phase:** 4 of 6

---

## 🎯 What Changed in Version 2.0

This version **completely reimplements** Phase 4 using **Google Agent Development Kit (ADK)** patterns and APIs instead of direct `google-generativeai` library usage.

### Key Differences from Version 1.0:

| Aspect | Version 1.0 | Version 2.0 (ADK) |
|--------|-------------|-------------------|
| **Framework** | Custom classes with google-generativeai | Google ADK agents and tools |
| **Agent Pattern** | Custom BaseAgent with execute() | ADK Agent with AgentTool pattern |
| **Multi-Agent** | External routing function | Agent-as-Tool (specialists as tools) |
| **Tools** | Manual integration | ADK FunctionTool wrappers |
| **Memory** | Manual state management | ADK Session/State/Memory services |
| **Orchestration** | Custom coordinator logic | Root agent intelligently routes |

---

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [What Was Implemented](#what-was-implemented)
3. [Installation Instructions](#installation-instructions)
4. [Usage Examples](#usage-examples)
5. [ADK Concepts Explained](#adk-concepts-explained)
6. [Troubleshooting Guide](#troubleshooting-guide)
7. [Success Criteria](#success-criteria)
8. [Next Steps](#next-steps)

---

## Architecture Overview

### **Multi-Agent System with Agent-as-Tool Pattern**

```
User Query
    ↓
Runner (Session + Memory Services)
    ↓
Root Agent (BaseballAnalyst)
  │
  ├─ AgentTool(Scout)     → Batting/Fielding specialist
  ├─ AgentTool(Ace)       → Pitching specialist
  ├─ AgentTool(Historian) → Era context specialist
  ├─ FunctionTools        → Custom baseball calculations
  └─ GoogleSearchTool     → Current player information
      │
      ↓ (Root agent decides which specialists to call)
      ↓
  [Sequential Tool Calling]
    Scout → Ace → Historian
      │
      ↓
  Synthesized Response
```

### **Key ADK Components Used:**

1. **Agent** - LLM-powered agents (Scout, Ace, Historian, Root)
2. **AgentTool** - Wraps agents as tools for other agents
3. **FunctionTool** - Wraps Python functions as agent tools
4. **GoogleSearchTool** - Built-in web search capability
5. **SessionService** - Manages conversation threads
6. **MemoryService** - Long-term knowledge storage
7. **Runner** - Orchestrates agent execution with services

---

## What Was Implemented

### 1. **Specialist Agents (LLM Agents)**

#### Scout Agent (`agents_adk/scout_agent.py`)
- **Domain:** Batting and fielding statistics
- **Tables:** 7 (people, batting, battingpost, fielding, salaries, awardsplayers, allstarfull)
- **Tools:**
  - `schema_lookup` - Query Schema RAG
  - `execute_baseball_query` - Run SQL (with table restrictions)
  - `calculate_batting_average` - BA metric
  - `calculate_ops` - OPS metric
  - `calculate_fielding_percentage` - Fielding %

#### Ace Agent (`agents_adk/ace_agent.py`)
- **Domain:** Pitching statistics
- **Tables:** 5 (people, pitching, pitchingpost, salaries, awardsplayers)
- **Tools:**
  - `schema_lookup` - Query Schema RAG
  - `execute_baseball_query` - Run SQL (with table restrictions)
  - `calculate_era` - ERA metric
  - `calculate_whip` - WHIP metric
  - `calculate_fip` - FIP metric

#### Historian Agent (`agents_adk/historian_agent.py`)
- **Domain:** Era context and cross-era comparisons
- **Tables:** All 9 tables
- **Tools:**
  - `schema_lookup` - Query Schema RAG
  - `execute_baseball_query` - Run SQL (all tables)
  - All batting and pitching metrics
  - `get_era_definition` - Era characteristics
  - `calculate_ops_plus` - Era-adjusted OPS
  - `calculate_era_plus` - Era-adjusted ERA
  - `get_league_averages` - League context

### 2. **Root Coordinator Agent**

#### Root Agent (`agents_adk/root_agent.py`)
- **Role:** Query routing and response synthesis
- **Pattern:** Agent-as-Tool (specialists as tools)
- **Tools:**
  - `AgentTool(scout)` - Call Scout for batting/fielding
  - `AgentTool(ace)` - Call Ace for pitching
  - `AgentTool(historian)` - Call Historian for era context
  - `GoogleSearchTool` - Current player information

**How it works:**
1. Analyzes user query
2. Decides which specialist(s) to call
3. Calls specialists sequentially if needed
4. Synthesizes responses into comprehensive answer

### 3. **ADK Custom Tools**

#### File: `agents_adk/adk_tools.py`

All Phase 3 baseball calculation tools wrapped as ADK FunctionTools:

**Schema & Database:**
- `schema_lookup_tool` - Semantic schema search (Schema RAG)
- `database_query_tool` - Safe SQL execution with table access control

**Batting Metrics:**
- `batting_avg_tool` - Batting average
- `ops_tool` - On-base plus slugging

**Pitching Metrics:**
- `era_tool` - Earned run average
- `whip_tool` - Walks + hits per inning
- `fip_tool` - Fielding independent pitching

**Defensive Metrics:**
- `fielding_pct_tool` - Fielding percentage

**Era Context (Historian only):**
- `era_definition_tool` - Get era info
- `ops_plus_tool` - Era-adjusted OPS
- `era_plus_tool` - Era-adjusted ERA
- `league_averages_tool` - League-wide stats

**Tool Collections:**
- `SCOUT_TOOLS` - Tools for Scout agent
- `ACE_TOOLS` - Tools for Ace agent
- `HISTORIAN_TOOLS` - Tools for Historian agent

### 4. **Context Management**

#### File: `context_management/context_manager.py`

**SessionService:**
- `InMemorySessionService` - Conversation thread management
- Stores events chronologically
- Manages session state (temp data)

**MemoryService:**
- `InMemoryMemoryService` - Long-term knowledge
- Cross-session information storage
- Searchable memories

**Callbacks:**
- `auto_save_to_memory` - Automatically persist conversations

**Helpers:**
- `create_runner()` - Factory for creating configured runners
- `run_query()` - Execute single query
- `run_conversation()` - Multi-turn conversation

### 5. **Test Suite**

#### File: `scripts/test_adk_agents.py`

**7 Comprehensive Tests:**
1. Simple batting query → Scout routing
2. Simple pitching query → Ace routing
3. Era comparison → Historian routing
4. Team analysis → Sequential multi-agent (Scout → Ace → Historian)
5. Conversation with memory → Multi-turn
6. Memory across sessions → Cross-session persistence
7. Current player search → Google Search

**Usage:**
```bash
# Run all tests
python scripts/test_adk_agents.py

# Run quick test only
python scripts/test_adk_agents.py --quick

# Run specific test
python scripts/test_adk_agents.py --test 1
```

### 6. **Usage Examples**

#### File: `scripts/example_adk_usage.py`

**5 Practical Examples:**
1. Simple baseball question
2. Cross-era player comparison
3. Comprehensive team analysis
4. Multi-turn conversation
5. Current player information

**Usage:**
```bash
# Run all examples
python scripts/example_adk_usage.py

# Run specific example
python scripts/example_adk_usage.py --example 1
```

---

## Installation Instructions

### Prerequisites

- Python 3.9+
- PostgreSQL with baseball database (from Phase 1)
- Phase 2 Schema RAG (FAISS index)
- Phase 3 custom tools
- Google API key (Gemini 2.0)

### Step 1: Install ADK

```bash
pip install google-adk --break-system-packages
```

### Step 2: Verify Environment

```bash
# Check .env file
cat .env
```

Should contain:
```
GOOGLE_API_KEY=your_api_key_here
DB_HOST=localhost
DB_PORT=5432
DB_NAME=baseball
DB_USER=your_username
DB_PASSWORD=your_password
```

**.env is automatically loaded** when you import the agents package.

### Step 3: Verify Dependencies

```bash
pip list | grep google-adk
pip list | grep google-generativeai
```

Should show:
- `google-adk` >= 1.19.0
- `google-generativeai` >= 0.7.0

### Step 4: Verify Phase 2 Schema RAG

```bash
ls schema_rag/schema_data/faiss_index/
```

Should show:
- `faiss_index.bin`
- `documents.pkl`

If missing, run:
```bash
python scripts/setup_schema_rag.py
```

### Step 5: Quick Verification

```bash
python -c "from agents_adk import root_agent; print('✓ ADK agents ready')"
```

### Step 6: Run Quick Test

```bash
python scripts/test_adk_agents.py --quick
```

Expected output:
```
QUICK TEST - Verify System Working
Query: What were Babe Ruth's home run totals in 1927?
Response: [Analysis of Babe Ruth's 1927 season...]
✓ Quick Test Complete - System is working!
```

---

## Usage Examples

### Example 1: Simple Query

```python
import asyncio
from agents_adk import root_agent
from context_management import create_runner, run_query

async def main():
    # Create runner
    runner = create_runner(
        agent=root_agent,
        app_name="BaseballAnalyst",
        enable_memory=False
    )
    
    # Ask question
    query = "What were Babe Ruth's 1927 batting statistics?"
    response = await run_query(
        runner, 
        query, 
        user_id="user1", 
        session_id="session1"
    )
    
    print(response)

asyncio.run(main())
```

### Example 2: Multi-Turn Conversation

```python
import asyncio
from agents_adk import root_agent
from context_management import create_runner, run_conversation

async def main():
    # Enable memory for conversation continuity
    runner = create_runner(
        agent=root_agent,
        app_name="BaseballAnalyst",
        enable_memory=True
    )
    
    queries = [
        "What were Babe Ruth's home runs in 1927?",
        "How does that compare to the league average?",  # References Ruth
        "What era was that?"  # References 1927
    ]
    
    responses = await run_conversation(
        runner,
        queries,
        user_id="user1",
        session_id="conversation1"
    )
    
    # All three turns remember context
    for i, resp in enumerate(responses, 1):
        print(f"Turn {i}: {resp}\n")

asyncio.run(main())
```

### Example 3: Team Analysis (Sequential Multi-Agent)

```python
import asyncio
from agents_adk import root_agent
from context_management import create_runner, run_query

async def main():
    runner = create_runner(root_agent, "BaseballAnalyst")
    
    # Complex query triggers sequential tool calling:
    # Root → Scout (batting) → Ace (pitching) → Historian (context)
    query = "Analyze the 1927 New York Yankees"
    
    response = await run_query(runner, query, "user1", "team_analysis")
    print(response)
    
    # Response synthesizes insights from all three specialists

asyncio.run(main())
```

### Example 4: Direct Agent Access

```python
from agents_adk import scout_agent, ace_agent, historian_agent
from context_management import create_runner, run_query

# You can also use specialists directly (bypassing root agent)
async def main():
    # Create runner for Scout
    scout_runner = create_runner(scout_agent, "ScoutApp")
    
    # Scout handles batting queries directly
    response = await run_query(
        scout_runner,
        "Pete Rose batting average 1973",
        "user1",
        "scout_session"
    )
    
    print(response)

asyncio.run(main())
```

---

## ADK Concepts Explained

### 1. **Agent vs AgentTool**

**Agent:**
- An LLM-powered entity that can reason and use tools
- Examples: Scout, Ace, Historian, Root

**AgentTool:**
- Wraps an agent to be used AS A TOOL by another agent
- Example: Root agent has `AgentTool(scout)`
- When root calls scout, scout does the work and returns results to root

**Key Difference:**
- **Sub-agent:** Control transfers completely (not used in our system)
- **AgentTool:** Root retains control, scout is just a tool call

### 2. **Session vs State vs Memory**

**Session:**
- A single conversation thread
- Contains events chronologically
- Temporary (resets on app restart with InMemory)

**State (`session.state`):**
- Key-value storage WITHIN a session
- Example: `state['current_player'] = 'Babe Ruth'`
- Shared across tools in same conversation
- Temporary (lost when session ends)

**Memory:**
- Long-term, searchable knowledge
- Persists across multiple sessions
- Example: "User prefers OPS+ over raw OPS"
- Stored even after app restart (with persistent backend)

**Our Implementation:**
- Schema RAG: Static database schema (separate system)
- Memory Bank: User preferences, past queries (dynamic)
- Both coexist and complement each other

### 3. **Sequential Tool Calling**

When root agent receives: "Analyze the 1927 Yankees"

**Execution flow:**
1. Root analyzes query → decides comprehensive analysis needed
2. Root calls `AgentTool(scout)` → Scout analyzes batting
3. Scout returns batting insights to root
4. Root calls `AgentTool(ace)` → Ace analyzes pitching
5. Ace returns pitching insights to root
6. Root calls `AgentTool(historian)` → Historian adds era context
7. Historian returns context to root
8. Root synthesizes all three responses → Presents to user

This is **sequential** - each specialist completes before the next is called.

### 4. **FunctionTool vs Built-in Tools**

**FunctionTool:**
- Wraps custom Python functions
- Example: `FunctionTool(func=calculate_batting_average)`
- We use this for Phase 3 baseball calculations

**Built-in Tools:**
- Provided by ADK (no custom code needed)
- Example: `GoogleSearchTool` for web search
- Limitation: Only ONE built-in tool per agent (with exceptions)
- Workaround: `GoogleSearchTool(bypass_multi_tools_limit=True)`

### 5. **Runner and Services**

**Runner:**
- Orchestrates agent execution
- Manages conversation flow
- Connects agents to services

**SessionService:**
- Manages conversation threads
- Stores events and state

**MemoryService:**
- Manages long-term knowledge
- Enables cross-session recall

**How they work together:**
```python
runner = Runner(
    agent=root_agent,
    app_name="BaseballAnalyst",
    session_service=InMemorySessionService(),  # Conversations
    memory_service=InMemoryMemoryService()     # Long-term memory
)
```

---

## Troubleshooting Guide

### Issue 1: Module Not Found - google.adk

**Symptoms:**
```
ModuleNotFoundError: No module named 'google.adk'
```

**Solution:**
```bash
pip install google-adk --break-system-packages
pip list | grep google-adk  # Verify installation
```

### Issue 2: GOOGLE_API_KEY Not Found

**Symptoms:**
```
WARNING: GOOGLE_API_KEY not found in environment!
```

**Solution:**
1. Check `.env` file exists:
   ```bash
   ls -la .env
   ```

2. Verify API key is in `.env`:
   ```bash
   cat .env | grep GOOGLE_API_KEY
   ```

3. If missing, add it:
   ```bash
   echo "GOOGLE_API_KEY=your_key_here" >> .env
   ```

4. Restart Python session (`.env` loads on import)

### Issue 3: Schema RAG Not Found

**Symptoms:**
```
FileNotFoundError: faiss_index.bin not found
```

**Solution:**
```bash
# Check if index exists
ls schema_rag/schema_data/faiss_index/

# If missing, rebuild
python scripts/setup_schema_rag.py
```

### Issue 4: Database Connection Failed

**Symptoms:**
```
psycopg2.OperationalError: could not connect to server
```

**Solution:**
```bash
# Check PostgreSQL is running
pg_isready -h localhost -p 5432

# Verify credentials in .env
cat .env | grep DB_

# Test connection
python scripts/verify_database.py
```

### Issue 5: Agent Tool Not Found

**Symptoms:**
```
TypeError: AgentTool() missing required argument
```

**Solution:**
```python
# Correct import
from google.adk.tools.agent_tool import AgentTool

# Correct usage
tools=[AgentTool(agent=scout_agent)]
```

### Issue 6: Google Search Tool Issues

**Symptoms:**
```
Error: Can't use multiple tools with google_search
```

**Solution:**
```python
# Use workaround parameter
from google.adk.tools import GoogleSearchTool

google_search = GoogleSearchTool(bypass_multi_tools_limit=True)

# Then use in agent
tools=[..., google_search]
```

### Issue 7: Async Event Loop Error

**Symptoms:**
```
RuntimeError: asyncio.run() cannot be called from a running event loop
```

**Solution:**
```python
# In Jupyter/Colab, use await directly:
await run_query(...)

# In scripts, use asyncio.run():
asyncio.run(main())
```

### Issue 8: Memory Not Persisting

**Symptoms:**
Memory seems to reset between runs

**Solution:**
```python
# InMemoryMemoryService is temporary by design
# For persistence, will upgrade to VertexAiMemoryBankService in Phase 5

# For now, verify auto-save is enabled:
runner = create_runner(
    agent=root_agent,
    app_name="App",
    enable_memory=True,
    enable_auto_save=True  # Important!
)
```

### Issue 9: Import Errors

**Symptoms:**
```
ImportError: cannot import name 'X' from 'agents_adk'
```

**Solution:**
```bash
# Verify you're in project directory
pwd  # Should be .../agentic-project

# Check __init__.py exists
cat agents_adk/__init__.py

# Verify Python path
python -c "import sys; print(sys.path)"

# Try explicit path
import sys
sys.path.insert(0, '/path/to/agentic-project')
from agents_adk import root_agent
```

### Issue 10: Agent Doesn't Call Specialist

**Symptoms:**
Root agent answers directly instead of calling specialist

**Solution:**
This is normal LLM behavior. The agent decides when to use tools.

**Ways to encourage tool usage:**
1. Be specific in instructions: "Use the Scout tool for this"
2. Phrase query to clearly require specialist: "What were the exact batting stats..."
3. Complex queries more likely to trigger tool use

---

## Success Criteria

✅ **All 10 criteria must be met:**

1. **✓ ADK Agent Framework**
   - All agents use `Agent` class from ADK
   - Proper model configuration (Gemini 2.0 Flash)
   - Instructions define behavior

2. **✓ Multi-Agent Coordination**
   - Root agent coordinates three specialists
   - Agent-as-Tool pattern implemented
   - Sequential tool calling works

3. **✓ Custom Tools Integration**
   - Phase 3 tools wrapped as FunctionTools
   - All 50+ baseball calculations accessible
   - Tools properly registered with agents

4. **✓ Built-in Tools**
   - GoogleSearchTool configured and working
   - Workaround parameter used
   - Current player queries functional

5. **✓ Session Management**
   - InMemorySessionService operational
   - Events stored chronologically
   - Conversation history maintained

6. **✓ Memory Management**
   - InMemoryMemoryService operational
   - Auto-save callback working
   - Cross-session retrieval functional

7. **✓ Schema RAG Integration**
   - schema_lookup tool works
   - Phase 2 FAISS index accessible
   - Semantic search returns relevant tables

8. **✓ Table Access Control**
   - Scout restricted to 7 tables
   - Ace restricted to 5 tables
   - Historian has all 9 tables
   - Violations caught

9. **✓ Comprehensive Testing**
   - 7 test scenarios pass
   - Individual agents tested
   - Multi-agent coordination tested
   - Memory persistence tested

10. **✓ Documentation**
    - Complete ADK guide
    - Usage examples
    - Troubleshooting section
    - API concepts explained

---

## Next Steps

### Phase 5: Advanced Orchestration

**Planned Enhancements:**
1. **Production Memory:** Upgrade to `VertexAiMemoryBankService`
   - Persistent cloud storage
   - Semantic search (not keyword)
   - LLM-powered consolidation

2. **Advanced Workflows:**
   - Conditional routing based on query type
   - Error recovery and retry logic
   - Query decomposition for complex questions

3. **Context Compaction:**
   - Automatic summarization of long conversations
   - Token optimization
   - Configurable compaction intervals

4. **Enhanced Error Handling:**
   - Graceful degradation
   - Alternative agent selection
   - User-friendly error messages

5. **Performance Optimization:**
   - Response caching
   - Parallel tool execution (where possible)
   - Database query optimization

### Phase 6: Production Readiness

1. Deployment configuration
2. Monitoring and observability
3. Rate limiting and quotas
4. User authentication
5. API endpoints
6. Web interface

---

## API Reference

### Agents

```python
from agents_adk import scout_agent, ace_agent, historian_agent, root_agent

# All agents share this interface (via ADK)
# Use with create_runner() and run_query()
```

### Context Management

```python
from context_management import (
    create_runner,        # Create configured runner
    run_query,           # Execute single query
    run_conversation,    # Multi-turn conversation
    create_session_service,
    create_memory_service,
    auto_save_to_memory
)
```

### Tools

```python
from agents_adk.adk_tools import (
    SCOUT_TOOLS,         # Tools for Scout
    ACE_TOOLS,           # Tools for Ace
    HISTORIAN_TOOLS,     # Tools for Historian
    schema_lookup_tool,
    database_query_tool,
    # ... and all metric tools
)
```

---

## Project Structure

```
agentic-project/
├── agents_adk/               # NEW: ADK agent implementations
│   ├── __init__.py
│   ├── adk_tools.py         # FunctionTool wrappers
│   ├── scout_agent.py       # Scout specialist
│   ├── ace_agent.py         # Ace specialist
│   ├── historian_agent.py   # Historian specialist
│   └── root_agent.py        # Root coordinator
│
├── context_management/       # NEW: Session/Memory management
│   ├── __init__.py
│   └── context_manager.py   # SessionService, MemoryService helpers
│
├── scripts/
│   ├── test_adk_agents.py   # NEW: Comprehensive ADK tests
│   ├── example_adk_usage.py # NEW: Usage examples
│   └── ... (Phase 1-3 scripts)
│
├── schema_rag/               # Existing (unchanged)
├── tools/                    # Existing (Phase 3, unchanged)
├── config/                   # Existing (unchanged)
└── requirements.txt          # Updated with google-adk
```

---

## Comparison: Version 1.0 vs 2.0

| Feature | Version 1.0 | Version 2.0 (ADK) |
|---------|-------------|-------------------|
| Agent Framework | Custom BaseAgent | ADK Agent |
| Tool Pattern | Manual integration | FunctionTool + AgentTool |
| Multi-Agent | External classifier | Agent-as-Tool pattern |
| Memory | Manual | ADK SessionService + MemoryService |
| Routing | Python function | Root agent LLM decides |
| Sequential Execution | Custom logic | Natural tool calling |
| Error Handling | Custom try/catch | ADK framework + custom |
| Testing Complexity | High | Medium (ADK handles plumbing) |
| Production Ready | Partial | Yes (with Phase 5 upgrades) |
| Code Volume | ~1,800 lines | ~1,200 lines |
| Maintainability | Custom patterns | Standard ADK patterns |

---

## Summary

**Phase 4 ADK Implementation successfully delivers:**

✅ Multi-agent system using Google ADK  
✅ Agent-as-Tool pattern (specialists as tools)  
✅ Custom tools (Phase 3 wrapped as FunctionTools)  
✅ Built-in tools (GoogleSearchTool)  
✅ Session and Memory management  
✅ Schema RAG integration  
✅ Comprehensive testing (7 test scenarios)  
✅ Production-ready architecture  
✅ Complete documentation  

**Ready for Phase 5:** Advanced orchestration, production memory services, and enhanced workflows.

---

**For questions or issues, refer to the Troubleshooting Guide or review the test scripts for working examples.**
