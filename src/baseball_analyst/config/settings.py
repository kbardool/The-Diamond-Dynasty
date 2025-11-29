"""
Configuration settings loader for Baseball Analyst.
"""

import yaml
from pathlib import Path
from typing import Any, Dict


def load_config() -> Dict[str, Any]:
    """Load configuration from config.yaml."""
    config_path = Path(__file__).parent / "config.yaml"

    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")

    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)

    return config


def get_config_value(key: str, default: Any = None) -> Any:
    """
    Get a specific configuration value using dot notation.

    Args:
        key: Configuration key in dot notation (e.g., 'llm.model')
        default: Default value if key not found

    Returns:
        Configuration value or default
    """
    config = load_config()
    keys = key.split('.')

    value = config
    for k in keys:
        if isinstance(value, dict):
            value = value.get(k)
        else:
            return default

    return value if value is not None else default
