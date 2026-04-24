import yaml
import os
from typing import Dict, Any

def load_config(config_path: str) -> Dict[str, Any]:
    """
    Load and validate the YAML configuration file.

    Args:
        config_path (str): Path to the YAML configuration file.

    Returns:
        Dict[str, Any]: Parsed configuration dictionary.
    """
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Configuration file not found: {config_path}")

    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)

    _validate_config(config)
    return config

def _validate_config(config: Dict[str, Any]):
    """
    Validate the configuration dictionary to ensure required keys exist.
    """
    required_keys = {
        'data': ['file_path', 'date_column', 'target_column', 'unit'],
        'model': ['polynomial', 'periodic', 'stepDate', 'polyline', 'exp', 'log'],
        'omt': ['sigma_mm', 'alpha', 'max_iterations']
    }

    for section, keys in required_keys.items():
        if section not in config:
            raise KeyError(f"Missing required section '{section}' in config.")
        for key in keys:
            if key not in config[section]:
                raise KeyError(f"Missing required key '{key}' in section '{section}'.")

    if config['data']['unit'] not in ['m', 'mm']:
        raise ValueError("Data unit must be either 'm' or 'mm'.")
