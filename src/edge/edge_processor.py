"""
Edge AI Processor for on-device speech recognition
Supports NVIDIA Jetson, Google Coral TPU, Qualcomm Snapdragon
"""

import os
import logging
import time
from typing import Dict, Optional, Union
from pathlib import Path

import numpy as np
import librosa

from ..utils.audio_utils import preprocess_audio, apply_vad, noise_suppression
from ..utils.metrics import MetricsCollector


logger = logging.getLogger(__name__)


class EdgeProcessor:
    """
    Edge AI processor for low-latency on-device speech recognition.
    Handles acoustic modeling, VAD, and noise suppression.
    """
    
    SUPPORTED_DEVICES = ["cpu", "cuda", "jetson", "coral", "snapdragon"]
    
    def __init__(
        self,
        device: str = "cpu",
        model_path: Optional[str] = None,
        enable_vad: bool = True,
        enable_noise_suppression: bool = True,
        enable_metrics: bool = True
    ):
        """
        Initialize Edge Processor.
        
        Args:
            device: Target device (cpu, cuda, jetson, coral, snapdragon)
            model_path: Path to edge model
            enable_vad: Enable Voice Activity Detection
            enable_noise_suppression: Enable noise suppression
            enable_metrics: Enable metrics collection
        """
        if device not in self.SUPPORTED_DEVICES:
            raise ValueError(f"Unsupported device: {device}. Choose from {self.SUPPORTED_DEVICES}")
        
        self.device = device
        self.model_path = model_path
        self.enable_vad = enable_vad
        self.enable_noise_suppression = enable_noise_suppression
        self.enable_metrics = enable_metrics
        
        # Initialize metrics
        if enable_metrics:
            self.metrics = MetricsCollector()
        
        # Load model
        self.model = None
        self.runtime = None
        self._load_model()
        
        logger.info(f"Edge Processor initialized on {device}")
    
    def _load_model(self):
        """Load edge model based on device type."""
        if not self.model_path:
            logger.warning("No model path provided, using CPU-only processing")
            return
        
        try:
            if self.device == "jetson":
                self._load_tensorrt_model()
            elif self.device == "coral":
                self._load_tflite_model()
            elif self.device == "snapdragon":
                self._load_snpe_model()
            elif self.device in ["cpu", "cuda"]:
                self._load_onnx_model()
            else:
                raise ValueError(f"Unsupported device: {self.device}")
        except Exception as e:
            logger.error(f"Failed to load edge model: {e}")
            logger.warning("Falling back to CPU-only processing")
    
    def _load_tensorrt_model(self):
        """Load TensorRT model for NVIDIA Jetson."""
        try:
            import tensorrt as trt
            import pycuda.driver as cuda
            import pycuda.autoinit
            
            logger.info(f"Loading TensorRT model: {self.model_path}")
            
            # Load TensorRT engine
            TRT_LOGGER = trt.Logger(trt.Logger.WARNING)
            with open(self.model_path, "rb") as f:
                runtime = trt.Runtime(TRT_LOGGER)
                self.model = runtime.deserialize_cuda_engine(f.read())
            
            self.runtime = "tensorrt"
            logger.info("TensorRT model loaded successfully")
            
        except ImportError:
            logger.error("TensorRT not available. Install TensorRT for Jetson support.")
            raise
    
    def _load_tflite_model(self):
        """Load TensorFlow Lite model for Google Coral TPU."""
        try:
            from pycoral.utils import edgetpu
            from pycoral.adapters import common
            import tflite_runtime.interpreter as tflite
            
            logger.info(f"Loading TFLite model: {self.model_path}")
            
            # Load model on Edge TPU
            self.model = tflite.Interpreter(
                model_path=self.model_path,
                experimental_delegates=[
                    tflite.load_delegate('libedgetpu.so.1')
                ]
            )
            self.model.allocate_tensors()
            
            self.runtime = "tflite"
            logger.info("TFLite model loaded successfully on Coral TPU")
            
        except ImportError:
            logger.error("PyCoral not available. Install pycoral for Coral TPU support.")
            raise
    
    def _load_snpe_model(self):
        """Load SNPE model for Qualcomm Snapdragon."""
        logger.warning("SNPE runtime not implemented. Using CPU fallback.")
        # SNPE integration would require Qualcomm SDK
        self.runtime = "snpe"
    
    def _load_onnx_model(self):
        """Load ONNX model for CPU/CUDA."""
        try:
            import onnxruntime as ort
            
            logger.info(f"Loading ONNX model: {self.model_path}")
            
            # Set execution provider
            providers = ['CUDAExecutionProvider', 'CPUExecutionProvider'] if self.device == "cuda" else ['CPUExecutionProvider']
            
            self.model = ort.InferenceSession(self.model_path, providers=providers)
            self.runtime = "onnx"
            
            logger.info(f"ONNX model loaded successfully on {providers[0]}")
            
        except ImportError:
            logger.error("ONNX Runtime not available. Install onnxruntime.")
            raise
    
    def process_audio_chunk(
        self,
        audio_chunk: np.ndarray,
        sample_rate: int = 16000
    ) -> Dict:
        """
        Process audio chunk through edge pipeline.
        
        Args:
            audio_chunk: Audio data
            sample_rate: Sample rate in Hz
            
        Returns:
            Dictionary with processed features and metadata
        """
        start_time = time.time()
        
        try:
            # Apply noise suppression
            if self.enable_noise_suppression:
                audio_chunk = noise_suppression(audio_chunk, sample_rate)
            
            # Apply VAD
            if self.enable_vad:
                is_speech, vad_confidence = apply_vad(audio_chunk, sample_rate)
                if not is_speech:
                    return {
                        "is_speech": False,
                        "vad_confidence": vad_confidence,
                        "latency_ms": (time.time() - start_time) * 1000
                    }
            else:
                is_speech = True
                vad_confidence = 1.0
            
            # Extract features
            features = self._extract_features(audio_chunk, sample_rate)
            
            # Run inference if model is loaded
            if self.model:
                output = self._run_inference(features)
            else:
                output = features
            
            # Calculate latency
            latency = (time.time() - start_time) * 1000  # ms
            
            # Collect metrics
            if self.enable_metrics:
                self.metrics.record_latency(latency)
            
            return {
                "is_speech": is_speech,
                "vad_confidence": vad_confidence,
                "features": output,
                "latency_ms": latency,
                "device": self.device,
                "runtime": self.runtime
            }
            
        except Exception as e:
            logger.error(f"Audio processing failed: {e}")
            raise
    
    def _extract_features(
        self,
        audio: np.ndarray,
        sample_rate: int
    ) -> np.ndarray:
        """
        Extract acoustic features (MFCC, mel-spectrogram, etc.).
        
        Args:
            audio: Audio data
            sample_rate: Sample rate
            
        Returns:
            Feature array
        """
        # Extract MFCC features
        mfcc = librosa.feature.mfcc(
            y=audio,
            sr=sample_rate,
            n_mfcc=40,
            n_fft=512,
            hop_length=160
        )
        
        # Normalize
        mfcc = (mfcc - np.mean(mfcc)) / (np.std(mfcc) + 1e-8)
        
        return mfcc
    
    def _run_inference(self, features: np.ndarray) -> np.ndarray:
        """
        Run model inference on extracted features.
        
        Args:
            features: Input features
            
        Returns:
            Model output
        """
        try:
            if self.runtime == "onnx":
                return self._run_onnx_inference(features)
            elif self.runtime == "tensorrt":
                return self._run_tensorrt_inference(features)
            elif self.runtime == "tflite":
                return self._run_tflite_inference(features)
            else:
                return features
        except Exception as e:
            logger.error(f"Inference failed: {e}")
            return features
    
    def _run_onnx_inference(self, features: np.ndarray) -> np.ndarray:
        """Run ONNX inference."""
        input_name = self.model.get_inputs()[0].name
        output_name = self.model.get_outputs()[0].name
        
        # Prepare input
        input_data = features.astype(np.float32)
        if len(input_data.shape) == 2:
            input_data = np.expand_dims(input_data, axis=0)
        
        # Run inference
        result = self.model.run([output_name], {input_name: input_data})
        
        return result[0]
    
    def _run_tensorrt_inference(self, features: np.ndarray) -> np.ndarray:
        """Run TensorRT inference."""
        # TensorRT inference implementation
        # This requires proper context and buffer management
        logger.warning("TensorRT inference not fully implemented")
        return features
    
    def _run_tflite_inference(self, features: np.ndarray) -> np.ndarray:
        """Run TFLite inference."""
        input_details = self.model.get_input_details()
        output_details = self.model.get_output_details()
        
        # Prepare input
        input_data = features.astype(np.float32)
        if len(input_data.shape) == 2:
            input_data = np.expand_dims(input_data, axis=0)
        
        # Set input tensor
        self.model.set_tensor(input_details[0]['index'], input_data)
        
        # Run inference
        self.model.invoke()
        
        # Get output
        output_data = self.model.get_tensor(output_details[0]['index'])
        
        return output_data
    
    def get_metrics(self) -> Dict:
        """Get performance metrics."""
        if self.enable_metrics:
            return self.metrics.get_summary()
        return {}
    
    def reset_metrics(self):
        """Reset metrics."""
        if self.enable_metrics:
            self.metrics.reset()
    
    def __del__(self):
        """Cleanup resources."""
        if self.model:
            del self.model


class HybridProcessor:
    """
    Hybrid processor combining edge and cloud processing.
    Routes audio to edge or cloud based on latency requirements and complexity.
    """
    
    def __init__(
        self,
        edge_processor: EdgeProcessor,
        cloud_callback=None,
        latency_threshold_ms: float = 300
    ):
        """
        Initialize hybrid processor.
        
        Args:
            edge_processor: Edge processor instance
            cloud_callback: Callback function for cloud processing
            latency_threshold_ms: Latency threshold for routing decision
        """
        self.edge_processor = edge_processor
        self.cloud_callback = cloud_callback
        self.latency_threshold_ms = latency_threshold_ms
        
        logger.info("Hybrid Processor initialized")
    
    def process(
        self,
        audio_chunk: np.ndarray,
        sample_rate: int = 16000,
        force_cloud: bool = False
    ) -> Dict:
        """
        Process audio with intelligent routing.
        
        Args:
            audio_chunk: Audio data
            sample_rate: Sample rate
            force_cloud: Force cloud processing
            
        Returns:
            Processing result
        """
        # Try edge processing first
        if not force_cloud:
            edge_result = self.edge_processor.process_audio_chunk(audio_chunk, sample_rate)
            
            # Check if edge processing is sufficient
            if edge_result.get("latency_ms", float('inf')) < self.latency_threshold_ms:
                edge_result["processor"] = "edge"
                return edge_result
        
        # Fall back to cloud processing
        if self.cloud_callback:
            cloud_result = self.cloud_callback(audio_chunk, sample_rate)
            cloud_result["processor"] = "cloud"
            return cloud_result
        
        # No cloud callback available
        logger.warning("Cloud processing requested but no callback provided")
        edge_result = self.edge_processor.process_audio_chunk(audio_chunk, sample_rate)
        edge_result["processor"] = "edge_fallback"
        return edge_result
