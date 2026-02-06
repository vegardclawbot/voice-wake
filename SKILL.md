# Voice Wake Word System

Complete voice interaction system for OpenClaw - "Hey OpenClaw" → listen → understand → execute → respond

## Features

- **Wake Word Detection**: Continuous background listening with Porcupine
- **Speech-to-Text**: Whisper-based transcription (Norwegian + English)
- **Task Processing**: Intelligent intent parsing and routing
- **Task Execution**: Direct integration with OpenClaw tools
- **Voice Response**: Natural TTS feedback
- **Background Service**: Low-resource daemon with auto-start

## Quick Start

### Installation

```bash
cd /Users/utlan1101/.openclaw/workspace/skills/voice-wake
pip install -r requirements.txt
```

### Configuration

Edit `config.yaml`:
```yaml
wake_word: "hey-openclaw"  # Porcupine wake word
sensitivity: 0.5           # 0.0 - 1.0
language: "no"             # "no" for Norwegian, "en" for English
auto_start: true
log_level: "INFO"
```

### Start the Service

```bash
# One-time setup (auto-start)
./setup-daemon.sh

# Manual start
python scripts/wake_listener.py

# Check status
ps aux | grep wake_listener
```

## Architecture

```
wake_listener.py (daemon)
    ↓ detects wake word
    ↓ records audio
stt.py (speech-to-text)
    ↓ transcribes
task_router.py (intent parsing)
    ↓ evaluates capability
tts.py (text-to-speech)
    ↓ speaks confirmation: "I can/cannot do that"
    ↓ (if can execute)
OpenClaw (executes)
    ↓ returns result
tts.py (text-to-speech)
    ↓ speaks result
```

### Two-Stage Workflow

The system uses a **confirm-before-execute** approach:

1. **Listen** - Wake word detection
2. **Understand** - Speech-to-text transcription
3. **Evaluate** - Check if task is possible
4. **Confirm** - "I can do that" or "I cannot do that because..."
5. **Execute** - Only if feasible
6. **Report** - Speak the result

## Usage Examples

**Voice Command**: "Hey OpenClaw, what's the weather?"
- System: "I can do that." → "It's 15 degrees and cloudy in Oslo."

**Voice Command**: "Hey OpenClaw, send a message to John saying I'll be late"
- System: "I cannot do that because messaging is not yet implemented."

**Voice Command**: "Hey OpenClaw, take a photo"
- System: "I can do that." → "Photo taken successfully!"

**Voice Command**: "Hey OpenClaw, turn on the lights"
- System: "I cannot do that because device control is not yet implemented."

**Voice Command**: "Hey OpenClaw, what time is it?"
- System: "I can do that." → "It's 2:45 PM on Friday, February 6th."

## Logs

All interactions are logged to:
```
/Users/utlan1101/.openclaw/workspace/voice-interactions.log
```

## Troubleshooting

**No wake word detection:**
- Check microphone permissions: System Settings → Privacy → Microphone
- Adjust sensitivity in config.yaml
- Verify Porcupine access key in environment

**High CPU usage:**
- Lower audio sample rate in config.yaml
- Increase silence threshold

**Poor transcription:**
- Speak clearly and closer to microphone
- Check language setting (no/en)
- Try adjusting audio gain

## Custom Wake Words

To use a custom wake word with Porcupine:
1. Go to https://console.picovoice.ai/
2. Create a custom wake word
3. Download the .ppn file
4. Update config.yaml with the path

## Dependencies

- pvporcupine: Wake word detection
- openai-whisper: Speech-to-text
- pyaudio: Audio capture
- pyyaml: Configuration
- requests: OpenClaw API calls

## Integration

The system integrates with OpenClaw via:
- Direct `openclaw` CLI invocation
- Gateway API (when available)
- Subprocess execution for tool calls

## Security

- No audio is sent to external services except OpenAI Whisper (local mode available)
- Commands are validated before execution
- Sensitive commands require confirmation
- All interactions are logged locally
