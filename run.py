#!/usr/bin/env python
"""
LiveSpeak - Main entry point
Run the ASR service with configuration
"""

import os
import sys
import argparse
import logging
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.cloud.asr_service import main as run_service


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description='LiveSpeak - AI-Based Live Event Captioning'
    )
    
    parser.add_argument(
        '--host',
        type=str,
        default='0.0.0.0',
        help='Host to bind to (default: 0.0.0.0)'
    )
    
    parser.add_argument(
        '--port',
        type=int,
        default=8000,
        help='Port to bind to (default: 8000)'
    )
    
    parser.add_argument(
        '--workers',
        type=int,
        default=4,
        help='Number of worker processes (default: 4)'
    )
    
    parser.add_argument(
        '--reload',
        action='store_true',
        help='Enable auto-reload for development'
    )
    
    parser.add_argument(
        '--model',
        type=str,
        default='whisper-medium',
        help='ASR model to use (default: whisper-medium)'
    )
    
    parser.add_argument(
        '--language',
        type=str,
        default='en',
        help='Default language (default: en)'
    )
    
    parser.add_argument(
        '--device',
        type=str,
        choices=['cpu', 'cuda'],
        default='cuda' if os.environ.get('ENABLE_GPU', 'false').lower() == 'true' else 'cpu',
        help='Device to use (default: auto-detect)'
    )
    
    return parser.parse_args()


def main():
    """Main entry point."""
    args = parse_args()
    
    # Set environment variables
    os.environ['HOST'] = args.host
    os.environ['PORT'] = str(args.port)
    os.environ['DEFAULT_MODEL'] = args.model
    os.environ['DEFAULT_LANGUAGE'] = args.language
    os.environ['ENABLE_GPU'] = 'true' if args.device == 'cuda' else 'false'
    
    logger.info("=" * 60)
    logger.info("LiveSpeak - AI-Based Live Event Captioning")
    logger.info("=" * 60)
    logger.info(f"Host: {args.host}")
    logger.info(f"Port: {args.port}")
    logger.info(f"Workers: {args.workers}")
    logger.info(f"Model: {args.model}")
    logger.info(f"Language: {args.language}")
    logger.info(f"Device: {args.device}")
    logger.info("=" * 60)
    
    try:
        run_service()
    except KeyboardInterrupt:
        logger.info("\nShutting down...")
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
