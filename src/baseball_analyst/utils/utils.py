from pathlib import Path
from typing import Any, Dict
import yaml


def find_project_root(marker_files=('.git', 'pyproject.toml', 'setup.py')) -> Path:
    """Find project root by looking for marker files."""
    current = Path(__file__).resolve().parent

    for parent in [current] + list(current.parents):
        if any((parent / marker).exists() for marker in marker_files):
            return parent

    raise FileNotFoundError("Project root not found")


def load_config() -> Dict[str, Any]:
    """Load configuration from config.yaml at project root."""
    project_root = find_project_root()
    config_path = project_root / 'config' / 'config.yaml'

    if not config_path.exists():
        raise FileNotFoundError(
            f"Configuration file not found at {config_path}. "
            f"Please copy config/config.template.yaml to config/config.yaml "
            f"and update with your configuration values."
        )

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