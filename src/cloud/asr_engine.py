"""
Core ASR Engine supporting multiple models (Whisper, Wav2Vec 2.0, DeepSpeech)
"""

import os
import time
import logging
from typing import Dict, List, Optional, Union
from pathlib import Path

import torch
import numpy as np
import whisper
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
import librosa

from ..utils.metrics import MetricsCollector
from ..utils.audio_utils import preprocess_audio


logger = logging.getLogger(__name__)


class ASREngine:
    """
    Multi-model ASR engine with support for Whisper, Wav2Vec 2.0, and DeepSpeech.
    Optimized for low-latency, high-accuracy transcription.
    """
    
    SUPPORTED_MODELS = {
        "whisper": ["tiny", "base", "small", "medium", "large", "large-v2", "large-v3"],
        "wav2vec2": ["facebook/wav2vec2-large-xlsr-53", "facebook/wav2vec2-large-960h"],
        "deepspeech": ["mozilla/deepspeech-0.9.3"]
    }
    
    def __init__(
        self,
        model: str = "whisper-medium",
        language: str = "en",
        device: str = "cuda" if torch.cuda.is_available() else "cpu",
        compute_type: str = "float16",
        enable_metrics: bool = True
    ):
        """
        Initialize ASR Engine.
        
        Args:
            model: Model identifier (e.g., "whisper-medium", "wav2vec2")
            language: Target language code
            device: Computation device (cpu/cuda)
            compute_type: Precision (float32/float16/int8)
            enable_metrics: Enable performance metrics collection
        """
        self.model_name = model
        self.language = language
        self.device = device
        self.compute_type = compute_type
        self.enable_metrics = enable_metrics
        
        # Initialize metrics collector
        if enable_metrics:
            self.metrics = MetricsCollector()
        
        # Load model
        self.model = None
        self.processor = None
        self._load_model()
        
        logger.info(f"ASR Engine initialized: {model} on {device}")
    
    def _load_model(self):
        """Load the specified ASR model."""
        try:
            if self.model_name.startswith("whisper"):
                self._load_whisper()
            elif self.model_name.startswith("wav2vec2"):
                self._load_wav2vec2()
            elif self.model_name.startswith("deepspeech"):
                self._load_deepspeech()
            else:
                raise ValueError(f"Unsupported model: {self.model_name}")
        except Exception as e:
            logger.error(f"Failed to load model {self.model_name}: {e}")
            raise
    
    def _load_whisper(self):
        """Load OpenAI Whisper model."""
        model_size = self.model_name.split("-", 1)[1] if "-" in self.model_name else "medium"
        
        logger.info(f"Loading Whisper model: {model_size}")
        self.model = whisper.load_model(model_size, device=self.device)
        
        # Apply optimizations
        if self.device == "cuda" and self.compute_type == "float16":
            self.model = self.model.half()
    
    def _load_wav2vec2(self):
        """Load Wav2Vec 2.0 model."""
        model_id = "facebook/wav2vec2-large-xlsr-53"
        
        logger.info(f"Loading Wav2Vec2 model: {model_id}")
        self.processor = Wav2Vec2Processor.from_pretrained(model_id)
        self.model = Wav2Vec2ForCTC.from_pretrained(model_id)
        self.model.to(self.device)
        
        if self.device == "cuda" and self.compute_type == "float16":
            self.model = self.model.half()
    
    def _load_deepspeech(self):
        """Load Mozilla DeepSpeech model."""
        # Note: DeepSpeech requires separate installation
        try:
            from deepspeech import Model
            
            model_path = "models/deepspeech/model.pbmm"
            scorer_path = "models/deepspeech/scorer.scorer"
            
            logger.info(f"Loading DeepSpeech model: {model_path}")
            self.model = Model(model_path)
            
            if os.path.exists(scorer_path):
                self.model.enableExternalScorer(scorer_path)
        except ImportError:
            logger.error("DeepSpeech not installed. Install with: pip install deepspeech")
            raise
    
    def transcribe(
        self,
        audio: Union[str, np.ndarray, Path],
        language: Optional[str] = None,
        task: str = "transcribe",
        **kwargs
    ) -> Dict:
        """
        Transcribe audio to text.
        
        Args:
            audio: Audio file path or numpy array
            language: Override default language
            task: "transcribe" or "translate"
            **kwargs: Additional model-specific parameters
            
        Returns:
            Dictionary containing transcription results and metadata
        """
        start_time = time.time()
        
        try:
            # Load and preprocess audio
            if isinstance(audio, (str, Path)):
                audio_data, sample_rate = librosa.load(audio, sr=16000, mono=True)
            else:
                audio_data = audio
                sample_rate = 16000
            
            # Preprocess
            audio_data = preprocess_audio(audio_data, sample_rate)
            
            # Transcribe based on model type
            if self.model_name.startswith("whisper"):
                result = self._transcribe_whisper(audio_data, language or self.language, task, **kwargs)
            elif self.model_name.startswith("wav2vec2"):
                result = self._transcribe_wav2vec2(audio_data, **kwargs)
            elif self.model_name.startswith("deepspeech"):
                result = self._transcribe_deepspeech(audio_data, **kwargs)
            else:
                raise ValueError(f"Unsupported model: {self.model_name}")
            
            # Calculate metrics
            latency = (time.time() - start_time) * 1000  # ms
            audio_duration = len(audio_data) / sample_rate
            rtf = latency / (audio_duration * 1000)  # Real-time factor
            
            # Add metadata
            result.update({
                "latency_ms": latency,
                "audio_duration_s": audio_duration,
                "rtf": rtf,
                "model": self.model_name,
                "language": language or self.language,
                "device": self.device
            })
            
            # Collect metrics
            if self.enable_metrics:
                self.metrics.record_latency(latency)
                self.metrics.record_rtf(rtf)
            
            logger.debug(f"Transcription completed in {latency:.2f}ms (RTF: {rtf:.3f})")
            
            return result
            
        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            raise
    
    def _transcribe_whisper(
        self,
        audio: np.ndarray,
        language: str,
        task: str,
        **kwargs
    ) -> Dict:
        """Transcribe using Whisper model."""
        # Set default parameters
        params = {
            "language": language,
            "task": task,
            "beam_size": kwargs.get("beam_size", 5),
            "best_of": kwargs.get("best_of", 5),
            "temperature": kwargs.get("temperature", 0.0),
            "compression_ratio_threshold": kwargs.get("compression_ratio_threshold", 2.4),
            "logprob_threshold": kwargs.get("logprob_threshold", -1.0),
            "no_speech_threshold": kwargs.get("no_speech_threshold", 0.6),
        }
        
        # Transcribe
        result = self.model.transcribe(audio, **params)
        
        return {
            "text": result["text"].strip(),
            "segments": result.get("segments", []),
            "language": result.get("language", language)
        }
    
    def _transcribe_wav2vec2(self, audio: np.ndarray, **kwargs) -> Dict:
        """Transcribe using Wav2Vec2 model."""
        # Prepare input
        inputs = self.processor(
            audio,
            sampling_rate=16000,
            return_tensors="pt",
            padding=True
        )
        
        # Move to device
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        
        # Inference
        with torch.no_grad():
            logits = self.model(**inputs).logits
        
        # Decode
        predicted_ids = torch.argmax(logits, dim=-1)
        transcription = self.processor.batch_decode(predicted_ids)[0]
        
        return {
            "text": transcription.strip(),
            "segments": [],
            "language": self.language
        }
    
    def _transcribe_deepspeech(self, audio: np.ndarray, **kwargs) -> Dict:
        """Transcribe using DeepSpeech model."""
        # Convert to int16
        audio_int16 = (audio * 32767).astype(np.int16)
        
        # Transcribe
        text = self.model.stt(audio_int16)
        
        return {
            "text": text.strip(),
            "segments": [],
            "language": self.language
        }
    
    def transcribe_stream(
        self,
        audio_chunk: np.ndarray,
        is_final: bool = False,
        **kwargs
    ) -> Dict:
        """
        Transcribe audio stream chunk.
        
        Args:
            audio_chunk: Audio data chunk
            is_final: Whether this is the final chunk
            **kwargs: Additional parameters
            
        Returns:
            Partial or final transcription result
        """
        # For streaming, we use a simplified approach
        # In production, implement proper streaming with context management
        return self.transcribe(audio_chunk, **kwargs)
    
    def get_supported_languages(self) -> List[str]:
        """Get list of supported languages."""
        if self.model_name.startswith("whisper"):
            return list(whisper.tokenizer.LANGUAGES.keys())
        else:
            # Return common languages for other models
            return ["en", "hi", "ta", "te", "ml", "kn", "bn", "mr"]
    
    def get_metrics(self) -> Dict:
        """Get performance metrics."""
        if self.enable_metrics:
            return self.metrics.get_summary()
        return {}
    
    def reset_metrics(self):
        """Reset performance metrics."""
        if self.enable_metrics:
            self.metrics.reset()
    
    def __del__(self):
        """Cleanup resources."""
        if hasattr(self, 'model') and self.model is not None:
            del self.model
        if hasattr(self, 'processor') and self.processor is not None:
            del self.processor
        
        # Clear CUDA cache
        if torch.cuda.is_available():
            torch.cuda.empty_cache()


class MultiModelASREngine:
    """
    ASR Engine with multiple models for fallback and ensemble.
    """
    
    def __init__(
        self,
        primary_model: str = "whisper-medium",
        fallback_models: Optional[List[str]] = None,
        language: str = "en",
        device: str = "cuda" if torch.cuda.is_available() else "cpu"
    ):
        """
        Initialize multi-model ASR engine.
        
        Args:
            primary_model: Primary ASR model
            fallback_models: List of fallback models
            language: Target language
            device: Computation device
        """
        self.primary_engine = ASREngine(primary_model, language, device)
        self.fallback_engines = []
        
        if fallback_models:
            for model in fallback_models:
                try:
                    engine = ASREngine(model, language, device)
                    self.fallback_engines.append(engine)
                except Exception as e:
                    logger.warning(f"Failed to load fallback model {model}: {e}")
        
        logger.info(f"Multi-model ASR initialized with {len(self.fallback_engines)} fallback models")
    
    def transcribe(self, audio: Union[str, np.ndarray], **kwargs) -> Dict:
        """
        Transcribe with automatic fallback.
        
        Args:
            audio: Audio input
            **kwargs: Additional parameters
            
        Returns:
            Transcription result
        """
        try:
            # Try primary model
            return self.primary_engine.transcribe(audio, **kwargs)
        except Exception as e:
            logger.warning(f"Primary model failed: {e}, trying fallback models")
            
            # Try fallback models
            for i, engine in enumerate(self.fallback_engines):
                try:
                    result = engine.transcribe(audio, **kwargs)
                    result["fallback_used"] = i + 1
                    return result
                except Exception as fallback_error:
                    logger.warning(f"Fallback model {i+1} failed: {fallback_error}")
            
            # All models failed
            raise RuntimeError("All ASR models failed")
