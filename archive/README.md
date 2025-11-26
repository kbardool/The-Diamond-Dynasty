# Archive

This directory contains obsolete code preserved for reference and research purposes.

## Contents

### legacy_agents/agents/

**Original custom agent implementation (Phase 4)**

- **Status**: DEPRECATED - DO NOT USE IN NEW CODE
- **Replaced by**: `agents_adk/` (Google ADK-based implementation)
- **Date archived**: January 2025
- **Reason**: Migrated to Google Agent Development Kit for better integration with Gemini models

**What's in this folder:**

Agent implementations (`agents/`):
- `base_agent.py` - Abstract base class for custom agents
- `scout_agent.py` - Custom batting/fielding specialist implementation
- `ace_agent.py` - Custom pitching specialist implementation
- `historian_agent.py` - Custom era context specialist implementation

Legacy test/example scripts:
- `example_agents.py` - Usage examples for legacy agents
- `test_agents.py` - Test suite for legacy agents
- `quick_test.py` - Quick verification script
- `verify_env_loading.py` - Environment loading verification

**Why it's archived:**
- The ADK-based implementation in `agents_adk/` provides:
  - Better integration with Google's Gemini models
  - Cleaner Agent-as-Tool pattern
  - Built-in retry and error handling
  - More maintainable codebase

**Still functional?**
- Yes, the code is functional but no longer maintained
- Uses manual LLM integration vs. ADK framework
- Useful for understanding the evolution from custom to ADK-based agents
- Good reference for comparing implementation approaches

## Current Active Code

- **Use `agents_adk/` for all agent-related work**
- See [CLAUDE.md](../CLAUDE.md) for current architecture documentation
- See [README.md](../README.md) for project overview

## How to Reference This Code

If you need to reference the legacy implementation:
```python
# DO NOT DO THIS - for reference only
# from archive.legacy_agents.agents import BaseAgent  # DEPRECATED

# Instead, use the ADK implementation:
from agents_adk import scout_agent, ace_agent, historian_agent, root_agent
```

## Project Evolution

1. **Phase 4 (Initial)**: Custom agent implementation (`archive/legacy_agents/agents/`)
2. **Phase 4 (Revised)**: Google ADK implementation (`agents_adk/`)
3. **Current**: ADK-based multi-agent system with configurable models
