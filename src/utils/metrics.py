"""
Performance metrics collection and monitoring
"""

import time
import logging
from typing import Dict, List
from collections import deque
from threading import Lock

from prometheus_client import Counter, Histogram, Gauge, Summary


logger = logging.getLogger(__name__)


class MetricsCollector:
    """
    Collect and track performance metrics for ASR system.
    """
    
    def __init__(self, window_size: int = 1000):
        """
        Initialize metrics collector.
        
        Args:
            window_size: Size of sliding window for averages
        """
        self.window_size = window_size
        self.lock = Lock()
        
        # Metrics storage
        self.latencies = deque(maxlen=window_size)
        self.rtf_values = deque(maxlen=window_size)
        self.wer_values = deque(maxlen=window_size)
        self.throughput_count = 0
        self.error_count = 0
        self.start_time = time.time()
        
        # Prometheus metrics
        self.request_counter = Counter(
            'asr_requests_total',
            'Total number of ASR requests'
        )
        
        self.latency_histogram = Histogram(
            'asr_latency_ms',
            'ASR processing latency in milliseconds',
            buckets=[50, 100, 150, 200, 250, 300, 400, 500, 1000, 2000]
        )
        
        self.rtf_gauge = Gauge(
            'asr_rtf',
            'Real-time factor (processing_time / audio_duration)'
        )
        
        self.wer_gauge = Gauge(
            'asr_wer_percent',
            'Word Error Rate percentage'
        )
        
        self.active_streams_gauge = Gauge(
            'asr_active_streams',
            'Number of active audio streams'
        )
        
        self.throughput_counter = Counter(
            'asr_throughput_total',
            'Total audio processed in seconds'
        )
        
        self.error_counter = Counter(
            'asr_errors_total',
            'Total number of errors'
        )
    
    def record_latency(self, latency_ms: float):
        """Record processing latency."""
        with self.lock:
            self.latencies.append(latency_ms)
            self.latency_histogram.observe(latency_ms)
    
    def record_rtf(self, rtf: float):
        """Record real-time factor."""
        with self.lock:
            self.rtf_values.append(rtf)
            self.rtf_gauge.set(rtf)
    
    def record_wer(self, wer: float):
        """Record Word Error Rate."""
        with self.lock:
            self.wer_values.append(wer)
            self.wer_gauge.set(wer * 100)  # Convert to percentage
    
    def record_request(self):
        """Record a new request."""
        with self.lock:
            self.throughput_count += 1
            self.request_counter.inc()
    
    def record_error(self):
        """Record an error."""
        with self.lock:
            self.error_count += 1
            self.error_counter.inc()
    
    def record_throughput(self, audio_duration_s: float):
        """Record audio throughput."""
        self.throughput_counter.inc(audio_duration_s)
    
    def set_active_streams(self, count: int):
        """Set number of active streams."""
        self.active_streams_gauge.set(count)
    
    def get_summary(self) -> Dict:
        """
        Get metrics summary.
        
        Returns:
            Dictionary of metrics
        """
        with self.lock:
            uptime = time.time() - self.start_time
            
            return {
                "total_requests": self.throughput_count,
                "error_count": self.error_count,
                "uptime_seconds": uptime,
                "avg_latency_ms": sum(self.latencies) / len(self.latencies) if self.latencies else 0.0,
                "min_latency_ms": min(self.latencies) if self.latencies else 0.0,
                "max_latency_ms": max(self.latencies) if self.latencies else 0.0,
                "p50_latency_ms": self._percentile(self.latencies, 50),
                "p95_latency_ms": self._percentile(self.latencies, 95),
                "p99_latency_ms": self._percentile(self.latencies, 99),
                "avg_rtf": sum(self.rtf_values) / len(self.rtf_values) if self.rtf_values else 0.0,
                "avg_wer": sum(self.wer_values) / len(self.wer_values) if self.wer_values else 0.0,
                "requests_per_second": self.throughput_count / uptime if uptime > 0 else 0.0
            }
    
    def _percentile(self, data: deque, percentile: int) -> float:
        """Calculate percentile."""
        if not data:
            return 0.0
        
        sorted_data = sorted(data)
        index = int(len(sorted_data) * percentile / 100)
        return sorted_data[min(index, len(sorted_data) - 1)]
    
    def reset(self):
        """Reset all metrics."""
        with self.lock:
            self.latencies.clear()
            self.rtf_values.clear()
            self.wer_values.clear()
            self.throughput_count = 0
            self.error_count = 0
            self.start_time = time.time()


class PerformanceMonitor:
    """
    Monitor system performance (CPU, GPU, memory).
    """
    
    def __init__(self):
        """Initialize performance monitor."""
        self.cpu_gauge = Gauge('system_cpu_percent', 'CPU utilization percentage')
        self.memory_gauge = Gauge('system_memory_mb', 'Memory usage in MB')
        self.gpu_gauge = Gauge('system_gpu_percent', 'GPU utilization percentage')
        self.gpu_memory_gauge = Gauge('system_gpu_memory_mb', 'GPU memory usage in MB')
    
    def update_metrics(self):
        """Update system metrics."""
        try:
            import psutil
            
            # CPU
            cpu_percent = psutil.cpu_percent(interval=1)
            self.cpu_gauge.set(cpu_percent)
            
            # Memory
            memory = psutil.virtual_memory()
            self.memory_gauge.set(memory.used / (1024 * 1024))  # MB
            
            # GPU (if available)
            try:
                import torch
                if torch.cuda.is_available():
                    gpu_util = torch.cuda.utilization()
                    gpu_memory = torch.cuda.memory_allocated() / (1024 * 1024)  # MB
                    
                    self.gpu_gauge.set(gpu_util)
                    self.gpu_memory_gauge.set(gpu_memory)
            except:
                pass
                
        except Exception as e:
            logger.error(f"Failed to update performance metrics: {e}")
    
    def get_metrics(self) -> Dict:
        """Get current system metrics."""
        try:
            import psutil
            
            metrics = {
                "cpu_percent": psutil.cpu_percent(),
                "memory_mb": psutil.virtual_memory().used / (1024 * 1024),
                "memory_percent": psutil.virtual_memory().percent
            }
            
            # Add GPU metrics if available
            try:
                import torch
                if torch.cuda.is_available():
                    metrics["gpu_available"] = True
                    metrics["gpu_memory_mb"] = torch.cuda.memory_allocated() / (1024 * 1024)
                    metrics["gpu_memory_reserved_mb"] = torch.cuda.memory_reserved() / (1024 * 1024)
                else:
                    metrics["gpu_available"] = False
            except:
                metrics["gpu_available"] = False
            
            return metrics
            
        except Exception as e:
            logger.error(f"Failed to get performance metrics: {e}")
            return {}


class LatencyTracker:
    """
    Track latency for different components.
    """
    
    def __init__(self):
        """Initialize latency tracker."""
        self.timers = {}
    
    def start(self, component: str):
        """Start timing a component."""
        self.timers[component] = time.time()
    
    def stop(self, component: str) -> float:
        """
        Stop timing a component.
        
        Returns:
            Elapsed time in milliseconds
        """
        if component not in self.timers:
            logger.warning(f"Timer not started for component: {component}")
            return 0.0
        
        elapsed = (time.time() - self.timers[component]) * 1000  # ms
        del self.timers[component]
        return elapsed
    
    def get_breakdown(self) -> Dict[str, float]:
        """Get latency breakdown for all components."""
        breakdown = {}
        current_time = time.time()
        
        for component, start_time in self.timers.items():
            breakdown[component] = (current_time - start_time) * 1000
        
        return breakdown


def calculate_wer(reference: str, hypothesis: str) -> float:
    """
    Calculate Word Error Rate.
    
    Args:
        reference: Reference transcription
        hypothesis: Hypothesis transcription
        
    Returns:
        WER as a float (0.0 to 1.0)
    """
    ref_words = reference.split()
    hyp_words = hypothesis.split()
    
    # Calculate Levenshtein distance
    d = [[0] * (len(hyp_words) + 1) for _ in range(len(ref_words) + 1)]
    
    for i in range(len(ref_words) + 1):
        d[i][0] = i
    for j in range(len(hyp_words) + 1):
        d[0][j] = j
    
    for i in range(1, len(ref_words) + 1):
        for j in range(1, len(hyp_words) + 1):
            if ref_words[i-1] == hyp_words[j-1]:
                d[i][j] = d[i-1][j-1]
            else:
                d[i][j] = min(
                    d[i-1][j] + 1,      # deletion
                    d[i][j-1] + 1,      # insertion
                    d[i-1][j-1] + 1     # substitution
                )
    
    # Calculate WER
    wer = d[len(ref_words)][len(hyp_words)] / len(ref_words) if ref_words else 0.0
    
    return wer


def calculate_cer(reference: str, hypothesis: str) -> float:
    """
    Calculate Character Error Rate.
    
    Args:
        reference: Reference transcription
        hypothesis: Hypothesis transcription
        
    Returns:
        CER as a float (0.0 to 1.0)
    """
    # Similar to WER but at character level
    ref_chars = list(reference.replace(" ", ""))
    hyp_chars = list(hypothesis.replace(" ", ""))
    
    d = [[0] * (len(hyp_chars) + 1) for _ in range(len(ref_chars) + 1)]
    
    for i in range(len(ref_chars) + 1):
        d[i][0] = i
    for j in range(len(hyp_chars) + 1):
        d[0][j] = j
    
    for i in range(1, len(ref_chars) + 1):
        for j in range(1, len(hyp_chars) + 1):
            if ref_chars[i-1] == hyp_chars[j-1]:
                d[i][j] = d[i-1][j-1]
            else:
                d[i][j] = min(
                    d[i-1][j] + 1,
                    d[i][j-1] + 1,
                    d[i-1][j-1] + 1
                )
    
    cer = d[len(ref_chars)][len(hyp_chars)] / len(ref_chars) if ref_chars else 0.0
    
    return cer
