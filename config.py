# ----------------------------
# OSINT CONFIGURATION MODULE
# ----------------------------

"""
Centralized configuration for OSINT multi-modal geolocation pipeline.
"""

import torch
import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional

# ----------------------------
# GLOBAL CONSTANTS
# ----------------------------
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
STREET_IMG_DIR = "street/images"
SAT_IMG_DIR = "satellite/sentinel_tiles"
META_CSV = "metadata.csv"

# Object Classification
OBJECT_CLASSES = ["tent", "truck", "car", "building", "flag", "bus", "bicycle", "motorbike", "bench", "tree"]
HOSTILE_OBJECT_CLASSES = ["soldier", "rifle", "tank", "artillery", "explosion", "checkpoint", "smoke"]
BENIGN_OBJECT_CLASSES = ["farmer", "civilian", "bus", "market", "tractor", "bicycle"]

# Default Configuration
DEFAULT_CONFIG = {
    "window_size": 5,
    "log_file": "hostility_log.csv",
    "confidence_threshold": 0.5,
    "k_neighbors": 5,
    "auto_initialize": True,
    "device": DEVICE,
    "validation": {
        "enforce_real_data": True,
        "min_file_size": 1000,
        "allowed_formats": [".jpg", ".jpeg", ".png"]
    },
    "neural_network": {
        "street_dim": 512,
        "sat_dim": 2048,
        "obj_dim": len(OBJECT_CLASSES),
        "hostile_dim": len(HOSTILE_OBJECT_CLASSES) + len(BENIGN_OBJECT_CLASSES),
        "hidden_dim": 256,
        "temporal_len": 5,
        "dropout": 0.2
    }
}

# ----------------------------
# CONFIGURATION MANAGER
# ----------------------------
class ConfigManager:
    """Centralized configuration management."""
    
    def __init__(self, config_path: Optional[str] = None):
        self.config = self.load_config(config_path)
        self.setup_logging()
    
    def load_config(self, config_path: Optional[str]) -> Dict[str, Any]:
        """Load configuration from file or use defaults."""
        config = DEFAULT_CONFIG.copy()
        
        if config_path and Path(config_path).exists():
            try:
                with open(config_path, 'r') as f:
                    user_config = json.load(f)
                config.update(user_config)
                print(f"Loaded configuration from {config_path}")
            except Exception as e:
                print(f"Failed to load config from {config_path}: {e}")
        
        return config
    
    def setup_logging(self) -> None:
        """Setup centralized logging."""
        log_level = getattr(logging, self.config.get('log_level', 'INFO').upper())
        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.StreamHandler(),
                logging.FileHandler('osint.log')
            ]
        )
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value."""
        keys = key.split('.')
        value = self.config
        for k in keys:
            value = value.get(k, {})
        return value if value != {} else default
    
    def update(self, key: str, value: Any) -> None:
        """Update configuration value."""
        keys = key.split('.')
        config = self.config
        for k in keys[:-1]:
            config = config.setdefault(k, {})
        config[keys[-1]] = value
    
    def save(self, path: str) -> None:
        """Save current configuration to file."""
        with open(path, 'w') as f:
            json.dump(self.config, f, indent=2)

# Global config instance
config = ConfigManager()
logger = logging.getLogger(__name__)
