"""
Unit tests for Audio Utils
"""

import pytest
import numpy as np
from src.utils.audio_utils import (
    preprocess_audio,
    noise_suppression,
    apply_vad,
    split_audio_chunks,
    calculate_audio_duration,
    extract_mfcc,
    extract_mel_spectrogram
)


class TestAudioUtils:
    """Test audio utility functions."""
    
    @pytest.fixture
    def sample_audio(self):
        """Generate sample audio data."""
        return np.random.randn(16000).astype(np.float32)
    
    def test_preprocess_audio(self, sample_audio):
        """Test audio preprocessing."""
        processed = preprocess_audio(sample_audio, 16000)
        
        assert processed is not None
        assert len(processed) == len(sample_audio)
        assert processed.dtype == np.float32
    
    def test_noise_suppression(self, sample_audio):
        """Test noise suppression."""
        denoised = noise_suppression(sample_audio, 16000)
        
        assert denoised is not None
        assert len(denoised) == len(sample_audio)
    
    def test_vad(self, sample_audio):
        """Test Voice Activity Detection."""
        is_speech, confidence = apply_vad(sample_audio, 16000)
        
        assert isinstance(is_speech, bool)
        assert 0 <= confidence <= 1
    
    def test_split_audio_chunks(self, sample_audio):
        """Test audio chunking."""
        chunks = split_audio_chunks(sample_audio, chunk_duration_ms=500)
        
        assert isinstance(chunks, list)
        assert len(chunks) > 0
        assert all(isinstance(chunk, np.ndarray) for chunk in chunks)
    
    def test_calculate_duration(self, sample_audio):
        """Test duration calculation."""
        duration = calculate_audio_duration(sample_audio, 16000)
        
        assert duration == 1.0  # 16000 samples at 16kHz = 1 second
    
    def test_extract_mfcc(self, sample_audio):
        """Test MFCC extraction."""
        mfcc = extract_mfcc(sample_audio, 16000)
        
        assert mfcc is not None
        assert mfcc.shape[0] == 40  # 40 MFCC coefficients
    
    def test_extract_mel_spectrogram(self, sample_audio):
        """Test mel-spectrogram extraction."""
        mel_spec = extract_mel_spectrogram(sample_audio, 16000)
        
        assert mel_spec is not None
        assert mel_spec.shape[0] == 80  # 80 mel bands


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
