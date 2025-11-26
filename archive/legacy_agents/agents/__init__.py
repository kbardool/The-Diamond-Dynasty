"""
Agents Package
Phase 4: Sub-Agent Implementation

Provides three specialized baseball analysis agents:
- Scout: Batting and fielding specialist
- Ace: Pitching specialist
- Historian: Era context and analytics specialist

The package automatically loads environment variables from .env file
in the project root, making API keys and database credentials available
to all agents.
"""

import os
from pathlib import Path

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    
    # Try to load .env from project root
    env_path = Path(__file__).parent.parent / '.env'
    if env_path.exists():
        load_dotenv(dotenv_path=env_path)
    else:
        # Try loading from current directory
        load_dotenv()
    
except ImportError:
    # python-dotenv not installed, assume environment variables are set
    # This is fine for production where env vars are set directly
    pass

# Verify API key is available (warn but don't fail)
if not os.getenv('GOOGLE_API_KEY'):
    import warnings
    warnings.warn(
        "\n" + "="*70 + "\n"
        "WARNING: GOOGLE_API_KEY not found in environment!\n"
        "\n"
        "The agents require a Google API key to function.\n"
        "\n"
        "To fix this:\n"
        "1. Create/edit .env file in project root\n"
        "2. Add: GOOGLE_API_KEY=your_api_key_here\n"
        "3. Restart Python session\n"
        "\n"
        "Or set as environment variable:\n"
        "   export GOOGLE_API_KEY=your_api_key_here\n"
        + "="*70,
        UserWarning,
        stacklevel=2
    )

from .base_agent import BaseAgent, AgentResponse
from .scout_agent import ScoutAgent
from .ace_agent import AceAgent
from .historian_agent import HistorianAgent

__all__ = [
    'BaseAgent',
    'AgentResponse',
    'ScoutAgent',
    'AceAgent',
    'HistorianAgent'
]
