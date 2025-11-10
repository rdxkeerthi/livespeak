"""
Benchmark script for LiveSpeak performance testing
"""

import os
import sys
import time
import logging
import statistics
from pathlib import Path
from typing import List, Dict

import numpy as np

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.cloud.asr_engine import ASREngine
from src.edge.edge_processor import EdgeProcessor
from src.utils.metrics import calculate_wer


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class Benchmark:
    """Performance benchmark for LiveSpeak."""
    
    def __init__(self):
        """Initialize benchmark."""
        self.results = {
            "cloud": [],
            "edge": [],
            "hybrid": []
        }
    
    def benchmark_cloud_asr(self, model: str = "whisper-base", iterations: int = 10):
        """Benchmark cloud ASR."""
        logger.info(f"Benchmarking Cloud ASR ({model})...")
        
        engine = ASREngine(model=model, language="en")
        latencies = []
        rtfs = []
        
        for i in range(iterations):
            # Generate random audio (1 second)
            audio = np.random.randn(16000).astype(np.float32)
            
            start_time = time.time()
            result = engine.transcribe(audio)
            latency = (time.time() - start_time) * 1000
            
            latencies.append(latency)
            rtfs.append(result.get('rtf', 0))
            
            logger.info(f"  Iteration {i+1}/{iterations}: {latency:.2f}ms")
        
        self.results["cloud"] = {
            "model": model,
            "iterations": iterations,
            "avg_latency_ms": statistics.mean(latencies),
            "min_latency_ms": min(latencies),
            "max_latency_ms": max(latencies),
            "p50_latency_ms": statistics.median(latencies),
            "p95_latency_ms": np.percentile(latencies, 95),
            "p99_latency_ms": np.percentile(latencies, 99),
            "avg_rtf": statistics.mean(rtfs)
        }
        
        logger.info(f"✓ Cloud ASR benchmark complete")
    
    def benchmark_edge_processing(self, iterations: int = 100):
        """Benchmark edge processing."""
        logger.info(f"Benchmarking Edge Processing...")
        
        processor = EdgeProcessor(device="cpu")
        latencies = []
        
        for i in range(iterations):
            # Generate random audio chunk
            audio = np.random.randn(16000).astype(np.float32)
            
            result = processor.process_audio_chunk(audio)
            latencies.append(result['latency_ms'])
            
            if (i + 1) % 20 == 0:
                logger.info(f"  Iteration {i+1}/{iterations}")
        
        self.results["edge"] = {
            "device": "cpu",
            "iterations": iterations,
            "avg_latency_ms": statistics.mean(latencies),
            "min_latency_ms": min(latencies),
            "max_latency_ms": max(latencies),
            "p50_latency_ms": statistics.median(latencies),
            "p95_latency_ms": np.percentile(latencies, 95),
            "p99_latency_ms": np.percentile(latencies, 99)
        }
        
        logger.info(f"✓ Edge processing benchmark complete")
    
    def print_results(self):
        """Print benchmark results."""
        logger.info("\n" + "=" * 80)
        logger.info("BENCHMARK RESULTS")
        logger.info("=" * 80)
        
        # Cloud ASR results
        if self.results["cloud"]:
            cloud = self.results["cloud"]
            logger.info(f"\nCloud ASR ({cloud['model']}):")
            logger.info(f"  Iterations:      {cloud['iterations']}")
            logger.info(f"  Avg Latency:     {cloud['avg_latency_ms']:.2f}ms")
            logger.info(f"  Min Latency:     {cloud['min_latency_ms']:.2f}ms")
            logger.info(f"  Max Latency:     {cloud['max_latency_ms']:.2f}ms")
            logger.info(f"  P50 Latency:     {cloud['p50_latency_ms']:.2f}ms")
            logger.info(f"  P95 Latency:     {cloud['p95_latency_ms']:.2f}ms")
            logger.info(f"  P99 Latency:     {cloud['p99_latency_ms']:.2f}ms")
            logger.info(f"  Avg RTF:         {cloud['avg_rtf']:.3f}x")
        
        # Edge processing results
        if self.results["edge"]:
            edge = self.results["edge"]
            logger.info(f"\nEdge Processing ({edge['device']}):")
            logger.info(f"  Iterations:      {edge['iterations']}")
            logger.info(f"  Avg Latency:     {edge['avg_latency_ms']:.2f}ms")
            logger.info(f"  Min Latency:     {edge['min_latency_ms']:.2f}ms")
            logger.info(f"  Max Latency:     {edge['max_latency_ms']:.2f}ms")
            logger.info(f"  P50 Latency:     {edge['p50_latency_ms']:.2f}ms")
            logger.info(f"  P95 Latency:     {edge['p95_latency_ms']:.2f}ms")
            logger.info(f"  P99 Latency:     {edge['p99_latency_ms']:.2f}ms")
        
        logger.info("\n" + "=" * 80)
    
    def save_results(self, output_file: str = "benchmark_results.txt"):
        """Save results to file."""
        with open(output_file, 'w') as f:
            f.write("LiveSpeak Performance Benchmark Results\n")
            f.write("=" * 80 + "\n\n")
            
            if self.results["cloud"]:
                cloud = self.results["cloud"]
                f.write(f"Cloud ASR ({cloud['model']}):\n")
                f.write(f"  Iterations:      {cloud['iterations']}\n")
                f.write(f"  Avg Latency:     {cloud['avg_latency_ms']:.2f}ms\n")
                f.write(f"  P95 Latency:     {cloud['p95_latency_ms']:.2f}ms\n")
                f.write(f"  Avg RTF:         {cloud['avg_rtf']:.3f}x\n\n")
            
            if self.results["edge"]:
                edge = self.results["edge"]
                f.write(f"Edge Processing ({edge['device']}):\n")
                f.write(f"  Iterations:      {edge['iterations']}\n")
                f.write(f"  Avg Latency:     {edge['avg_latency_ms']:.2f}ms\n")
                f.write(f"  P95 Latency:     {edge['p95_latency_ms']:.2f}ms\n")
        
        logger.info(f"Results saved to {output_file}")


def main():
    """Run benchmarks."""
    logger.info("Starting LiveSpeak Performance Benchmark\n")
    
    benchmark = Benchmark()
    
    try:
        # Benchmark cloud ASR
        benchmark.benchmark_cloud_asr(model="whisper-base", iterations=10)
        
        # Benchmark edge processing
        benchmark.benchmark_edge_processing(iterations=100)
        
        # Print and save results
        benchmark.print_results()
        benchmark.save_results()
        
        logger.info("\n✓ Benchmark completed successfully!")
        
    except Exception as e:
        logger.error(f"Benchmark failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
