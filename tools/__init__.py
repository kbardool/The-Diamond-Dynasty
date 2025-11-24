"""
Tools Package
Phase 3: Custom Tools Development

Provides pre-built tools for baseball statistics calculation and database access.
"""

from .custom_metrics import (
    OffensiveMetrics,
    PitchingMetrics,
    DefensiveMetrics,
    MetricsCalculator
)

from .era_definitions import (
    BaseballEra,
    EraDefinitions
)

from .league_comparisons import (
    LeagueAverages,
    EraAdjuster
)

from .mcp_tools import (
    MCPDatabaseTools
)

__all__ = [
    # Metrics
    'OffensiveMetrics',
    'PitchingMetrics',
    'DefensiveMetrics',
    'MetricsCalculator',
    
    # Era utilities
    'BaseballEra',
    'EraDefinitions',
    
    # League comparisons
    'LeagueAverages',
    'EraAdjuster',
    
    # Database tools
    'MCPDatabaseTools'
]
