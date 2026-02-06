#!/usr/bin/env python3
"""
Voice Wake Listener - Main daemon for OpenClaw voice interaction
Listens for wake word, processes commands, and responds with voice
"""

import os
import sys
import time
import signal
import logging
import yaml
import pyaudio
import numpy as np
import struct
from pathlib import Path
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from stt import STT
from tts import TTS
from task_router import TaskRouter

try:
    import pvporcupine
except ImportError:
    print("Error: pvporcupine not installed. Run: pip install pvporcupine")
    sys.exit(1)


class VoiceWakeListener:
    def __init__(self, config_path: str):
        """Initialize the voice wake listener"""
        self.running = False
        self.config = self._load_config(config_path)
        self._setup_logging()
        
        # Components
        self.porcupine = None
        self.audio = None
        self.stream = None
        self.stt = STT(self.config)
        self.tts = TTS(self.config)
        self.router = TaskRouter(self.config)
        
        # Audio buffer for recording
        self.recording = []
        
        logger.info("Voice Wake Listener initialized")
    
    def _load_config(self, config_path: str) -> dict:
        """Load configuration from YAML file"""
        config_file = Path(config_path)
        
        if not config_file.exists():
            raise FileNotFoundError(f"Config file not found: {config_path}")
        
        with open(config_file, 'r') as f:
            config = yaml.safe_load(f)
        
        # Override with environment variables
        if 'PORCUPINE_ACCESS_KEY' in os.environ:
            config['porcupine_access_key'] = os.environ['PORCUPINE_ACCESS_KEY']
        
        return config
    
    def _setup_logging(self):
        """Setup logging configuration"""
        global logger
        
        log_level = getattr(logging, self.config.get('log_level', 'INFO'))
        log_file = self.config.get('log_file')
        
        handlers = [logging.StreamHandler(sys.stdout)]
        
        if log_file:
            # Ensure log directory exists
            Path(log_file).parent.mkdir(parents=True, exist_ok=True)
            handlers.append(logging.FileHandler(log_file))
        
        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=handlers
        )
        
        logger = logging.getLogger(__name__)
    
    def _init_porcupine(self):
        """Initialize Porcupine wake word detector"""
        access_key = self.config.get('porcupine_access_key')
        
        if not access_key:
            raise ValueError(
                "Porcupine access key not found. "
                "Get one from https://console.picovoice.ai/ "
                "and set PORCUPINE_ACCESS_KEY environment variable"
            )
        
        wake_word = self.config.get('wake_word', 'hey-openclaw')
        sensitivity = self.config.get('sensitivity', 0.5)
        
        try:
            # Check if it's a custom wake word file
            if wake_word.endswith('.ppn') and Path(wake_word).exists():
                keyword_paths = [wake_word]
                keywords = None
            else:
                keyword_paths = None
                # Map common names to Porcupine built-in keywords
                keyword_map = {
                    'hey-openclaw': 'porcupine',  # Use porcupine as default
                    'hey-siri': 'hey siri',
                    'alexa': 'alexa',
                    'computer': 'computer',
                }
                keywords = [keyword_map.get(wake_word.lower(), 'porcupine')]
            
            self.porcupine = pvporcupine.create(
                access_key=access_key,
                keywords=keywords,
                keyword_paths=keyword_paths,
                sensitivities=[sensitivity]
            )
            
            logger.info(f"Porcupine initialized - Wake word: {wake_word}, Sensitivity: {sensitivity}")
            
        except Exception as e:
            logger.error(f"Failed to initialize Porcupine: {e}")
            raise
    
    def _init_audio(self):
        """Initialize PyAudio"""
        self.audio = pyaudio.PyAudio()
        
        sample_rate = self.porcupine.sample_rate
        frame_length = self.porcupine.frame_length
        
        self.stream = self.audio.open(
            rate=sample_rate,
            channels=1,
            format=pyaudio.paInt16,
            input=True,
            frames_per_buffer=frame_length
        )
        
        logger.info(f"Audio stream opened - Sample rate: {sample_rate}Hz")
    
    def _detect_silence(self, audio_chunk, threshold=500):
        """Simple silence detection based on RMS"""
        rms = np.sqrt(np.mean(np.square(audio_chunk)))
        return rms < threshold
    
    def _record_command(self):
        """Record audio after wake word detection"""
        logger.info("Recording command...")
        
        sample_rate = self.porcupine.sample_rate
        max_duration = self.config.get('max_recording_duration', 10)
        silence_threshold = self.config.get('silence_threshold', 500)
        
        # Record for up to max_duration seconds or until silence
        frames = []
        silence_frames = 0
        max_silence_frames = int(silence_threshold / 1000 * sample_rate / self.porcupine.frame_length)
        max_frames = int(max_duration * sample_rate / self.porcupine.frame_length)
        
        for i in range(max_frames):
            pcm = self.stream.read(self.porcupine.frame_length, exception_on_overflow=False)
            audio_chunk = np.frombuffer(pcm, dtype=np.int16)
            frames.append(audio_chunk)
            
            # Check for silence
            if self._detect_silence(audio_chunk):
                silence_frames += 1
                if silence_frames > max_silence_frames:
                    logger.info(f"Silence detected after {i} frames")
                    break
            else:
                silence_frames = 0
        
        # Concatenate all frames
        audio_data = np.concatenate(frames)
        logger.info(f"Recorded {len(audio_data)/sample_rate:.2f} seconds of audio")
        
        return audio_data, sample_rate
    
    def _process_command(self, audio_data, sample_rate):
        """Process recorded command with two-stage workflow"""
        # Step 1: Transcribe audio
        logger.info("Transcribing command...")
        text = self.stt.transcribe_audio(audio_data, sample_rate)
        
        if not text:
            logger.warning("Transcription failed or empty")
            self.tts.speak("Sorry, I didn't catch that.")
            return
        
        logger.info(f"Command: {text}")
        
        # Step 2: Evaluate capability BEFORE executing
        logger.info("Evaluating capability...")
        evaluation = self.router.evaluate_capability(text)
        
        can_execute = evaluation['can_execute']
        confirmation = evaluation['confirmation']
        intent = evaluation['intent']
        params = evaluation['params']
        
        logger.info(f"Capability evaluation: can_execute={can_execute}, intent={intent}")
        
        # Step 3: Speak confirmation/rejection
        logger.info(f"Confirmation: {confirmation}")
        self.tts.speak(confirmation)
        
        # Step 4: Execute if possible
        if can_execute:
            logger.info("Executing task...")
            result = self.router.route_task(text)
            
            # Generate response
            response = result.get('message', 'Done.')
            logger.info(f"Execution result: {response}")
            
            # Log full interaction
            self._log_interaction(text, f"{confirmation} → {response}")
            
            # Step 5: Speak result
            self.tts.speak(response)
        else:
            # Cannot execute, already spoke the reason
            logger.info("Task cannot be executed, skipping execution")
            self._log_interaction(text, confirmation)
    
    def _log_interaction(self, command, response):
        """Log voice interaction"""
        log_file = self.config.get('log_file')
        if not log_file:
            return
        
        try:
            timestamp = datetime.now().isoformat()
            
            with open(log_file, 'a') as f:
                if response:
                    f.write(f"[{timestamp}] Command: {command}\n")
                    f.write(f"[{timestamp}] Response: {response}\n\n")
                else:
                    f.write(f"[{timestamp}] Command: {command}\n")
        
        except Exception as e:
            logger.error(f"Failed to log interaction: {e}")
    
    def start(self):
        """Start the voice wake listener"""
        logger.info("Starting Voice Wake Listener...")
        
        try:
            self._init_porcupine()
            self._init_audio()
            
            # Pre-load Whisper model
            logger.info("Loading speech recognition model...")
            self.stt.load_model()
            
            self.running = True
            logger.info("🎤 Listening for wake word... (Press Ctrl+C to stop)")
            
            # Play startup sound
            self.tts.speak("Voice wake system ready")
            
            self._listen_loop()
            
        except KeyboardInterrupt:
            logger.info("Received interrupt signal")
        except Exception as e:
            logger.error(f"Error: {e}", exc_info=True)
        finally:
            self.stop()
    
    def _listen_loop(self):
        """Main listening loop"""
        while self.running:
            try:
                # Read audio frame
                pcm = self.stream.read(
                    self.porcupine.frame_length,
                    exception_on_overflow=False
                )
                
                # Convert to int16
                pcm_unpacked = struct.unpack_from(
                    "h" * self.porcupine.frame_length,
                    pcm
                )
                
                # Detect wake word
                keyword_index = self.porcupine.process(pcm_unpacked)
                
                if keyword_index >= 0:
                    logger.info("🔊 Wake word detected!")
                    
                    # Small acknowledgment (could be a chime sound)
                    # self.tts.speak("Yes?")
                    
                    # Record command
                    audio_data, sample_rate = self._record_command()
                    
                    # Process command
                    self._process_command(audio_data, sample_rate)
                    
                    logger.info("🎤 Listening for wake word...")
            
            except Exception as e:
                logger.error(f"Error in listen loop: {e}")
                time.sleep(1)
    
    def stop(self):
        """Stop the voice wake listener"""
        logger.info("Stopping Voice Wake Listener...")
        
        self.running = False
        
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
        
        if self.audio:
            self.audio.terminate()
        
        if self.porcupine:
            self.porcupine.delete()
        
        logger.info("Voice Wake Listener stopped")


def main():
    """Main entry point"""
    # Find config file
    script_dir = Path(__file__).parent.parent
    config_path = script_dir / 'config.yaml'
    
    if not config_path.exists():
        print(f"Error: Config file not found at {config_path}")
        sys.exit(1)
    
    # Create listener
    listener = VoiceWakeListener(str(config_path))
    
    # Handle signals
    def signal_handler(sig, frame):
        logger.info(f"Received signal {sig}")
        listener.stop()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Start listening
    listener.start()


if __name__ == '__main__':
    main()
