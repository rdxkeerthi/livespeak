"""
Unit tests for Metrics
"""

import pytest
from src.utils.metrics import (
    MetricsCollector,
    calculate_wer,
    calculate_cer
)


class TestMetricsCollector:
    """Test Metrics Collector."""
    
    @pytest.fixture
    def metrics(self):
        """Create metrics collector."""
        return MetricsCollector(window_size=100)
    
    def test_initialization(self, metrics):
        """Test metrics initialization."""
        assert metrics is not None
        assert metrics.window_size == 100
    
    def test_record_latency(self, metrics):
        """Test latency recording."""
        metrics.record_latency(250.5)
        
        summary = metrics.get_summary()
        assert summary["avg_latency_ms"] == 250.5
    
    def test_record_rtf(self, metrics):
        """Test RTF recording."""
        metrics.record_rtf(0.5)
        
        summary = metrics.get_summary()
        assert summary["avg_rtf"] == 0.5
    
    def test_record_wer(self, metrics):
        """Test WER recording."""
        metrics.record_wer(0.05)
        
        summary = metrics.get_summary()
        assert summary["avg_wer"] == 0.05
    
    def test_multiple_records(self, metrics):
        """Test multiple recordings."""
        latencies = [100, 200, 300, 400, 500]
        
        for latency in latencies:
            metrics.record_latency(latency)
        
        summary = metrics.get_summary()
        assert summary["avg_latency_ms"] == 300
        assert summary["min_latency_ms"] == 100
        assert summary["max_latency_ms"] == 500
    
    def test_reset(self, metrics):
        """Test metrics reset."""
        metrics.record_latency(250)
        metrics.reset()
        
        summary = metrics.get_summary()
        assert summary["total_requests"] == 0


class TestWER:
    """Test Word Error Rate calculation."""
    
    def test_perfect_match(self):
        """Test WER with perfect match."""
        ref = "the quick brown fox"
        hyp = "the quick brown fox"
        
        wer = calculate_wer(ref, hyp)
        assert wer == 0.0
    
    def test_one_substitution(self):
        """Test WER with one substitution."""
        ref = "the quick brown fox"
        hyp = "the quick brown dog"
        
        wer = calculate_wer(ref, hyp)
        assert wer == 0.25  # 1 error in 4 words
    
    def test_one_deletion(self):
        """Test WER with one deletion."""
        ref = "the quick brown fox"
        hyp = "the quick brown"
        
        wer = calculate_wer(ref, hyp)
        assert wer == 0.25
    
    def test_one_insertion(self):
        """Test WER with one insertion."""
        ref = "the quick brown fox"
        hyp = "the quick brown lazy fox"
        
        wer = calculate_wer(ref, hyp)
        assert wer == 0.25


class TestCER:
    """Test Character Error Rate calculation."""
    
    def test_perfect_match(self):
        """Test CER with perfect match."""
        ref = "hello"
        hyp = "hello"
        
        cer = calculate_cer(ref, hyp)
        assert cer == 0.0
    
    def test_one_substitution(self):
        """Test CER with one substitution."""
        ref = "hello"
        hyp = "hallo"
        
        cer = calculate_cer(ref, hyp)
        assert cer == 0.2  # 1 error in 5 characters


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
