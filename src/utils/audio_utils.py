"""
Audio processing utilities
"""

import os
import logging
from typing import Tuple, Optional
from pathlib import Path
import tempfile

import numpy as np
import librosa
import soundfile as sf
import webrtcvad
import noisereduce as nr
from fastapi import UploadFile


logger = logging.getLogger(__name__)


def preprocess_audio(
    audio: np.ndarray,
    sample_rate: int,
    target_sr: int = 16000,
    normalize: bool = True
) -> np.ndarray:
    """
    Preprocess audio data.
    
    Args:
        audio: Audio array
        sample_rate: Current sample rate
        target_sr: Target sample rate
        normalize: Whether to normalize audio
        
    Returns:
        Preprocessed audio
    """
    # Resample if needed
    if sample_rate != target_sr:
        audio = librosa.resample(audio, orig_sr=sample_rate, target_sr=target_sr)
    
    # Normalize
    if normalize:
        audio = audio / (np.max(np.abs(audio)) + 1e-8)
    
    # Ensure mono
    if len(audio.shape) > 1:
        audio = np.mean(audio, axis=1)
    
    return audio


def noise_suppression(
    audio: np.ndarray,
    sample_rate: int,
    method: str = "spectral",
    strength: float = 0.8
) -> np.ndarray:
    """
    Apply noise suppression to audio.
    
    Args:
        audio: Audio array
        sample_rate: Sample rate
        method: Noise suppression method
        strength: Suppression strength (0-1)
        
    Returns:
        Denoised audio
    """
    try:
        if method == "spectral":
            # Use spectral gating
            reduced_noise = nr.reduce_noise(
                y=audio,
                sr=sample_rate,
                prop_decrease=strength
            )
            return reduced_noise
        else:
            logger.warning(f"Unknown noise suppression method: {method}")
            return audio
    except Exception as e:
        logger.error(f"Noise suppression failed: {e}")
        return audio


def apply_vad(
    audio: np.ndarray,
    sample_rate: int,
    aggressiveness: int = 3,
    frame_duration_ms: int = 30
) -> Tuple[bool, float]:
    """
    Apply Voice Activity Detection.
    
    Args:
        audio: Audio array
        sample_rate: Sample rate
        aggressiveness: VAD aggressiveness (0-3)
        frame_duration_ms: Frame duration in ms
        
    Returns:
        Tuple of (is_speech, confidence)
    """
    try:
        # Initialize VAD
        vad = webrtcvad.Vad(aggressiveness)
        
        # Convert to int16
        audio_int16 = (audio * 32767).astype(np.int16)
        
        # Calculate frame size
        frame_size = int(sample_rate * frame_duration_ms / 1000)
        
        # Process frames
        num_frames = len(audio_int16) // frame_size
        speech_frames = 0
        
        for i in range(num_frames):
            start = i * frame_size
            end = start + frame_size
            frame = audio_int16[start:end].tobytes()
            
            if vad.is_speech(frame, sample_rate):
                speech_frames += 1
        
        # Calculate confidence
        confidence = speech_frames / num_frames if num_frames > 0 else 0.0
        is_speech = confidence > 0.5
        
        return is_speech, confidence
        
    except Exception as e:
        logger.error(f"VAD failed: {e}")
        return True, 1.0  # Assume speech on error


def load_audio(
    file_path: str,
    sample_rate: int = 16000,
    mono: bool = True
) -> Tuple[np.ndarray, int]:
    """
    Load audio file.
    
    Args:
        file_path: Path to audio file
        sample_rate: Target sample rate
        mono: Convert to mono
        
    Returns:
        Tuple of (audio_data, sample_rate)
    """
    try:
        audio, sr = librosa.load(file_path, sr=sample_rate, mono=mono)
        return audio, sr
    except Exception as e:
        logger.error(f"Failed to load audio: {e}")
        raise


def save_audio(
    audio: np.ndarray,
    file_path: str,
    sample_rate: int = 16000
):
    """
    Save audio to file.
    
    Args:
        audio: Audio array
        file_path: Output file path
        sample_rate: Sample rate
    """
    try:
        sf.write(file_path, audio, sample_rate)
    except Exception as e:
        logger.error(f"Failed to save audio: {e}")
        raise


async def save_audio_file(
    upload_file: UploadFile,
    upload_dir: str
) -> str:
    """
    Save uploaded audio file.
    
    Args:
        upload_file: Uploaded file
        upload_dir: Upload directory
        
    Returns:
        Path to saved file
    """
    try:
        # Create upload directory if it doesn't exist
        os.makedirs(upload_dir, exist_ok=True)
        
        # Generate unique filename
        file_extension = Path(upload_file.filename).suffix
        temp_file = tempfile.NamedTemporaryFile(
            delete=False,
            suffix=file_extension,
            dir=upload_dir
        )
        
        # Write file
        content = await upload_file.read()
        temp_file.write(content)
        temp_file.close()
        
        return temp_file.name
        
    except Exception as e:
        logger.error(f"Failed to save uploaded file: {e}")
        raise


def validate_audio_file(filename: str) -> bool:
    """
    Validate audio file format.
    
    Args:
        filename: File name
        
    Returns:
        True if valid format
    """
    valid_extensions = ['.wav', '.mp3', '.flac', '.ogg', '.m4a', '.aac', '.wma']
    file_extension = Path(filename).suffix.lower()
    return file_extension in valid_extensions


def split_audio_chunks(
    audio: np.ndarray,
    chunk_duration_ms: int = 1000,
    sample_rate: int = 16000
) -> list:
    """
    Split audio into chunks.
    
    Args:
        audio: Audio array
        chunk_duration_ms: Chunk duration in ms
        sample_rate: Sample rate
        
    Returns:
        List of audio chunks
    """
    chunk_size = int(sample_rate * chunk_duration_ms / 1000)
    num_chunks = len(audio) // chunk_size
    
    chunks = []
    for i in range(num_chunks):
        start = i * chunk_size
        end = start + chunk_size
        chunks.append(audio[start:end])
    
    # Add remaining audio as last chunk
    if len(audio) % chunk_size != 0:
        chunks.append(audio[num_chunks * chunk_size:])
    
    return chunks


def calculate_audio_duration(
    audio: np.ndarray,
    sample_rate: int
) -> float:
    """
    Calculate audio duration in seconds.
    
    Args:
        audio: Audio array
        sample_rate: Sample rate
        
    Returns:
        Duration in seconds
    """
    return len(audio) / sample_rate


def extract_mel_spectrogram(
    audio: np.ndarray,
    sample_rate: int,
    n_mels: int = 80,
    n_fft: int = 512,
    hop_length: int = 160
) -> np.ndarray:
    """
    Extract mel-spectrogram features.
    
    Args:
        audio: Audio array
        sample_rate: Sample rate
        n_mels: Number of mel bands
        n_fft: FFT size
        hop_length: Hop length
        
    Returns:
        Mel-spectrogram
    """
    mel_spec = librosa.feature.melspectrogram(
        y=audio,
        sr=sample_rate,
        n_mels=n_mels,
        n_fft=n_fft,
        hop_length=hop_length
    )
    
    # Convert to log scale
    log_mel_spec = librosa.power_to_db(mel_spec, ref=np.max)
    
    return log_mel_spec


def extract_mfcc(
    audio: np.ndarray,
    sample_rate: int,
    n_mfcc: int = 40,
    n_fft: int = 512,
    hop_length: int = 160
) -> np.ndarray:
    """
    Extract MFCC features.
    
    Args:
        audio: Audio array
        sample_rate: Sample rate
        n_mfcc: Number of MFCC coefficients
        n_fft: FFT size
        hop_length: Hop length
        
    Returns:
        MFCC features
    """
    mfcc = librosa.feature.mfcc(
        y=audio,
        sr=sample_rate,
        n_mfcc=n_mfcc,
        n_fft=n_fft,
        hop_length=hop_length
    )
    
    return mfcc


def apply_audio_augmentation(
    audio: np.ndarray,
    sample_rate: int,
    augmentation_type: str = "noise"
) -> np.ndarray:
    """
    Apply audio augmentation for training/testing.
    
    Args:
        audio: Audio array
        sample_rate: Sample rate
        augmentation_type: Type of augmentation
        
    Returns:
        Augmented audio
    """
    if augmentation_type == "noise":
        # Add white noise
        noise = np.random.normal(0, 0.005, len(audio))
        return audio + noise
    
    elif augmentation_type == "pitch_shift":
        # Pitch shifting
        return librosa.effects.pitch_shift(audio, sr=sample_rate, n_steps=2)
    
    elif augmentation_type == "time_stretch":
        # Time stretching
        return librosa.effects.time_stretch(audio, rate=1.1)
    
    else:
        return audio
