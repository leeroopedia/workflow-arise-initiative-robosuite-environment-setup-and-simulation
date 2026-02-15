"""
Configuration loading and validation utilities.

Loads YAML configuration files and merges them with command-line overrides.
"""

import logging
from pathlib import Path
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)

# Default configuration values (used when no config file is provided)
DEFAULT_CONFIG: Dict[str, Any] = {
    "environment": {
        "name": "Lift",
        "robots": "Panda",
        "controller": None,
        "env_configuration": None,
    },
    "rendering": {
        "has_renderer": True,
        "has_offscreen_renderer": False,
        "use_camera_obs": False,
        "camera_id": 0,
    },
    "simulation": {
        "control_freq": 20,
        "horizon": 1000,
        "ignore_done": True,
        "reward_shaping": False,
    },
    "loop": {
        "num_steps": 10000,
        "max_frame_rate": 25,
        "action_mode": "random",
        "num_episodes": 0,
    },
}


def load_config(config_path: Optional[str] = None) -> Dict[str, Any]:
    """
    Load configuration from a YAML file.

    If no path is provided, returns the default configuration.

    Args:
        config_path: Path to a YAML configuration file. If None,
            returns DEFAULT_CONFIG.

    Returns:
        Configuration dictionary with sections: environment, rendering,
        simulation, loop.

    Raises:
        FileNotFoundError: If config_path does not exist.
        ValueError: If the YAML file is malformed.
    """
    if config_path is None:
        logger.info("No config file specified, using defaults")
        return _deep_copy_dict(DEFAULT_CONFIG)

    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")

    try:
        import yaml
    except ImportError:
        raise ImportError(
            "PyYAML is required to load config files. Install it with: pip install pyyaml"
        )

    with open(path) as f:
        user_config = yaml.safe_load(f)

    if user_config is None:
        raise ValueError(f"Configuration file is empty: {config_path}")

    # Merge user config with defaults
    config = _deep_copy_dict(DEFAULT_CONFIG)
    _deep_merge(config, user_config)

    logger.info("Loaded configuration from %s", config_path)
    return config


def _deep_copy_dict(d: Dict[str, Any]) -> Dict[str, Any]:
    """Create a deep copy of a nested dictionary."""
    result = {}
    for key, value in d.items():
        if isinstance(value, dict):
            result[key] = _deep_copy_dict(value)
        else:
            result[key] = value
    return result


def _deep_merge(base: Dict[str, Any], override: Dict[str, Any]) -> None:
    """
    Recursively merge override dict into base dict (in-place).

    Args:
        base: Base configuration dictionary (modified in-place).
        override: Override values to merge in.
    """
    for key, value in override.items():
        if key in base and isinstance(base[key], dict) and isinstance(value, dict):
            _deep_merge(base[key], value)
        else:
            base[key] = value
