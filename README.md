# 🎤 OpenClaw Voice Wake System

Complete voice interaction system for OpenClaw - wake word detection, speech-to-text, task execution, and voice responses.

## Quick Start

```bash
cd /Users/utlan1101/.openclaw/workspace/skills/voice-wake

# Run setup (installs dependencies, configures auto-start)
./setup-daemon.sh

# Test manually
python3 scripts/wake_listener.py
```

Say **"Hey OpenClaw"** followed by your command!

## Example Commands

- "Hey OpenClaw, what's the weather?"
- "Hey OpenClaw, what time is it?"
- "Hey OpenClaw, take a photo"
- "Hey OpenClaw, search for Python tutorials"
- "Hey OpenClaw, are you there?"

## Configuration

Edit `config.yaml` to customize:

- Wake word sensitivity
- Language (Norwegian/English)
- Audio settings
- Whisper model size
- TTS preferences

## Architecture

```
┌─────────────────────────────────────────────┐
│  wake_listener.py (Main Daemon)            │
└─────────────────────────────────────────────┘
                    │
    ┌───────────────┼───────────────┐
    ▼               ▼               ▼
┌─────────┐   ┌─────────┐   ┌─────────────┐
│  stt.py │   │ tts.py  │   │task_router  │
│ Whisper │   │ OpenClaw│   │Intent Parser│
│         │   │ + macOS │   │             │
└─────────┘   └─────────┘   └─────────────┘
                                    │
                            ┌───────┴───────┐
                            ▼               ▼
                    ┌──────────────┐  ┌──────────┐
                    │ OpenClaw CLI │  │  Tools   │
                    └──────────────┘  └──────────┘
```

## Two-Stage Response Workflow

The system uses a **confirm-before-execute** approach for better UX:

```
1. Wake Word Detection    → "Hey OpenClaw" triggers listening
2. Record & Transcribe    → Convert speech to text
3. Evaluate Capability    → Check if task is possible
4. Confirm (TTS)          → "I can do that" or "I cannot do that because..."
5. Execute (if possible)  → Run the task via OpenClaw
6. Report Result (TTS)    → Speak the outcome
```

**Example:**
- User: "Hey OpenClaw, what's the weather?"
- System: "I can do that." → "It's 15 degrees and cloudy in Oslo."

**Example (not available):**
- User: "Hey OpenClaw, send a message to John"
- System: "I cannot do that because messaging is not yet implemented."

This prevents confusion and sets clear expectations before attempting any action!

## Components

### wake_listener.py
Main daemon that:
- Listens for wake word using Porcupine
- Records audio after detection
- Coordinates STT, routing, and TTS

### stt.py
Speech-to-text using OpenAI Whisper:
- Supports Norwegian and English
- Multiple model sizes (tiny → large)
- Can run fully offline

### tts.py
Text-to-speech with fallbacks:
1. OpenClaw TTS tool (primary)
2. macOS `say` command (fallback)

### task_router.py
Intent parsing and task routing:
- Pattern-based intent detection
- Routes to appropriate OpenClaw commands
- Extensible for new command types

## Service Management

```bash
# Start service
launchctl start com.openclaw.voice-wake

# Stop service
launchctl stop com.openclaw.voice-wake

# Check status
launchctl list | grep voice-wake

# View logs
tail -f voice-wake-stdout.log
tail -f voice-wake-stderr.log

# Uninstall service
launchctl unload ~/Library/LaunchAgents/com.openclaw.voice-wake.plist
rm ~/Library/LaunchAgents/com.openclaw.voice-wake.plist
```

## Testing Individual Components

```bash
# Test TTS
python3 scripts/tts.py "Hello, this is a test"

# Test STT (requires audio file)
python3 scripts/stt.py test_audio.wav

# Test Task Router
python3 scripts/task_router.py
```

## Requirements

- Python 3.8+
- macOS (for `say` command and launchd)
- Microphone access
- Porcupine API key (free tier available)

## Porcupine API Key

Get a free API key from https://console.picovoice.ai/

Set it in your environment:
```bash
export PORCUPINE_ACCESS_KEY="your-key-here"
```

Or the setup script will prompt you for it.

## Custom Wake Words

You can create custom wake words:

1. Go to https://console.picovoice.ai/
2. Navigate to "Porcupine" → "Custom Wake Words"
3. Create and train your custom wake word
4. Download the `.ppn` file
5. Update `config.yaml`:
   ```yaml
   wake_word: "/path/to/your-custom-word.ppn"
   ```

## Troubleshooting

### "Microphone not found" error
Grant microphone permissions:
System Settings → Privacy & Security → Microphone → Terminal (or your terminal app)

### Wake word not detected
- Increase sensitivity in `config.yaml` (0.5 → 0.7)
- Speak louder and clearer
- Reduce background noise
- Check microphone is working: `python3 -c "import pyaudio; p=pyaudio.PyAudio(); print(p.get_default_input_device_info())"`

### High CPU usage
- Use a smaller Whisper model: `whisper_model: "tiny"`
- Increase silence threshold in config
- Check no other apps are using the microphone

### Poor transcription accuracy
- Use a larger Whisper model: `whisper_model: "small"` or `"medium"`
- Speak closer to the microphone
- Ensure correct language is set in config
- Reduce background noise

### Commands not executing
- Check OpenClaw is installed: `which openclaw`
- Verify OpenClaw CLI works: `openclaw status`
- Check logs: `tail -f /Users/utlan1101/.openclaw/workspace/voice-interactions.log`

## Logs

### Voice interactions log
All commands and responses:
```
/Users/utlan1101/.openclaw/workspace/voice-interactions.log
```

### Service logs
Daemon output and errors:
```
skills/voice-wake/voice-wake-stdout.log
skills/voice-wake/voice-wake-stderr.log
```

## Performance

- **Idle CPU usage**: <2% (wake word detection only)
- **Active CPU usage**: 10-30% (during transcription)
- **Memory usage**: ~200MB (with base Whisper model)
- **Wake word latency**: <100ms
- **Response latency**: 1-3 seconds (depends on command)

## Security & Privacy

- Audio is only recorded after wake word detection
- No audio sent to cloud (Whisper runs locally)
- All interactions logged locally only
- Commands are validated before execution

## Extending

Add new command patterns in `task_router.py`:

```python
self.intent_patterns = [
    # Add your pattern
    (r'\bturn on the lights\b', 'lights_on'),
    # ... existing patterns
]

# Add handler
def _handle_lights_on(self, params: Dict) -> Dict:
    # Your implementation
    return {'success': True, 'message': 'Lights turned on'}
```

## Future Enhancements

- [ ] Contextual follow-up questions
- [ ] Multi-language switching
- [ ] Custom voice profiles
- [ ] Noise cancellation
- [ ] Confirmation prompts for sensitive commands
- [ ] Offline mode (no internet required)
- [ ] Web dashboard for settings

## Credits

Built with:
- [Porcupine](https://picovoice.ai/platform/porcupine/) - Wake word detection
- [OpenAI Whisper](https://github.com/openai/whisper) - Speech recognition
- [PyAudio](https://people.csail.mit.edu/hubert/pyaudio/) - Audio I/O

## License

Part of the OpenClaw project.
