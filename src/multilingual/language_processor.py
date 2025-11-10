"""
Multilingual language processing for Indian languages
Supports Hindi, Tamil, Telugu, Malayalam, Kannada, Bengali, Marathi, English
"""

import logging
from typing import Dict, List, Optional, Tuple

import numpy as np


logger = logging.getLogger(__name__)


class LanguageProcessor:
    """
    Process multilingual text with support for Indian languages.
    Handles language detection, transliteration, and code-mixing.
    """
    
    SUPPORTED_LANGUAGES = {
        "en": {"name": "English", "script": "Latin"},
        "hi": {"name": "Hindi", "script": "Devanagari"},
        "ta": {"name": "Tamil", "script": "Tamil"},
        "te": {"name": "Telugu", "script": "Telugu"},
        "ml": {"name": "Malayalam", "script": "Malayalam"},
        "kn": {"name": "Kannada", "script": "Kannada"},
        "bn": {"name": "Bengali", "script": "Bengali"},
        "mr": {"name": "Marathi", "script": "Devanagari"}
    }
    
    def __init__(
        self,
        enable_transliteration: bool = True,
        enable_language_detection: bool = True
    ):
        """
        Initialize language processor.
        
        Args:
            enable_transliteration: Enable transliteration
            enable_language_detection: Enable language detection
        """
        self.enable_transliteration = enable_transliteration
        self.enable_language_detection = enable_language_detection
        
        # Load language detection model if enabled
        self.lang_detector = None
        if enable_language_detection:
            self._load_language_detector()
        
        logger.info("Language Processor initialized")
    
    def _load_language_detector(self):
        """Load language detection model."""
        try:
            # Try to load language detection library
            import pycld2 as cld2
            self.lang_detector = cld2
            logger.info("Language detector loaded")
        except ImportError:
            logger.warning("pycld2 not available, language detection disabled")
            self.enable_language_detection = False
    
    def detect_language(self, text: str) -> Tuple[str, float]:
        """
        Detect language of text.
        
        Args:
            text: Input text
            
        Returns:
            Tuple of (language_code, confidence)
        """
        if not self.enable_language_detection or not self.lang_detector:
            return "en", 1.0
        
        try:
            isReliable, textBytesFound, details = self.lang_detector.detect(text)
            
            if details and len(details) > 0:
                lang_code = details[0][1]
                confidence = details[0][2] / 100.0
                
                # Map to our language codes
                lang_map = {
                    "en": "en",
                    "hi": "hi",
                    "ta": "ta",
                    "te": "te",
                    "ml": "ml",
                    "kn": "kn",
                    "bn": "bn",
                    "mr": "mr"
                }
                
                return lang_map.get(lang_code, "en"), confidence
            
            return "en", 0.5
            
        except Exception as e:
            logger.error(f"Language detection failed: {e}")
            return "en", 0.0
    
    def transliterate(
        self,
        text: str,
        source_lang: str,
        target_script: str = "Latin"
    ) -> str:
        """
        Transliterate text to target script.
        
        Args:
            text: Input text
            source_lang: Source language code
            target_script: Target script (Latin, Devanagari, etc.)
            
        Returns:
            Transliterated text
        """
        if not self.enable_transliteration:
            return text
        
        try:
            # Try to use Indic transliteration
            from indic_transliteration import sanscript
            from indic_transliteration.sanscript import transliterate as indic_trans
            
            # Map language codes to Indic scripts
            script_map = {
                "hi": sanscript.DEVANAGARI,
                "ta": sanscript.TAMIL,
                "te": sanscript.TELUGU,
                "ml": sanscript.MALAYALAM,
                "kn": sanscript.KANNADA,
                "bn": sanscript.BENGALI,
                "mr": sanscript.DEVANAGARI
            }
            
            source_script = script_map.get(source_lang)
            
            if source_script and target_script == "Latin":
                return indic_trans(text, source_script, sanscript.ITRANS)
            
            return text
            
        except ImportError:
            logger.warning("indic-transliteration not available")
            return text
        except Exception as e:
            logger.error(f"Transliteration failed: {e}")
            return text
    
    def process_code_mixed_text(
        self,
        text: str,
        primary_lang: str = "hi",
        secondary_lang: str = "en"
    ) -> Dict:
        """
        Process code-mixed text (e.g., Hinglish).
        
        Args:
            text: Input text
            primary_lang: Primary language
            secondary_lang: Secondary language
            
        Returns:
            Dictionary with processed text and language segments
        """
        # Simple word-level language detection
        words = text.split()
        segments = []
        
        current_lang = primary_lang
        current_segment = []
        
        for word in words:
            # Detect if word is in primary or secondary language
            # This is a simplified approach - in production, use proper models
            is_latin = all(ord(c) < 128 for c in word if c.isalpha())
            
            word_lang = secondary_lang if is_latin else primary_lang
            
            if word_lang == current_lang:
                current_segment.append(word)
            else:
                if current_segment:
                    segments.append({
                        "text": " ".join(current_segment),
                        "language": current_lang
                    })
                current_segment = [word]
                current_lang = word_lang
        
        # Add final segment
        if current_segment:
            segments.append({
                "text": " ".join(current_segment),
                "language": current_lang
            })
        
        return {
            "text": text,
            "segments": segments,
            "is_code_mixed": len(segments) > 1
        }
    
    def normalize_text(self, text: str, language: str) -> str:
        """
        Normalize text for specific language.
        
        Args:
            text: Input text
            language: Language code
            
        Returns:
            Normalized text
        """
        # Remove extra whitespace
        text = " ".join(text.split())
        
        # Language-specific normalization
        if language == "hi":
            # Hindi-specific normalization
            text = text.replace("।", ".")  # Replace Devanagari danda with period
        
        return text
    
    def add_punctuation(self, text: str, language: str = "en") -> str:
        """
        Add punctuation to text (simplified).
        
        Args:
            text: Input text
            language: Language code
            
        Returns:
            Text with punctuation
        """
        # This is a simplified approach
        # In production, use proper punctuation models
        
        if not text:
            return text
        
        # Capitalize first letter
        text = text[0].upper() + text[1:] if len(text) > 1 else text.upper()
        
        # Add period at end if missing
        if text and text[-1] not in ['.', '!', '?', '।']:
            text += '.'
        
        return text
    
    def get_language_info(self, lang_code: str) -> Dict:
        """
        Get information about a language.
        
        Args:
            lang_code: Language code
            
        Returns:
            Language information dictionary
        """
        return self.SUPPORTED_LANGUAGES.get(lang_code, {
            "name": "Unknown",
            "script": "Unknown"
        })
    
    def is_supported(self, lang_code: str) -> bool:
        """
        Check if language is supported.
        
        Args:
            lang_code: Language code
            
        Returns:
            True if supported
        """
        return lang_code in self.SUPPORTED_LANGUAGES


class IndicASRProcessor:
    """
    Specialized processor for Indian languages using AI4Bharat models.
    """
    
    def __init__(self, model_name: str = "ai4bharat/indicwav2vec"):
        """
        Initialize Indic ASR processor.
        
        Args:
            model_name: Model identifier
        """
        self.model_name = model_name
        self.model = None
        self.processor = None
        
        # Load model
        self._load_model()
        
        logger.info(f"Indic ASR Processor initialized: {model_name}")
    
    def _load_model(self):
        """Load Indic ASR model."""
        try:
            from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
            
            logger.info(f"Loading Indic model: {self.model_name}")
            self.processor = Wav2Vec2Processor.from_pretrained(self.model_name)
            self.model = Wav2Vec2ForCTC.from_pretrained(self.model_name)
            
        except Exception as e:
            logger.error(f"Failed to load Indic model: {e}")
    
    def transcribe(
        self,
        audio: np.ndarray,
        language: str = "hi"
    ) -> str:
        """
        Transcribe audio in Indian language.
        
        Args:
            audio: Audio array
            language: Language code
            
        Returns:
            Transcription text
        """
        if not self.model:
            raise RuntimeError("Model not loaded")
        
        try:
            import torch
            
            # Prepare input
            inputs = self.processor(
                audio,
                sampling_rate=16000,
                return_tensors="pt",
                padding=True
            )
            
            # Inference
            with torch.no_grad():
                logits = self.model(**inputs).logits
            
            # Decode
            predicted_ids = torch.argmax(logits, dim=-1)
            transcription = self.processor.batch_decode(predicted_ids)[0]
            
            return transcription
            
        except Exception as e:
            logger.error(f"Indic transcription failed: {e}")
            raise


class CrossLingualProcessor:
    """
    Process cross-lingual embeddings for multilingual support.
    """
    
    def __init__(self):
        """Initialize cross-lingual processor."""
        self.embeddings = {}
        logger.info("Cross-lingual Processor initialized")
    
    def get_language_embedding(self, text: str, language: str) -> np.ndarray:
        """
        Get language-specific embedding.
        
        Args:
            text: Input text
            language: Language code
            
        Returns:
            Embedding vector
        """
        # Placeholder for actual embedding model
        # In production, use models like LaBSE or mBERT
        return np.random.randn(768)  # Dummy embedding
    
    def compute_similarity(
        self,
        text1: str,
        lang1: str,
        text2: str,
        lang2: str
    ) -> float:
        """
        Compute cross-lingual similarity.
        
        Args:
            text1: First text
            lang1: First language
            text2: Second text
            lang2: Second language
            
        Returns:
            Similarity score (0-1)
        """
        emb1 = self.get_language_embedding(text1, lang1)
        emb2 = self.get_language_embedding(text2, lang2)
        
        # Cosine similarity
        similarity = np.dot(emb1, emb2) / (np.linalg.norm(emb1) * np.linalg.norm(emb2))
        
        return float(similarity)
