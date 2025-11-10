"""
Unit tests for Edge Processor
"""

import pytest
import numpy as np
from src.edge.edge_processor import EdgeProcessor, HybridProcessor


class TestEdgeProcessor:
    """Test Edge Processor functionality."""
    
    @pytest.fixture
    def processor(self):
        """Create edge processor instance."""
        return EdgeProcessor(
            device="cpu",
            enable_vad=True,
            enable_noise_suppression=True
        )
    
    @pytest.fixture
    def sample_audio(self):
        """Generate sample audio data."""
        return np.random.randn(16000).astype(np.float32)
    
    def test_processor_initialization(self, processor):
        """Test processor initialization."""
        assert processor is not None
        assert processor.device == "cpu"
        assert processor.enable_vad is True
        assert processor.enable_noise_suppression is True
    
    def test_process_audio_chunk(self, processor, sample_audio):
        """Test audio chunk processing."""
        result = processor.process_audio_chunk(sample_audio)
        
        assert "is_speech" in result
        assert "vad_confidence" in result
        assert "latency_ms" in result
        assert "device" in result
        assert isinstance(result["is_speech"], bool)
        assert 0 <= result["vad_confidence"] <= 1
        assert result["latency_ms"] > 0
    
    def test_metrics_collection(self, processor, sample_audio):
        """Test metrics collection."""
        # Process audio
        processor.process_audio_chunk(sample_audio)
        
        # Get metrics
        metrics = processor.get_metrics()
        
        assert "total_requests" in metrics or "avg_latency_ms" in metrics
    
    def test_low_latency(self, processor, sample_audio):
        """Test that edge processing has low latency."""
        result = processor.process_audio_chunk(sample_audio)
        
        # Edge processing should be < 200ms
        assert result["latency_ms"] < 200


class TestHybridProcessor:
    """Test Hybrid Processor functionality."""
    
    @pytest.fixture
    def hybrid_processor(self):
        """Create hybrid processor instance."""
        edge = EdgeProcessor(device="cpu")
        return HybridProcessor(
            edge_processor=edge,
            latency_threshold_ms=300
        )
    
    @pytest.fixture
    def sample_audio(self):
        """Generate sample audio data."""
        return np.random.randn(16000).astype(np.float32)
    
    def test_hybrid_initialization(self, hybrid_processor):
        """Test hybrid processor initialization."""
        assert hybrid_processor is not None
        assert hybrid_processor.edge_processor is not None
        assert hybrid_processor.latency_threshold_ms == 300
    
    def test_hybrid_processing(self, hybrid_processor, sample_audio):
        """Test hybrid processing."""
        result = hybrid_processor.process(sample_audio)
        
        assert "processor" in result
        assert result["processor"] in ["edge", "cloud", "edge_fallback"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
