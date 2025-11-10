"""
FastAPI-based ASR Service for cloud processing
"""

import os
import asyncio
import logging
from typing import Optional, List
from pathlib import Path

from fastapi import FastAPI, File, UploadFile, WebSocket, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import uvicorn
from prometheus_fastapi_instrumentator import Instrumentator

from .asr_engine import ASREngine, MultiModelASREngine
from ..utils.config_loader import load_config
from ..utils.audio_utils import save_audio_file, validate_audio_file
from ..streaming.websocket_handler import WebSocketManager


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load configuration
config = load_config()

# Initialize FastAPI app
app = FastAPI(
    title="LiveSpeak ASR Service",
    description="AI-Based Live Event Captioning via Speech Recognition",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.get("security", {}).get("cors", {}).get("origins", ["*"]),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Prometheus metrics
Instrumentator().instrument(app).expose(app)

# Initialize ASR engine
asr_engine = None
websocket_manager = WebSocketManager()


# Pydantic models
class TranscriptionRequest(BaseModel):
    language: Optional[str] = "en"
    task: str = "transcribe"
    model: Optional[str] = None
    enable_timestamps: bool = False


class TranscriptionResponse(BaseModel):
    text: str
    language: str
    latency_ms: float
    audio_duration_s: float
    rtf: float
    model: str
    segments: Optional[List] = None


class LanguageInfo(BaseModel):
    code: str
    name: str
    supported: bool


class MetricsResponse(BaseModel):
    total_requests: int
    avg_latency_ms: float
    avg_rtf: float
    active_streams: int


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    global asr_engine
    
    logger.info("Starting LiveSpeak ASR Service...")
    
    # Initialize ASR engine
    model_config = config.get("asr", {})
    default_model = model_config.get("default_model", "whisper-medium")
    
    try:
        asr_engine = ASREngine(
            model=default_model,
            language=config.get("languages", {}).get("default", "en"),
            device=model_config.get("models", {}).get("whisper", {}).get("device", "cpu"),
            enable_metrics=True
        )
        logger.info(f"ASR Engine initialized: {default_model}")
    except Exception as e:
        logger.error(f"Failed to initialize ASR engine: {e}")
        raise
    
    # Create necessary directories
    os.makedirs(config.get("storage", {}).get("audio_upload_dir", "data/uploads"), exist_ok=True)
    os.makedirs(config.get("storage", {}).get("transcription_output_dir", "data/transcriptions"), exist_ok=True)
    
    logger.info("LiveSpeak ASR Service started successfully")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("Shutting down LiveSpeak ASR Service...")
    await websocket_manager.disconnect_all()


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "service": "LiveSpeak ASR Service",
        "version": "1.0.0",
        "status": "running",
        "models": ["whisper", "wav2vec2", "deepspeech"],
        "languages": asr_engine.get_supported_languages() if asr_engine else []
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "asr_engine": "ready" if asr_engine else "not initialized"
    }


@app.post("/api/transcribe", response_model=TranscriptionResponse)
async def transcribe_audio(
    file: UploadFile = File(...),
    language: Optional[str] = "en",
    task: str = "transcribe",
    model: Optional[str] = None
):
    """
    Transcribe uploaded audio file.
    
    Args:
        file: Audio file (WAV, MP3, FLAC, etc.)
        language: Target language code
        task: "transcribe" or "translate"
        model: Override default model
        
    Returns:
        Transcription result with metadata
    """
    if not asr_engine:
        raise HTTPException(status_code=503, detail="ASR engine not initialized")
    
    try:
        # Validate file
        if not validate_audio_file(file.filename):
            raise HTTPException(status_code=400, detail="Invalid audio file format")
        
        # Save uploaded file
        upload_dir = config.get("storage", {}).get("audio_upload_dir", "data/uploads")
        file_path = await save_audio_file(file, upload_dir)
        
        # Transcribe
        result = asr_engine.transcribe(
            audio=file_path,
            language=language,
            task=task
        )
        
        # Cleanup uploaded file
        os.remove(file_path)
        
        return TranscriptionResponse(**result)
        
    except Exception as e:
        logger.error(f"Transcription failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/languages", response_model=List[LanguageInfo])
async def get_supported_languages():
    """Get list of supported languages."""
    if not asr_engine:
        raise HTTPException(status_code=503, detail="ASR engine not initialized")
    
    supported_langs = asr_engine.get_supported_languages()
    
    # Language names mapping
    lang_names = {
        "en": "English",
        "hi": "Hindi",
        "ta": "Tamil",
        "te": "Telugu",
        "ml": "Malayalam",
        "kn": "Kannada",
        "bn": "Bengali",
        "mr": "Marathi",
        "es": "Spanish",
        "fr": "French",
        "de": "German",
        "zh": "Chinese",
        "ja": "Japanese",
        "ko": "Korean"
    }
    
    return [
        LanguageInfo(
            code=lang,
            name=lang_names.get(lang, lang.upper()),
            supported=True
        )
        for lang in supported_langs
    ]


@app.get("/api/metrics", response_model=MetricsResponse)
async def get_metrics():
    """Get performance metrics."""
    if not asr_engine:
        raise HTTPException(status_code=503, detail="ASR engine not initialized")
    
    metrics = asr_engine.get_metrics()
    
    return MetricsResponse(
        total_requests=metrics.get("total_requests", 0),
        avg_latency_ms=metrics.get("avg_latency_ms", 0.0),
        avg_rtf=metrics.get("avg_rtf", 0.0),
        active_streams=websocket_manager.get_active_connections()
    )


@app.post("/api/metrics/reset")
async def reset_metrics():
    """Reset performance metrics."""
    if not asr_engine:
        raise HTTPException(status_code=503, detail="ASR engine not initialized")
    
    asr_engine.reset_metrics()
    return {"status": "metrics reset"}


@app.websocket("/ws/stream")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time audio streaming.
    
    Protocol:
        Client -> Server: Binary audio chunks
        Server -> Client: JSON transcription results
    """
    await websocket_manager.connect(websocket)
    
    try:
        while True:
            # Receive audio chunk
            data = await websocket.receive_bytes()
            
            # Process audio (simplified - in production, use proper streaming)
            # This would typically accumulate chunks and process when VAD detects speech end
            
            # Send acknowledgment
            await websocket.send_json({
                "status": "received",
                "bytes": len(data)
            })
            
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        await websocket_manager.disconnect(websocket)


@app.get("/api/models")
async def get_available_models():
    """Get list of available ASR models."""
    return {
        "models": [
            {
                "id": "whisper-tiny",
                "name": "Whisper Tiny",
                "size": "39M",
                "languages": "multilingual",
                "speed": "very fast"
            },
            {
                "id": "whisper-base",
                "name": "Whisper Base",
                "size": "74M",
                "languages": "multilingual",
                "speed": "fast"
            },
            {
                "id": "whisper-small",
                "name": "Whisper Small",
                "size": "244M",
                "languages": "multilingual",
                "speed": "medium"
            },
            {
                "id": "whisper-medium",
                "name": "Whisper Medium",
                "size": "769M",
                "languages": "multilingual",
                "speed": "medium"
            },
            {
                "id": "whisper-large-v3",
                "name": "Whisper Large V3",
                "size": "1550M",
                "languages": "multilingual",
                "speed": "slow"
            },
            {
                "id": "wav2vec2",
                "name": "Wav2Vec 2.0 XLSR-53",
                "size": "1200M",
                "languages": "53 languages",
                "speed": "fast"
            }
        ]
    }


def main():
    """Run the ASR service."""
    server_config = config.get("server", {})
    
    uvicorn.run(
        app,
        host=server_config.get("host", "0.0.0.0"),
        port=server_config.get("port", 8000),
        workers=server_config.get("workers", 1),
        reload=server_config.get("reload", False),
        log_level="info"
    )


if __name__ == "__main__":
    main()
