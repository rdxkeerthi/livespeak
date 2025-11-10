"""
Real-time captioning system for live events
"""

import asyncio
import logging
import queue
import threading
from typing import Optional, List, Callable, Dict

import numpy as np
import pyaudio

from ..cloud.asr_engine import ASREngine
from ..edge.edge_processor import EdgeProcessor
from ..utils.audio_utils import preprocess_audio, apply_vad
from ..utils.metrics import MetricsCollector


logger = logging.getLogger(__name__)


class RealtimeCaptioner:
    """
    Real-time captioning system with streaming audio processing.
    """
    
    def __init__(
        self,
        model: str = "whisper-medium",
        languages: List[str] = ["en"],
        latency_target: int = 300,
        use_edge: bool = False,
        callback: Optional[Callable] = None
    ):
        """
        Initialize real-time captioner.
        
        Args:
            model: ASR model to use
            languages: List of supported languages
            latency_target: Target latency in ms
            use_edge: Use edge processing
            callback: Callback function for transcription results
        """
        self.model = model
        self.languages = languages
        self.latency_target = latency_target
        self.use_edge = use_edge
        self.callback = callback
        
        # Initialize ASR engine
        self.asr_engine = ASREngine(model=model, language=languages[0])
        
        # Initialize edge processor if enabled
        self.edge_processor = None
        if use_edge:
            self.edge_processor = EdgeProcessor()
        
        # Audio settings
        self.sample_rate = 16000
        self.chunk_duration_ms = 1000
        self.chunk_size = int(self.sample_rate * self.chunk_duration_ms / 1000)
        
        # Streaming state
        self.is_streaming = False
        self.audio_queue = queue.Queue()
        self.result_queue = queue.Queue()
        
        # Metrics
        self.metrics = MetricsCollector()
        
        logger.info(f"Real-time Captioner initialized: {model}")
    
    def start_stream(self, audio_source: str = "microphone"):
        """
        Start streaming from audio source.
        
        Args:
            audio_source: Audio source (microphone, file, url)
        """
        if self.is_streaming:
            logger.warning("Stream already active")
            return
        
        self.is_streaming = True
        
        # Start audio capture thread
        if audio_source == "microphone":
            capture_thread = threading.Thread(target=self._capture_microphone)
            capture_thread.daemon = True
            capture_thread.start()
        
        # Start processing thread
        process_thread = threading.Thread(target=self._process_audio_stream)
        process_thread.daemon = True
        process_thread.start()
        
        logger.info(f"Streaming started from {audio_source}")
    
    def stop_stream(self):
        """Stop streaming."""
        self.is_streaming = False
        logger.info("Streaming stopped")
    
    def _capture_microphone(self):
        """Capture audio from microphone."""
        try:
            p = pyaudio.PyAudio()
            
            stream = p.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=self.sample_rate,
                input=True,
                frames_per_buffer=self.chunk_size
            )
            
            logger.info("Microphone capture started")
            
            while self.is_streaming:
                try:
                    # Read audio chunk
                    data = stream.read(self.chunk_size, exception_on_overflow=False)
                    
                    # Convert to numpy array
                    audio_chunk = np.frombuffer(data, dtype=np.int16).astype(np.float32) / 32768.0
                    
                    # Add to queue
                    self.audio_queue.put(audio_chunk)
                    
                except Exception as e:
                    logger.error(f"Error capturing audio: {e}")
            
            # Cleanup
            stream.stop_stream()
            stream.close()
            p.terminate()
            
            logger.info("Microphone capture stopped")
            
        except Exception as e:
            logger.error(f"Failed to initialize microphone: {e}")
            self.is_streaming = False
    
    def _process_audio_stream(self):
        """Process audio stream."""
        logger.info("Audio processing started")
        
        audio_buffer = []
        buffer_duration_ms = 3000  # 3 seconds buffer
        buffer_size = int(self.sample_rate * buffer_duration_ms / 1000)
        
        while self.is_streaming:
            try:
                # Get audio chunk from queue
                audio_chunk = self.audio_queue.get(timeout=1.0)
                
                # Add to buffer
                audio_buffer.extend(audio_chunk)
                
                # Process when buffer is full or on VAD trigger
                if len(audio_buffer) >= buffer_size:
                    audio_data = np.array(audio_buffer[:buffer_size])
                    
                    # Apply VAD
                    is_speech, confidence = apply_vad(audio_data, self.sample_rate)
                    
                    if is_speech:
                        # Process audio
                        result = self._process_chunk(audio_data)
                        
                        # Send result via callback
                        if self.callback and result.get("text"):
                            self.callback(result)
                        
                        # Add to result queue
                        self.result_queue.put(result)
                    
                    # Clear buffer
                    audio_buffer = audio_buffer[buffer_size:]
                
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Error processing audio stream: {e}")
        
        logger.info("Audio processing stopped")
    
    def _process_chunk(self, audio_chunk: np.ndarray) -> Dict:
        """
        Process audio chunk.
        
        Args:
            audio_chunk: Audio data
            
        Returns:
            Transcription result
        """
        try:
            # Preprocess
            audio_chunk = preprocess_audio(audio_chunk, self.sample_rate)
            
            # Use edge processor if enabled
            if self.use_edge and self.edge_processor:
                edge_result = self.edge_processor.process_audio_chunk(audio_chunk)
                
                if edge_result.get("latency_ms", float('inf')) < self.latency_target:
                    return edge_result
            
            # Use cloud ASR
            result = self.asr_engine.transcribe(audio_chunk, language=self.languages[0])
            
            # Record metrics
            self.metrics.record_latency(result.get("latency_ms", 0))
            self.metrics.record_rtf(result.get("rtf", 0))
            
            return result
            
        except Exception as e:
            logger.error(f"Chunk processing failed: {e}")
            return {"text": "", "error": str(e)}
    
    def get_latest_result(self) -> Optional[Dict]:
        """
        Get latest transcription result.
        
        Returns:
            Latest result or None
        """
        try:
            return self.result_queue.get_nowait()
        except queue.Empty:
            return None
    
    def get_metrics(self) -> Dict:
        """Get performance metrics."""
        return self.metrics.get_summary()


class StreamingServer:
    """
    WebSocket-based streaming server for real-time captioning.
    """
    
    def __init__(
        self,
        host: str = "0.0.0.0",
        port: int = 8001,
        model: str = "whisper-medium"
    ):
        """
        Initialize streaming server.
        
        Args:
            host: Server host
            port: Server port
            model: ASR model
        """
        self.host = host
        self.port = port
        self.model = model
        
        # Active connections
        self.connections = {}
        
        logger.info(f"Streaming Server initialized on {host}:{port}")
    
    async def handle_connection(self, websocket, path):
        """
        Handle WebSocket connection.
        
        Args:
            websocket: WebSocket connection
            path: Connection path
        """
        connection_id = id(websocket)
        
        # Create captioner for this connection
        captioner = RealtimeCaptioner(
            model=self.model,
            callback=lambda result: asyncio.create_task(
                websocket.send(str(result))
            )
        )
        
        self.connections[connection_id] = captioner
        
        logger.info(f"New connection: {connection_id}")
        
        try:
            async for message in websocket:
                # Process incoming audio data
                audio_data = np.frombuffer(message, dtype=np.float32)
                captioner.audio_queue.put(audio_data)
        
        except Exception as e:
            logger.error(f"Connection error: {e}")
        
        finally:
            # Cleanup
            captioner.stop_stream()
            del self.connections[connection_id]
            logger.info(f"Connection closed: {connection_id}")
    
    async def start(self):
        """Start the streaming server."""
        import websockets
        
        async with websockets.serve(self.handle_connection, self.host, self.port):
            logger.info(f"Streaming server started on ws://{self.host}:{self.port}")
            await asyncio.Future()  # Run forever


class AudioStreamBuffer:
    """
    Buffer for managing audio streams with VAD-based segmentation.
    """
    
    def __init__(
        self,
        sample_rate: int = 16000,
        max_buffer_duration_s: float = 30.0
    ):
        """
        Initialize audio stream buffer.
        
        Args:
            sample_rate: Audio sample rate
            max_buffer_duration_s: Maximum buffer duration
        """
        self.sample_rate = sample_rate
        self.max_buffer_size = int(sample_rate * max_buffer_duration_s)
        
        self.buffer = []
        self.segments = []
        
    def add_chunk(self, audio_chunk: np.ndarray):
        """Add audio chunk to buffer."""
        self.buffer.extend(audio_chunk)
        
        # Trim if exceeds max size
        if len(self.buffer) > self.max_buffer_size:
            self.buffer = self.buffer[-self.max_buffer_size:]
    
    def get_segment(self, duration_s: float) -> Optional[np.ndarray]:
        """
        Get audio segment of specified duration.
        
        Args:
            duration_s: Segment duration in seconds
            
        Returns:
            Audio segment or None
        """
        segment_size = int(self.sample_rate * duration_s)
        
        if len(self.buffer) >= segment_size:
            segment = np.array(self.buffer[:segment_size])
            self.buffer = self.buffer[segment_size:]
            return segment
        
        return None
    
    def clear(self):
        """Clear buffer."""
        self.buffer.clear()
        self.segments.clear()
