"""
Script to download ASR models
"""

import os
import sys
import logging
from pathlib import Path

import whisper
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def download_whisper_models():
    """Download Whisper models."""
    models = ["tiny", "base", "small", "medium"]
    
    logger.info("Downloading Whisper models...")
    
    for model_name in models:
        try:
            logger.info(f"Downloading Whisper {model_name}...")
            whisper.load_model(model_name)
            logger.info(f"✓ Whisper {model_name} downloaded successfully")
        except Exception as e:
            logger.error(f"✗ Failed to download Whisper {model_name}: {e}")


def download_wav2vec2_models():
    """Download Wav2Vec 2.0 models."""
    models = [
        "facebook/wav2vec2-large-xlsr-53",
        "facebook/wav2vec2-large-960h"
    ]
    
    logger.info("Downloading Wav2Vec 2.0 models...")
    
    for model_name in models:
        try:
            logger.info(f"Downloading {model_name}...")
            processor = Wav2Vec2Processor.from_pretrained(model_name)
            model = Wav2Vec2ForCTC.from_pretrained(model_name)
            logger.info(f"✓ {model_name} downloaded successfully")
        except Exception as e:
            logger.error(f"✗ Failed to download {model_name}: {e}")


def download_indic_models():
    """Download Indic language models."""
    models = [
        "ai4bharat/indicwav2vec-hindi",
        "ai4bharat/indicwav2vec-tamil"
    ]
    
    logger.info("Downloading Indic models...")
    
    for model_name in models:
        try:
            logger.info(f"Downloading {model_name}...")
            processor = Wav2Vec2Processor.from_pretrained(model_name)
            model = Wav2Vec2ForCTC.from_pretrained(model_name)
            logger.info(f"✓ {model_name} downloaded successfully")
        except Exception as e:
            logger.warning(f"⚠ Failed to download {model_name}: {e}")


def main():
    """Main function."""
    logger.info("=" * 60)
    logger.info("LiveSpeak Model Downloader")
    logger.info("=" * 60)
    
    # Create model cache directory
    cache_dir = Path("models/cache")
    cache_dir.mkdir(parents=True, exist_ok=True)
    
    # Download models
    download_whisper_models()
    download_wav2vec2_models()
    download_indic_models()
    
    logger.info("=" * 60)
    logger.info("Model download complete!")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
