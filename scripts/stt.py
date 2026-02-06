#!/usr/bin/env python3
"""
Speech-to-Text module for Voice Wake system
Uses OpenAI Whisper for transcription
"""

import whisper
import numpy as np
import logging
import sys
from pathlib import Path

logger = logging.getLogger(__name__)


class STT:
    def __init__(self, config):
        self.config = config
        self.model_name = config.get('whisper_model', 'base')
        self.language = config.get('language', 'no')
        self.model = None
        
    def load_model(self):
        """Load Whisper model (lazy loading)"""
        if self.model is None:
            logger.info(f"Loading Whisper model: {self.model_name}")
            try:
                self.model = whisper.load_model(self.model_name)
                logger.info("Whisper model loaded successfully")
            except Exception as e:
                logger.error(f"Failed to load Whisper model: {e}")
                raise
    
    def transcribe_audio(self, audio_data, sample_rate=16000):
        """
        Transcribe audio data to text
        
        Args:
            audio_data: numpy array of audio samples (int16)
            sample_rate: Sample rate in Hz
            
        Returns:
            str: Transcribed text or None on error
        """
        try:
            self.load_model()
            
            # Convert int16 to float32 normalized to [-1, 1]
            audio_float = audio_data.astype(np.float32) / 32768.0
            
            # Whisper expects 16kHz audio
            if sample_rate != 16000:
                logger.warning(f"Audio is {sample_rate}Hz, Whisper expects 16kHz")
            
            # Transcribe
            logger.info("Transcribing audio...")
            
            # Prepare kwargs
            kwargs = {}
            if self.language:
                kwargs['language'] = self.language
            
            result = self.model.transcribe(
                audio_float,
                fp16=False,  # Use FP32 for better compatibility
                **kwargs
            )
            
            text = result['text'].strip()
            logger.info(f"Transcription: '{text}'")
            
            return text
            
        except Exception as e:
            logger.error(f"Transcription error: {e}")
            return None
    
    def transcribe_file(self, audio_path):
        """
        Transcribe audio file to text
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            str: Transcribed text or None on error
        """
        try:
            self.load_model()
            
            logger.info(f"Transcribing file: {audio_path}")
            
            kwargs = {}
            if self.language:
                kwargs['language'] = self.language
            
            result = self.model.transcribe(
                str(audio_path),
                fp16=False,
                **kwargs
            )
            
            text = result['text'].strip()
            logger.info(f"Transcription: '{text}'")
            
            return text
            
        except Exception as e:
            logger.error(f"File transcription error: {e}")
            return None


def main():
    """Test STT functionality"""
    logging.basicConfig(level=logging.INFO)
    
    if len(sys.argv) < 2:
        print("Usage: python stt.py <audio_file>")
        sys.exit(1)
    
    audio_file = sys.argv[1]
    
    config = {
        'whisper_model': 'base',
        'language': 'no'
    }
    
    stt = STT(config)
    text = stt.transcribe_file(audio_file)
    
    if text:
        print(f"\nTranscription: {text}")
        sys.exit(0)
    else:
        print("Transcription failed")
        sys.exit(1)


if __name__ == '__main__':
    main()
