"""
Pytest configuration and shared fixtures for Baseball Analyst tests.
"""

import pytest
import os
from pathlib import Path

# Add src to path for imports
import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


@pytest.fixture(scope="session")
def project_root():
    """Return the project root directory."""
    return Path(__file__).parent.parent


@pytest.fixture(scope="session")
def config_file(project_root):
    """Return the path to the config file."""
    return project_root / "src" / "baseball_analyst" / "config" / "config.yaml"


@pytest.fixture
def sample_player_data():
    """Sample player data for testing."""
    return {
        "playerid": "ruthba01",
        "namefirst": "Babe",
        "namelast": "Ruth",
        "yearid": 1927
    }


@pytest.fixture
def sample_batting_stats():
    """Sample batting statistics for testing."""
    return {
        "playerid": "ruthba01",
        "yearid": 1927,
        "ab": 540,
        "h": 192,
        "hr": 60,
        "rbi": 164,
        "bb": 137
    }


@pytest.fixture
def sample_pitching_stats():
    """Sample pitching statistics for testing."""
    return {
        "playerid": "johnswa01",
        "yearid": 1924,
        "w": 23,
        "l": 7,
        "era": 2.72,
        "ipouts": 852,  # 284 innings
        "h": 230,
        "bb": 77,
        "so": 158
    }
