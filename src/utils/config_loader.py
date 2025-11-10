"""
Configuration loader utility
"""

import os
import yaml
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from dotenv import load_dotenv


logger = logging.getLogger(__name__)


def load_config(config_path: Optional[str] = None) -> Dict[str, Any]:
    """
    Load configuration from YAML file and environment variables.
    
    Args:
        config_path: Path to config file (default: config/config.yaml)
        
    Returns:
        Configuration dictionary
    """
    # Load environment variables
    load_dotenv()
    
    # Default config path
    if config_path is None:
        config_path = os.path.join(
            Path(__file__).parent.parent.parent,
            "config",
            "config.yaml"
        )
    
    # Load YAML config
    try:
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        logger.info(f"Configuration loaded from {config_path}")
    except FileNotFoundError:
        logger.warning(f"Config file not found: {config_path}, using defaults")
        config = get_default_config()
    except Exception as e:
        logger.error(f"Failed to load config: {e}")
        config = get_default_config()
    
    # Override with environment variables
    config = override_with_env(config)
    
    return config


def get_default_config() -> Dict[str, Any]:
    """
    Get default configuration.
    
    Returns:
        Default configuration dictionary
    """
    return {
        "application": {
            "name": "LiveSpeak",
            "version": "1.0.0",
            "environment": "development"
        },
        "server": {
            "host": "0.0.0.0",
            "port": 8000,
            "workers": 4
        },
        "asr": {
            "default_model": "whisper-medium",
            "models": {
                "whisper": {
                    "size": "medium",
                    "device": "cpu"
                }
            }
        },
        "languages": {
            "default": "en",
            "supported": ["en", "hi", "ta", "te", "ml", "kn", "bn", "mr"]
        },
        "audio": {
            "sample_rate": 16000,
            "chunk_duration_ms": 1000
        },
        "performance": {
            "max_latency_ms": 300,
            "batch_size": 8
        },
        "storage": {
            "model_cache_dir": "models/cache",
            "audio_upload_dir": "data/uploads",
            "transcription_output_dir": "data/transcriptions"
        }
    }


def override_with_env(config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Override configuration with environment variables.
    
    Args:
        config: Base configuration
        
    Returns:
        Updated configuration
    """
    # Server settings
    if os.getenv("HOST"):
        config["server"]["host"] = os.getenv("HOST")
    if os.getenv("PORT"):
        config["server"]["port"] = int(os.getenv("PORT"))
    
    # ASR settings
    if os.getenv("DEFAULT_MODEL"):
        config["asr"]["default_model"] = os.getenv("DEFAULT_MODEL")
    if os.getenv("DEFAULT_LANGUAGE"):
        config["languages"]["default"] = os.getenv("DEFAULT_LANGUAGE")
    
    # Performance settings
    if os.getenv("MAX_LATENCY_MS"):
        config["performance"]["max_latency_ms"] = int(os.getenv("MAX_LATENCY_MS"))
    
    # Enable GPU
    if os.getenv("ENABLE_GPU"):
        enable_gpu = os.getenv("ENABLE_GPU").lower() == "true"
        if enable_gpu:
            config["asr"]["models"]["whisper"]["device"] = "cuda"
    
    return config


def save_config(config: Dict[str, Any], config_path: str):
    """
    Save configuration to YAML file.
    
    Args:
        config: Configuration dictionary
        config_path: Output path
    """
    try:
        os.makedirs(os.path.dirname(config_path), exist_ok=True)
        with open(config_path, 'w') as f:
            yaml.dump(config, f, default_flow_style=False)
        logger.info(f"Configuration saved to {config_path}")
    except Exception as e:
        logger.error(f"Failed to save config: {e}")
        raise


def validate_config(config: Dict[str, Any]) -> bool:
    """
    Validate configuration.
    
    Args:
        config: Configuration dictionary
        
    Returns:
        True if valid
    """
    required_keys = ["application", "server", "asr", "languages"]
    
    for key in required_keys:
        if key not in config:
            logger.error(f"Missing required config key: {key}")
            return False
    
    return True
