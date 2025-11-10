"""
Unit tests for ASR Engine
"""

import pytest
import numpy as np
from src.cloud.asr_engine import ASREngine, MultiModelASREngine


class TestASREngine:
    """Test ASR Engine functionality."""
    
    @pytest.fixture
    def engine(self):
        """Create ASR engine instance."""
        return ASREngine(model="whisper-base", language="en", device="cpu")
    
    @pytest.fixture
    def sample_audio(self):
        """Generate sample audio data."""
        # 1 second of random audio at 16kHz
        return np.random.randn(16000).astype(np.float32)
    
    def test_engine_initialization(self, engine):
        """Test engine initialization."""
        assert engine is not None
        assert engine.model_name == "whisper-base"
        assert engine.language == "en"
        assert engine.device in ["cpu", "cuda"]
    
    def test_transcribe(self, engine, sample_audio):
        """Test transcription."""
        result = engine.transcribe(sample_audio)
        
        assert "text" in result
        assert "latency_ms" in result
        assert "rtf" in result
        assert "model" in result
        assert isinstance(result["text"], str)
        assert result["latency_ms"] > 0
    
    def test_supported_languages(self, engine):
        """Test getting supported languages."""
        languages = engine.get_supported_languages()
        
        assert isinstance(languages, list)
        assert len(languages) > 0
        assert "en" in languages
    
    def test_metrics_collection(self, engine, sample_audio):
        """Test metrics collection."""
        # Perform transcription
        engine.transcribe(sample_audio)
        
        # Get metrics
        metrics = engine.get_metrics()
        
        assert "total_requests" in metrics
        assert metrics["total_requests"] > 0
    
    def test_metrics_reset(self, engine, sample_audio):
        """Test metrics reset."""
        # Perform transcription
        engine.transcribe(sample_audio)
        
        # Reset metrics
        engine.reset_metrics()
        
        # Check metrics are reset
        metrics = engine.get_metrics()
        assert metrics["total_requests"] == 0


class TestMultiModelASREngine:
    """Test Multi-Model ASR Engine."""
    
    @pytest.fixture
    def multi_engine(self):
        """Create multi-model engine."""
        return MultiModelASREngine(
            primary_model="whisper-base",
            fallback_models=["whisper-tiny"],
            language="en",
            device="cpu"
        )
    
    @pytest.fixture
    def sample_audio(self):
        """Generate sample audio data."""
        return np.random.randn(16000).astype(np.float32)
    
    def test_multi_engine_initialization(self, multi_engine):
        """Test multi-engine initialization."""
        assert multi_engine is not None
        assert multi_engine.primary_engine is not None
        assert len(multi_engine.fallback_engines) >= 0
    
    def test_multi_engine_transcribe(self, multi_engine, sample_audio):
        """Test multi-engine transcription."""
        result = multi_engine.transcribe(sample_audio)
        
        assert "text" in result
        assert "model" in result
        assert isinstance(result["text"], str)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
