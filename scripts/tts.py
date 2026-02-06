#!/usr/bin/env python3
"""
Text-to-Speech module for Voice Wake system
Integrates with OpenClaw TTS or falls back to system TTS
"""

import subprocess
import sys
import os
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class TTS:
    def __init__(self, config):
        self.config = config
        self.use_openclaw = config.get('use_openclaw_tts', True)
        self.fallback = config.get('tts_fallback', 'system')
        self.openclaw_bin = config.get('openclaw_bin', 'openclaw')
        
    def speak(self, text):
        """
        Convert text to speech and play it
        
        Args:
            text: Text to speak
            
        Returns:
            bool: True if successful, False otherwise
        """
        if self.use_openclaw:
            if self._speak_openclaw(text):
                return True
            logger.warning("OpenClaw TTS failed, trying fallback")
        
        if self.fallback == 'system':
            return self._speak_system(text)
        
        logger.error("No TTS method available")
        return False
    
    def _speak_openclaw(self, text):
        """Use OpenClaw's TTS tool"""
        try:
            # Use openclaw CLI to invoke TTS
            # This would ideally use the gateway API, but CLI works for now
            result = subprocess.run(
                [self.openclaw_bin, 'tts', '--text', text],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                logger.info(f"OpenClaw TTS: {text[:50]}...")
                # Parse MEDIA: path from output and play it
                for line in result.stdout.splitlines():
                    if line.startswith('MEDIA:'):
                        media_path = line.replace('MEDIA:', '').strip()
                        return self._play_audio(media_path)
                return True
            else:
                logger.error(f"OpenClaw TTS error: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            logger.error("OpenClaw TTS timeout")
            return False
        except Exception as e:
            logger.error(f"OpenClaw TTS exception: {e}")
            return False
    
    def _speak_system(self, text):
        """Use system TTS (macOS 'say' command)"""
        try:
            # macOS has built-in 'say' command
            result = subprocess.run(
                ['say', text],
                timeout=30
            )
            logger.info(f"System TTS: {text[:50]}...")
            return result.returncode == 0
            
        except FileNotFoundError:
            logger.error("System TTS not available (no 'say' command)")
            return False
        except Exception as e:
            logger.error(f"System TTS exception: {e}")
            return False
    
    def _play_audio(self, path):
        """Play audio file using afplay (macOS)"""
        try:
            result = subprocess.run(
                ['afplay', path],
                timeout=30
            )
            return result.returncode == 0
        except Exception as e:
            logger.error(f"Audio playback error: {e}")
            return False


def main():
    """Test TTS functionality"""
    logging.basicConfig(level=logging.INFO)
    
    config = {
        'use_openclaw_tts': False,
        'tts_fallback': 'system'
    }
    
    tts = TTS(config)
    
    if len(sys.argv) > 1:
        text = ' '.join(sys.argv[1:])
    else:
        text = "Voice wake system is ready!"
    
    success = tts.speak(text)
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
