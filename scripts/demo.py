"""
Demo script for LiveSpeak
"""

import os
import sys
import time
import logging
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.cloud.asr_engine import ASREngine
from src.edge.edge_processor import EdgeProcessor
from src.multilingual.language_processor import LanguageProcessor
from src.utils.audio_utils import load_audio


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def demo_cloud_asr():
    """Demonstrate cloud-based ASR."""
    logger.info("=" * 60)
    logger.info("Cloud ASR Demo")
    logger.info("=" * 60)
    
    # Initialize ASR engine
    engine = ASREngine(model="whisper-base", language="en")
    
    # Create sample audio (in production, use actual audio file)
    logger.info("Processing sample audio...")
    
    # For demo purposes, create a dummy audio file path
    # In production, replace with actual audio file
    sample_text = """
    This is a demonstration of the LiveSpeak AI-based live event captioning system.
    The system supports multiple languages including Hindi, Tamil, Telugu, Malayalam,
    Kannada, Bengali, Marathi, and English.
    """
    
    logger.info(f"Sample text: {sample_text}")
    logger.info("\nNote: To test with actual audio, provide an audio file path")
    
    # Get metrics
    metrics = engine.get_metrics()
    logger.info(f"\nMetrics: {metrics}")


def demo_multilingual():
    """Demonstrate multilingual processing."""
    logger.info("=" * 60)
    logger.info("Multilingual Processing Demo")
    logger.info("=" * 60)
    
    processor = LanguageProcessor()
    
    # Test language detection
    texts = [
        ("Hello, how are you?", "en"),
        ("नमस्ते, आप कैसे हैं?", "hi"),
        ("வணக்கம், எப்படி இருக்கிறீர்கள்?", "ta")
    ]
    
    for text, expected_lang in texts:
        detected_lang, confidence = processor.detect_language(text)
        logger.info(f"\nText: {text}")
        logger.info(f"Expected: {expected_lang}, Detected: {detected_lang}, Confidence: {confidence:.2f}")
    
    # Test code-mixed text
    hinglish_text = "Aaj main office jaa raha hoon because I have a meeting"
    result = processor.process_code_mixed_text(hinglish_text)
    logger.info(f"\nCode-mixed text: {hinglish_text}")
    logger.info(f"Is code-mixed: {result['is_code_mixed']}")
    logger.info(f"Segments: {result['segments']}")


def demo_edge_processing():
    """Demonstrate edge processing."""
    logger.info("=" * 60)
    logger.info("Edge Processing Demo")
    logger.info("=" * 60)
    
    # Initialize edge processor
    processor = EdgeProcessor(device="cpu")
    
    # Create dummy audio chunk
    import numpy as np
    audio_chunk = np.random.randn(16000)  # 1 second of audio
    
    logger.info("Processing audio chunk on edge...")
    result = processor.process_audio_chunk(audio_chunk)
    
    logger.info(f"\nEdge processing result:")
    logger.info(f"Is speech: {result['is_speech']}")
    logger.info(f"VAD confidence: {result['vad_confidence']:.2f}")
    logger.info(f"Latency: {result['latency_ms']:.2f}ms")
    logger.info(f"Device: {result['device']}")


def demo_performance_metrics():
    """Demonstrate performance metrics."""
    logger.info("=" * 60)
    logger.info("Performance Metrics Demo")
    logger.info("=" * 60)
    
    from src.utils.metrics import MetricsCollector, calculate_wer
    
    # Initialize metrics collector
    metrics = MetricsCollector()
    
    # Simulate some requests
    logger.info("Simulating requests...")
    for i in range(10):
        latency = 200 + (i * 10)  # Simulated latency
        rtf = 0.5 + (i * 0.05)    # Simulated RTF
        
        metrics.record_latency(latency)
        metrics.record_rtf(rtf)
        metrics.record_request()
    
    # Get summary
    summary = metrics.get_summary()
    logger.info(f"\nMetrics Summary:")
    logger.info(f"Total requests: {summary['total_requests']}")
    logger.info(f"Average latency: {summary['avg_latency_ms']:.2f}ms")
    logger.info(f"P95 latency: {summary['p95_latency_ms']:.2f}ms")
    logger.info(f"Average RTF: {summary['avg_rtf']:.3f}")
    
    # Test WER calculation
    reference = "the quick brown fox jumps over the lazy dog"
    hypothesis = "the quick brown fox jumped over the lazy dog"
    wer = calculate_wer(reference, hypothesis)
    logger.info(f"\nWER Example:")
    logger.info(f"Reference: {reference}")
    logger.info(f"Hypothesis: {hypothesis}")
    logger.info(f"WER: {wer:.2%}")


def main():
    """Run all demos."""
    logger.info("\n" + "=" * 60)
    logger.info("LiveSpeak Demo Suite")
    logger.info("=" * 60 + "\n")
    
    try:
        # Run demos
        demo_cloud_asr()
        print()
        
        demo_multilingual()
        print()
        
        demo_edge_processing()
        print()
        
        demo_performance_metrics()
        print()
        
        logger.info("=" * 60)
        logger.info("All demos completed successfully!")
        logger.info("=" * 60)
        
    except Exception as e:
        logger.error(f"Demo failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
